"""Part IV: Zarr."""
import numpy as np

from .kit import BAD, BLUE, DATA, GOOD, INDEX, INK, LINE, MID, QUIET, READ, REST, figure


def cube(s, x0, y0, chunks, picked, size=(18.5, 17, 11)):
    """A block of time (to the right), latitude (up) and longitude (into the page), cut into chunks. `chunks` counts the
    chunks along each axis; `picked` says whether a chunk (time, lat, lon) is fetched. Only the visible faces are drawn."""
    (nt, ny, nx), (w, h, d) = chunks, size
    ox, oy = d * 0.62, d * 0.42

    def at(a, b, c):                                         # shares of the time, latitude and longitude axes
        return x0 + a * w + c * ox, y0 + b * h + c * oy
    for i in range(nt):
        for j in range(ny):                                  # the front face: the first longitudes
            s.shape([at(i / nt, j / ny, 0), at((i + 1) / nt, j / ny, 0), at((i + 1) / nt, (j + 1) / ny, 0), at(i / nt, (j + 1) / ny, 0)],
                    READ if picked(i, j, 0) else DATA, "white", 0.8)
        for k in range(nx):                                  # the top face: the last latitudes
            s.shape([at(i / nt, 1, k / nx), at((i + 1) / nt, 1, k / nx), at((i + 1) / nt, 1, (k + 1) / nx), at(i / nt, 1, (k + 1) / nx)],
                    READ if picked(i, ny - 1, k) else "#b5d5f9", "white", 0.8)
    for j in range(ny):
        for k in range(nx):                                  # the right face: the last times
            s.shape([at(1, j / ny, k / nx), at(1, (j + 1) / ny, k / nx), at(1, (j + 1) / ny, (k + 1) / nx), at(1, j / ny, (k + 1) / nx)],
                    READ if picked(nt - 1, j, k) else "#93c0f5", "white", 0.8)
    return at


@figure("09-name", 34)
def name(s, t):
    # the time and the file of Chapter 9: hour 1,033,608 since 1900 is 30 November 2017, 00:00 UTC
    steps = ((t("the question", "pertanyaan"), t("air pressure on\n30 November 2017,\n00:00 UTC", "tekanan udara pada\n30 November 2017,\n00.00 UTC"), "white"),
             (t("arithmetic", "hitungan"), t("hours since 1900:\n1,033,608\n1 hour in each chunk", "jam sejak 1900:\n1.033.608\n1 jam di setiap chunk"), "white"),
             (t("a file name", "nama file"), "mean_sea_level_\npressure/\n1033608.0.0", "#fff6f1"))
    for k, (title, words, fill) in enumerate(steps):
        x = 1 + k * 34.5
        s.text(x + 14.5, 31.3, title, bold=True)
        s.card(x, 14, 29, 14, words, fill=fill, edge=READ if k == 2 else LINE, mono=k == 2, size=9)
        if k < 2:
            s.arrow(x + 29.6, 21, x + 33.9, 21, INK)
    for k, (part, words) in enumerate((("1033608", t("chunk along time", "chunk menurut waktu")), ("0", t("along latitude", "menurut lintang")),
                                       ("0", t("along longitude", "menurut bujur")))):
        x = (12, 44, 71)[k]
        s.rect(x, 4.5, 11 if k == 0 else 4, 4.2, READ, words=part, mono=True, size=9)
        s.text(x + (12.2 if k == 0 else 5.2), 6.6, words, size=8.5, ha="left", colour=QUIET)
    s.text(1, 1.2, t("No index and no search: whoever knows the rule knows the name.", "Tanpa indeks dan tanpa pencarian: siapa pun yang tahu aturannya tahu namanya."),
           size=8.5, ha="left", colour=QUIET, va="bottom")


@figure("09-shard", 39)
def shard(s, t):
    # the store of the repository: 8 x 4 x 6 = 192 chunks in a shard, and an index of 3,076 bytes at the end
    s.text(1, 36.5, t("one shard: a single file", "satu shard: satu file"), bold=True, ha="left")
    empty = {5, 11, 17, 23, 29, 35, 41, 47}
    x, w = 1, 1.55
    for k in range(48):
        s.rect(1 + k * w, 23, w, 8, READ if k == 31 else (REST if k in empty else DATA), lw=0.6)
    s.rect(1 + 48 * w + 0.5, 23, 22, 8, INDEX, words=t("index", "indeks"))
    s.arrow(94, 32, 86.5, 32, READ, bend=0.5)
    s.text(84, 34.6, t("1. the last bytes: the index", "1. byte terakhir: indeks"), size=8.5, colour=READ, bold=True, ha="right")
    s.arrow(80, 22.5, 1 + 31.5 * w, 22.5, READ, bend=-0.2)
    s.text(66, 14.6, t("2. only the chunk that holds the place", "2. hanya chunk yang memuat lokasinya"), size=8.5, colour=READ, bold=True)
    s.key(1, 19.5, [(DATA, "chunk"), (REST, t("empty: open sea", "kosong: laut lepas"))])
    s.card(1, 1, 98, 9, fill="#f6f8f8")
    s.text(50, 5.5, t("index entry of each chunk:  where it starts (8 bytes)  +  its length (8 bytes)\n192 chunks x 16 bytes + 4 bytes of checksum = 3,076 bytes",
                      "isi indeks untuk setiap chunk:  letak awalnya (8 byte)  +  panjangnya (8 byte)\n192 chunk x 16 byte + 4 byte checksum = 3.076 byte"), size=8.5)


@figure("10-chunk-shapes", 61)
def chunk_shapes(s, t):
    shapes = ((t("one day, whole map", "satu hari, peta penuh"), (12, 1, 1)), (t("balanced", "seimbang"), (4, 4, 4)),
              (t("all days, small area", "semua hari, area kecil"), (1, 6, 6)))
    for row, (question, y0) in enumerate(((t("a map\nof one day", "peta\nsatu hari"), 32), (t("many years\nat one place", "banyak tahun\ndi satu tempat"), 6))):
        s.text(8.5, y0 + 9, question, bold=True, size=8.5)
        for col, (title, n) in enumerate(shapes):
            x0 = 18.5 + col * 27.6
            if row == 0:
                s.text(x0 + 13, 58.5, title, bold=True, size=9)
                cube(s, x0, y0, n, lambda i, j, k, n=n: i == n[0] - 1)
                count = n[1] * n[2]
            else:
                cube(s, x0, y0, n, lambda i, j, k, n=n: j == n[1] - 1 and k == 0)
                count = n[0]
            s.text(x0 + 12, y0 - 2.6, t(f"{count} chunk" + ("s" if count > 1 else ""), f"{count} chunk"), size=9, colour=GOOD if count == 1 else (BAD if count > 10 else INK), bold=True)
    s.arrow(17, 1.2, 29, 1.2, QUIET, lw=1)
    s.text(30, 1.2, t("time runs to the right; latitude up; longitude into the page", "waktu ke kanan; lintang ke atas; bujur ke dalam halaman"), size=8.5, ha="left", colour=QUIET)


@figure("10-two-writers", 43)
def two_writers(s, t):
    def chunk(x, y, a, b):
        s.rect(x, y, 6, 4, MID if a else REST, edge=LINE, lw=0.7)
        s.rect(x + 6, y, 6, 4, READ if b else REST, edge=LINE, lw=0.7)
    for y, who in ((29, "A"), (15, "B")):
        s.text(1, y + 2, t(f"writer {who}", f"penulis {who}"), bold=True, ha="left")
    s.text(1, 2.8 + 2, t("the chunk\nin the store", "chunk\ndi store"), bold=True, ha="left", size=8.5)
    columns = ((16, t("reads", "membaca")), (38, t("changes its half", "mengubah separuhnya")), (60, t("writes it all back", "menulis semuanya")))
    for x, words in columns:
        s.text(x + 6, 40, words, size=8.5, colour=QUIET)
    for x, _ in columns:
        chunk(x, 29, x > 16, False)
        chunk(x + (8 if x > 40 else 2), 15, False, x > 16)
    for y, d in ((31, 0), (17, 2)):
        s.arrow(28.6 + d, y, 37.4 + d, y)
        s.arrow(50.6 + d, y, 59.4 + (8 if d else 0), y)
    chunk(16, 3, False, False)
    chunk(60, 3, True, False)
    chunk(84, 3, False, True)
    s.arrow(66, 28.5, 66, 7.5, INK, zorder=1)
    s.arrow(78, 14.5, 84, 7.5, INK)
    s.arrow(72.6, 5, 83.4, 5, BAD, lw=1.8)
    s.text(90, 11.5, t("A's half is gone,\nwithout an error", "separuh dari A hilang,\ntanpa galat"), size=8.5, colour=BAD, bold=True, ha="center", va="bottom")


@figure("11-growth", 40)
def growth(s, t):
    # which 64-day chunk each month of 2017 writes to, as in section 1 of Chapter 11
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    ends = np.cumsum(days)
    names = t("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec", "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des").split()
    left, cell, y0 = 27, 5.9, 6
    s.text(1, 37, t("chunks of 64 days", "chunk 64 hari"), bold=True, ha="left")
    total = 0
    for m in range(12):
        s.text(left + (m + 0.5) * cell, 34, names[m], size=8.5)
        first, last = (ends[m] - days[m]) // 64, (ends[m] - 1) // 64
        for c in range(6):
            y = y0 + (5 - c) * 4.4
            touched, begun = first <= c <= last, any((ends[q] - days[q]) // 64 <= c <= (ends[q] - 1) // 64 for q in range(m))
            total += touched
            s.rect(left + m * cell, y, cell, 4.4, READ if touched and begun else (BLUE if touched else REST))
    for c in range(6):
        a, b = c * 64 + 1, min((c + 1) * 64, 365)
        s.text(left - 1, y0 + (5 - c) * 4.4 + 2.2, t(f"days {a} to {b}", f"hari {a} sampai {b}"), size=8.5, ha="right", colour=QUIET)
    s.key(left, 3, [(BLUE, t("written for the first time", "ditulis pertama kali")), (READ, t("written again", "ditulis ulang")), (REST, t("not touched", "tidak disentuh"))])
    s.text(99, 37, t("the month that arrives", "bulan yang datang"), size=8.5, ha="right", colour=QUIET)


@figure("11-virtual", 42)
def virtual(s, t):
    s.card(1, 29, 26, 11, t("the zarr library asks\nfor a name", "pustaka zarr meminta\nsebuah nama"), size=8.5)
    s.text(14, 26.6, "c/10/5/9", mono=True, colour=READ, bold=True)
    s.arrow(27.8, 34.5, 36.2, 34.5, INK)
    s.card(37, 14, 26, 26, edge=BLUE)
    s.text(50, 37, t("the list of chunks", "daftar chunk"), bold=True)
    s.text(50, 34, t("name, file, position, length", "nama, file, letak, panjang"), size=7.5, colour=QUIET)
    for k in range(6):
        s.rect(39, 29.5 - k * 2.7, 22, 2.4, READ if k == 2 else DATA, lw=0.5)
    s.text(82, 38, t("netCDF files, where they are", "file netCDF, di tempatnya"), bold=True, ha="center")
    rng = np.random.default_rng(3)
    for f, y in ((2017, 28.5), (2018, 14.5)):
        s.text(66, y + 3, str(f), size=8.5, ha="left")
        x = 71
        for k in range(14):
            w = 1.3 + rng.random() * 1.1
            s.rect(x, y, w, 6, READ if (f, k) == (2017, 9) else REST, lw=0.6)
            if (f, k) == (2017, 9):
                spot = (x + w / 2, y)
            x += w
        s.frame(71, y, x - 71, 6, LINE, 1)
    s.arrow(61.5, 25.3, spot[0], spot[1] - 0.4, READ, bend=0.16, lw=1.8)
    s.card(1, 1, 98, 9, fill="#fff6f1", edge=READ)
    s.text(50, 5.5, t("One range request brings the bytes. No file is copied, and the list is small enough to share.",
                      "Satu permintaan rentang mengambil byte-nya. Tidak ada file yang disalin, dan daftarnya cukup kecil untuk dibagikan."), size=8.5)


@figure("11-padding", 32)
def padding(s, t):
    # 365 days in chunks of 31: the twelfth chunk holds 24 days and 7 of padding
    k = 98 / 744
    for y, title, true_lengths in ((18, t("chunks of one length: 744 days", "chunk dengan satu panjang: 744 hari"), False),
                                   (4, t("true lengths: 730 days", "panjang sebenarnya: 730 hari"), True)):
        x = 1.0
        for year in (0, 1):
            for c in range(12):
                real = 31 if c < 11 else 24
                s.rect(x, y, real * k, 5, (DATA, MID)[year], lw=0.7)
                x += real * k
                if c == 11 and not true_lengths:
                    s.rect(x, y, 7 * k, 5, BAD, lw=0.4)
                    x += 7 * k
            if year == 0:
                s.line([x, x], [y - 0.8, y + 6], INK, 1.2)
                s.text(x + 0.6, y - 2, t("1 January 2018", "1 Januari 2018"), size=8.5, ha="left")
        s.text(1, y + 7.3, title, bold=True, ha="left")
        s.text(1 + 180 * k, y + 2.5, "2017", size=8.5)
        s.text(x - 180 * k, y + 2.5, "2018", size=8.5)
    s.text(99, 25.3, t("7 days of padding: every date in 2018 is late", "7 hari pengisi: setiap tanggal di 2018 terlambat"), size=8.5, colour=BAD, bold=True, ha="right")
