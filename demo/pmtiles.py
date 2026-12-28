"""Write and read PMTiles version 3 with the standard library only. Chapter 19 explains every step.

    write("map.pmtiles", {(z, x, y): data}, kind="mvt", bounds=(west, south, east, north), metadata={...})
    reader = Reader("map.pmtiles")      or an address that answers range requests
    reader.tile(z, x, y)                bytes of the tile, or None
"""
import gzip
import hashlib
import json
import struct
import urllib.request
from pathlib import Path

KINDS = {"mvt": 1, "png": 2, "jpeg": 3, "webp": 4}
HEADER = struct.Struct("<7sB11Q6B4iB2i")            # 127 bytes
FIRST_READ = 16384                                  # header and root directory must fit in here


def tile_id(z, x, y):
    """Position of a tile on the Hilbert curve of its zoom level, after all tiles of the lower levels."""
    before = (4 ** z - 1) // 3
    n, d, s = 1 << z, 0, (1 << z) // 2
    while s:
        rx, ry = int(bool(x & s)), int(bool(y & s))
        d += s * s * ((3 * rx) ^ ry)
        if ry == 0:
            if rx:
                x, y = n - 1 - x, n - 1 - y
            x, y = y, x
        s //= 2
    return before + d


def _varint(n):
    out = bytearray()
    while n > 127:
        out.append(n & 127 | 128)
        n >>= 7
    out.append(n)
    return bytes(out)


def pack_directory(entries):
    """entries: (tile id, offset, length, run length), sorted by tile id. Run length 0 points to a leaf directory."""
    out, last = [_varint(len(entries))], 0
    for tile, *_ in entries:
        out.append(_varint(tile - last))
        last = tile
    out += [_varint(run) for *_, run in entries]
    out += [_varint(length) for _, _, length, _ in entries]
    for i, (_, offset, _, _) in enumerate(entries):
        follows = i and offset == entries[i - 1][1] + entries[i - 1][2]
        out.append(_varint(0 if follows else offset + 1))
    return gzip.compress(b"".join(out), mtime=0)


def unpack_directory(data):
    data, at = gzip.decompress(data), 0

    def number():
        nonlocal at
        value = shift = 0
        while True:
            byte = data[at]
            at += 1
            value |= (byte & 127) << shift
            shift += 7
            if byte < 128:
                return value

    n, tiles, last = number(), [], 0
    for _ in range(n):
        last += number()
        tiles.append(last)
    runs, lengths, offsets = [number() for _ in range(n)], [number() for _ in range(n)], []
    for i in range(n):
        value = number()
        offsets.append(offsets[-1] + lengths[i - 1] if value == 0 else value - 1)
    return list(zip(tiles, offsets, lengths, runs))


def write(path, tiles, kind, bounds, metadata, center=None):
    """Write one file. Vector tiles are compressed with gzip here; images are stored as they are."""
    body, entries, seen, at = [], [], {}, 0
    for tile, data in sorted((tile_id(*zxy), data) for zxy, data in tiles.items()):
        if kind == "mvt":
            data = gzip.compress(data, mtime=0)
        mark = hashlib.sha256(data).digest()
        if mark not in seen:                                   # equal tiles are stored once
            seen[mark] = (at, len(data))
            body.append(data)
            at += len(data)
        offset, length = seen[mark]
        if entries and entries[-1][1] == offset and entries[-1][0] + entries[-1][3] == tile:
            entries[-1] = (*entries[-1][:3], entries[-1][3] + 1)
        else:
            entries.append((tile, offset, length, 1))
    root, leaves = pack_directory(entries), b""
    size = 4096
    while len(root) > FIRST_READ - HEADER.size:                # too many tiles for one directory
        pointers, leaves = [], b""
        for i in range(0, len(entries), size):
            leaf = pack_directory(entries[i:i + size])
            pointers.append((entries[i][0], len(leaves), len(leaf), 0))
            leaves += leaf
        root, size = pack_directory(pointers), size * 2
    about = gzip.compress(json.dumps(metadata).encode(), mtime=0)
    zooms = [z for z, _, _ in tiles]
    west, south, east, north = bounds
    lon, lat, zoom = center or ((west + east) / 2, (south + north) / 2, min(zooms))
    e7 = [round(v * 1e7) for v in (west, south, east, north, lon, lat)]
    p1 = HEADER.size
    p2 = p1 + len(root)
    p3 = p2 + len(about)
    p4 = p3 + len(leaves)
    header = HEADER.pack(b"PMTiles", 3, p1, len(root), p2, len(about), p3, len(leaves), p4, at, len(tiles), len(entries),
                         len(seen), 1, 2, 2 if kind == "mvt" else 1, KINDS[kind], min(zooms), max(zooms), *e7[:4], zoom, *e7[4:])
    Path(path).write_bytes(b"".join([header, root, about, leaves, *body]))


class Reader:
    """Reads single tiles. `requests` holds the size of every read."""

    def __init__(self, source):
        self.source, self.requests = str(source), []
        start = self.read(0, FIRST_READ)
        fields = HEADER.unpack(start[:HEADER.size])
        assert fields[0] == b"PMTiles" and fields[1] == 3, "not a PMTiles file of version 3"
        (self.root_at, self.root_size, self.about_at, self.about_size, self.leaves_at, self.leaves_size, self.data_at,
         self.data_size, self.addressed, self.entries, self.contents) = fields[2:13]
        self.compression, self.kind, self.min_zoom, self.max_zoom = fields[15:19]
        self.bounds = tuple(v / 1e7 for v in fields[19:23])
        self.root = unpack_directory(start[self.root_at:self.root_at + self.root_size])
        self.leaves = {}

    def read(self, first, size):
        if self.source.startswith("http"):
            request = urllib.request.Request(self.source, headers={"Range": f"bytes={first}-{first + size - 1}"})
            with urllib.request.urlopen(request, timeout=60) as answer:
                assert answer.status == 206, "this server does not answer range requests"
                data = answer.read()
        else:
            with open(self.source, "rb") as file:
                file.seek(first)
                data = file.read(size)
        self.requests.append(len(data))
        return data

    def metadata(self):
        return json.loads(gzip.decompress(self.read(self.about_at, self.about_size)))

    def tile(self, z, x, y):
        wanted, directory = tile_id(z, x, y), self.root
        while True:
            entry = next((e for e in reversed(directory) if e[0] <= wanted), None)
            if entry is None:
                return None
            tile, offset, length, run = entry
            if run:
                break
            if offset not in self.leaves:
                self.leaves[offset] = unpack_directory(self.read(self.leaves_at + offset, length))
            directory = self.leaves[offset]
        if wanted >= tile + run:
            return None
        data = self.read(self.data_at + offset, length)
        return gzip.decompress(data) if self.compression == 2 else data
