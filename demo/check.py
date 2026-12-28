"""Check a built demo before it is published:  python demo/check.py _site/demo

It opens the files as a visitor's browser would, and compares them with the catalogue. Exit 1 on any problem.
"""
import hashlib
import json
import re
import sys
import warnings
from pathlib import Path

import numpy as np
import rasterio
from rasterio.io import MemoryFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pmtiles
from build import tile_range

warnings.filterwarnings("ignore")
out, problems = Path(sys.argv[1]).resolve(), []


def expect(true, message):
    if not true:
        problems.append(message)


# the page: every file it names is there
page = (out / "index.html").read_text(encoding="utf-8")
named = set(re.findall(r"(?:href|src)=\"([^\"#:]+)\"|from '\./([^']+)'|here ?\+ '([^']+)'|\{here\}([\w.]+)", page))
for name in {n for group in named for n in group if n}:
    expect((out / name).is_file(), f"index.html needs {name}, which is missing")

# the tiles: every zoom level answers around the city, and each layer has its fields
CITY = (110.3655, -7.8014, 110.3656, -7.8013)
for name, least in (("villages", 500), ("buildings", 100_000), ("terrain", 10_000)):
    reader = pmtiles.Reader(out / f"{name}.pmtiles")
    for z in range(reader.min_zoom, reader.max_zoom + 1):
        x, _, y, _ = tile_range(z, CITY)
        expect(len(reader.tile(z, x, y) or b"") > least, f"{name}.pmtiles: tile {z}/{x}/{y} is empty or very small")

# the heights: the summit of Merapi has a plausible height, so the encoding is right
x, _, y, _ = tile_range(12, (110.4459, -7.5411, 110.4460, -7.5410))
with MemoryFile(pmtiles.Reader(out / "terrain.pmtiles").tile(12, x, y)) as memory, memory.open() as image:
    red, green, blue = image.read().astype("float64")
top = (red * 256 + green + blue / 256 - 32768).max()
expect(2700 < top < 3000, f"the summit of Merapi is at {top:.0f} m")

# the land cover: on the grid of web maps, with overviews and only known classes
with rasterio.open(out / "landcover.tif") as image:
    expect(image.crs.to_epsg() == 3857, "landcover.tif is not in EPSG:3857")
    expect(len(image.overviews(1)) >= 4, "landcover.tif has too few overviews")
    small = image.read(1, out_shape=(500, 600))
    expect(set(np.unique(small)) <= {0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100}, "landcover.tif holds unknown classes")

# the catalogue: every link leads somewhere, and every asset is the file it describes
for path in (out / "stac").rglob("*.json"):
    entry = json.loads(path.read_text(encoding="utf-8"))
    for link in entry["links"]:
        expect((path.parent / link["href"]).is_file(), f"{path.name}: broken link {link['href']}")
    for asset in entry.get("assets", {}).values():
        data = (path.parent / asset["href"]).read_bytes()
        expect(len(data) == asset["file:size"] and asset["file:checksum"] == "1220" + hashlib.sha256(data).hexdigest(),
               f"{path.name}: {asset['href']} is not the file that was catalogued")

for problem in problems:
    print("  " + problem)
print(f"check: summit {top:.0f} m; " + ("ok" if not problems else f"{len(problems)} problems"))
sys.exit(1 if problems else 0)
