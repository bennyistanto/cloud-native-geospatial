"""Part V: DuckDB."""
import json
import math
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon, box

from .kit import BAD, BLUE, DATA, GOOD, INDEX, INK, LINE, MID, QUIET, READ, REST, figure, number

LAND = Path(__file__).parent / "land-110m.json"               # Natural Earth, public domain


@figure("12-relations", 37)
def relations(s, t):
    cases = ((t("inside", "di dalam"), (0.45, 0.5), True, True), (t("on the border", "di atas batas"), (1.0, 0.5), False, True),
             (t("outside", "di luar"), (1.3, 0.62), False, False))
    s.text(1, 11.5, "ST_Contains", mono=True, ha="left", size=9)
    s.text(1, 5, "ST_Intersects", mono=True, ha="left", size=9)
    for k, (title, (px, py), contains, intersects) in enumerate(cases):
        x0 = 26 + k * 25
        s.text(x0 + 8, 34.5, title, bold=True)
        s.rect(x0, 16, 14, 14, DATA, edge=INDEX, lw=2)
        s.dots([x0 + px * 14], [16 + py * 14], READ, 80, edgecolors="white", linewidths=1)
        for y, value in ((11.5, contains), (5, intersects)):
            s.text(x0 + 7, y, t("true", "true") if value else "false", bold=True, colour=GOOD if value else BAD, mono=True, size=9.5)
    s.line([1, 99], [8.3, 8.3], REST, 1)


def village():
    return Polygon([(1.2, 2.0), (2.6, 0.7), (4.4, 1.3), (5.7, 0.6), (7.4, 1.9), (7.1, 3.6), (7.7, 5.2), (6.2, 6.6), (4.7, 6.1),
                    (3.4, 7.3), (1.7, 6.4), (2.0, 4.8), (0.7, 3.6)])


@figure("12-grid", 45)
def grid(s, t):
    shape, k = village(), 4.6
    for x0, cut in ((2, False), (45, True)):
        def at(p, x0=x0):
            return x0 + p[0] * k, 4 + p[1] * k
        if not cut:
            s.shape([at(p) for p in shape.exterior.coords], DATA, INDEX, 2)
            s.dots(*zip(*[at(p) for p in shape.exterior.coords], strict=True), INDEX, 16)
        else:
            inside = border = 0
            for r in range(8):
                for c in range(8):
                    cell = box(c, r, c + 1, r + 1)
                    if shape.contains(cell):
                        inside += 1
                        s.shape([at(p) for p in cell.exterior.coords], MID, "white", 0.8)
                    elif shape.intersection(cell).area > 0:
                        border += 1
                        s.shape([at(p) for p in cell.exterior.coords], "white", REST, 0.8)
                        piece = shape.intersection(cell)
                        for g in getattr(piece, "geoms", [piece]):
                            s.shape([at(p) for p in g.exterior.coords], "#fbd0b8", READ, 1)
                    else:
                        s.shape([at(p) for p in cell.exterior.coords], "white", REST, 0.8)
            s.shape([at(p) for p in shape.exterior.coords], "none", INDEX, 2, zorder=4)
    s.text(20, 42.5, t("one village, one long border", "satu desa, satu batas panjang"), bold=True)
    s.text(63, 42.5, t("cut by a grid", "dipotong oleh grid"), bold=True)
    s.rect(85, 27, 3, 3, MID, edge=LINE)
    s.text(85, 22.4, t(f"{inside} whole cells:\nno test at all", f"{inside} sel utuh:\ntanpa uji apa pun"), size=8.5, ha="left")
    s.rect(85, 14, 3, 3, "#fbd0b8", edge=READ)
    s.text(85, 8.6, t(f"{border} border cells:\ntest against a\nshort piece", f"{border} sel tepi:\nuji terhadap\npotongan pendek"), size=8.5, ha="left")


@figure("13-grid-table", 35)
def grid_table(s, t):
    values = np.array([[12, 15, 21], [11, 14, 19], [9, 12, 16]])
    shades = ["#eef5fd", DATA, "#a5cdf8", MID]
    cell = 7.4
    for r in range(3):
        for c in range(3):
            v = int(values[r, c])
            s.rect(5 + c * cell, 21 - r * cell, cell, cell, shades[min(3, (v - 8) // 4)], words=str(v), size=10.5)
            if r == 0:
                s.text(5 + (c + 0.5) * cell, 30, str(c), size=8.5, colour=QUIET)
        s.text(3.6, 21 - (r - 0.5) * cell, str(r), size=8.5, colour=QUIET)
    s.frame(5 + cell, 21 - cell, cell, cell, READ, 2.6)
    s.text(5 + 1.5 * cell, 33, t("array: the place is the position", "array: tempatnya adalah posisinya"), size=9, bold=True)
    s.arrow(32, 17, 47, 17, INK, style="<|-|>")
    s.text(39.5, 20, t("one row for\neach pixel", "satu baris\nper piksel"), size=8.5)
    s.text(74, 33, t("table: the place is in the columns", "tabel: tempatnya ada di kolom"), size=9, bold=True)
    widths = 13
    for c, h in enumerate(("row", "col", "height")):
        s.rect(54 + c * widths, 27, widths, 3.4, INDEX, words=h, mono=True, size=8.5)
    for i, (r, c) in enumerate(((0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2))):
        hit = (r, c) == (1, 1)
        for j, v in enumerate((r, c, int(values[r, c]))):
            s.rect(54 + j * widths, 23.6 - i * 3.4, widths, 3.4, "#fbd0b8" if hit else "#f6f8f8", words=str(v), size=8.5, mono=True)
    s.text(73.5, 4.4, "...", size=10)


@figure("13-gap", 38)
def gap(s, t):
    # a table without the pixels of column 3 and 4: the row before is not the neighbour
    heights = {0: 8, 1: 6, 2: 3, 5: 4, 6: 7, 7: 9}
    for x0, by_place, title in ((3, False, "lag(height)"), (55, True, "RANGE BETWEEN 1 PRECEDING ...")):
        s.text(x0, 35.5, title, bold=True, mono=True, ha="left", size=9)
        for c in range(8):
            x = x0 + c * 5
            if c in heights:
                s.rect(x, 12, 5, heights[c] * 1.35, MID if c != 5 else READ)
            else:
                s.rect(x, 12, 5, 1.2, "white", edge=LINE, lw=0.8)
            s.text(x + 2.5, 10, str(c), size=8.5, colour=QUIET)
        s.text(x0 + 20, 7.9, t("sea, left out", "laut, dibuang"), size=8, colour=QUIET)
        if not by_place:
            s.arrow(x0 + 27.5, 18.5, x0 + 12.5, 17.5, BAD, bend=0.5, lw=1.8)
            s.text(x0 + 20, 25.5, t("the row before", "baris sebelumnya"), size=8.5, colour=BAD, bold=True)
            s.text(x0, 3.3, t("takes column 2 as the neighbour of column 5:\na slope between two shores", "menganggap kolom 2 tetangga kolom 5:\nkemiringan di antara dua pantai"), size=8.5, ha="left")
        else:
            s.arrow(x0 + 27.5, 18.5, x0 + 22.5, 18.5, GOOD, lw=1.8)
            s.text(x0 + 20, 25.5, t("the column before: empty", "kolom sebelumnya: kosong"), size=8.5, colour=GOOD, bold=True)
            s.text(x0, 3.3, t("looks for column 4, finds nothing,\nand answers NULL", "mencari kolom 4, tidak menemukan apa pun,\ndan menjawab NULL"), size=8.5, ha="left")


@figure("13-doubling", 43)
def doubling(s, t):
    n, x0, w = 17, 27, 4.35
    for row, step in enumerate((1, 2, 4, 8)):
        y = 34 - row * 8.6
        s.text(1, y, t(f"after {row} joins:" if row != 1 else "after 1 join:", f"setelah {row} penggabungan:") if row else t("to begin with:", "pada awalnya:"), ha="left", size=8.5)
        s.text(1, y - 2.4, t(f"{step} step" + ("s" if step > 1 else ""), f"{step} langkah"), ha="left", size=9, bold=True, va="center")
        s.line([x0, x0 + (n - 1) * w], [y - 1.2] * 2, REST, 3, zorder=1)
        for k in range(0, n - 1, step):
            s.arrow(x0 + k * w, y - 0.4, x0 + (k + step) * w, y - 0.4, READ if k == 0 else LINE, lw=1.8 if k == 0 else 1.0, bend=-0.32 if step < 8 else -0.2)
        s.dots(x0 + np.arange(n) * w, [y - 1.2] * n, INDEX, 24)
    s.text(x0 + (n - 1) * w, 41, t("the pit", "cekungan"), size=8.5, ha="right", colour=QUIET)
    s.text(x0, 41, t("a pixel", "sebuah piksel"), size=8.5, ha="left", colour=QUIET)
    s.text(1, 0.9, t("Each join puts two known jumps end to end, so ten joins reach 1,024 steps.", "Setiap penggabungan menyambung dua lompatan, jadi sepuluh penggabungan mencapai 1.024 langkah."),
           size=8.5, ha="left", va="bottom", colour=QUIET)


@figure("14-kinds", 33)
def kinds(s, t):
    house = [(0, 0), (9, 0), (9, 5), (5, 5), (5, 8), (0, 8)]
    other = [(0.8, -0.8), (10.4, -0.4), (10, 5.6), (5.6, 5.2), (5.2, 9), (0.4, 8.6)]
    items = ((t("same", "sama"), house, house, "hotel", "hotel"), (t("edited", "disunting"), house, house, "-", "hotel"),
             (t("redrawn", "digambar ulang"), house, other, "", ""), (t("added", "ditambahkan"), None, house, "", ""),
             (t("removed", "dihapus"), house, None, "", ""))
    s.text(1, 23.5, t("old", "lama"), ha="left", bold=True, size=9)
    s.text(1, 10, t("new", "baru"), ha="left", bold=True, size=9)
    for k, (title, old, new, a, b) in enumerate(items):
        x0 = 11 + k * 18
        s.text(x0 + 5, 31.5, title, bold=True, size=9.5)
        for y0, form, words, fill in ((19.5, old, a, DATA), (6, new, b, DATA)):
            if form is None:
                s.rect(x0, y0, 9, 8, "white", edge=REST)
                s.line([x0 + 2, x0 + 7], [y0 + 4, y0 + 4], LINE)
                continue
            changed = y0 == 6 and k in (1, 2, 3)
            s.shape([(x0 + px, y0 + py) for px, py in form], "#fbd0b8" if changed else fill, READ if changed else INDEX, 1.5)
            if words:
                s.text(x0 + 4.5, y0 + 2.5, words, size=8, mono=True)
    s.text(11, 1.8, t("the same identifier in both releases", "pengenal yang sama di kedua rilis"), size=8.5, colour=QUIET, ha="left")
    s.line([11, 61], [3.9, 3.9], LINE, 1)
    s.text(65, 1.8, t("in one release only", "hanya di satu rilis"), size=8.5, colour=QUIET, ha="left")
    s.line([65, 97], [3.9, 3.9], LINE, 1)


@figure("14-overlap", 30)
def overlap(s, t):
    for k, (dx, dy) in enumerate(((0, 0), (3, 2), (13, 0))):
        x0 = 4 + k * 33
        a, b = box(0, 0, 12, 10), box(dx, dy, dx + 12, dy + 10)
        for shape, fill, edge in ((a, DATA, INDEX), (b, "#fbd0b8", READ)):
            s.shape([(x0 + px, 12 + py) for px, py in shape.exterior.coords], fill, edge, 1.6)
        both = a.intersection(b)
        if both.area:
            s.shape([(x0 + px, 12 + py) for px, py in both.exterior.coords], BLUE, INDEX, 1.2, zorder=3)
        ratio = both.area / a.union(b).area
        s.text(x0 + 11, 7.3, number(t, f"{ratio:.2f}"), size=12, bold=True)
        s.text(x0 + 11, 3.2, (t("the same shape", "bentuk yang sama"), t("probably redrawn", "mungkin digambar ulang"), t("another place", "tempat lain"))[k], size=8.5, colour=QUIET)
    s.key(4, 27.5, [(DATA, t("removed", "dihapus")), ("#fbd0b8", t("added", "ditambahkan")), (BLUE, t("overlap: divide it by the area of all", "tumpang tindih: dibagi luas seluruhnya"))])


@figure("14-fingerprints", 36)
def fingerprints(s, t):
    rng = np.random.default_rng(14)
    old = rng.integers(0, 0xFFF, (4, 6))
    new = old.copy()
    changed = {(1, 4), (2, 1)}
    for r, c in changed:
        new[r, c] = rng.integers(0, 0xFFF)
    w, h = 7, 6
    for x0, grid_, title in ((3, old, t("old copy", "salinan lama")), (55, new, t("new copy", "salinan baru"))):
        s.text(x0 + 3 * w, 33.5, title, bold=True)
        for r in range(4):
            for c in range(6):
                s.rect(x0 + c * w, 7 + (3 - r) * h, w, h, READ if (r, c) in changed else REST, words=f"{grid_[r, c]:03x}", mono=True, size=8.5)
    s.text(50, 19, t("compare", "banding-\nkan"), size=8.5)
    s.text(50, 3.4, t("One number for each area. Only where the numbers differ are the rows needed.", "Satu angka untuk setiap area. Baris hanya diperlukan di tempat angkanya berbeda."), size=8.5, colour=QUIET)


@figure("15-address", 38)
def address(s, t):
    lines = (("https://earth-search.aws.element84.com/v1", INDEX, t("the service", "layanannya")), ("/search?", QUIET, t("what we ask it to do", "yang kita minta")),
             ("collections=sentinel-2-l2a", BLUE, t("which collection", "koleksi yang mana")),
             ("&bbox=110.0,-8.21,110.84,-7.54", GOOD, t("where: west, south, east, north", "di mana: barat, selatan, timur, utara")),
             ("&datetime=2026-07-01T00:00:00Z/...", READ, t("when: start / end", "kapan: awal / akhir")), ("&limit=...", BLUE, t("how many on each page", "berapa per halaman")))
    for k, (part, colour, words) in enumerate(lines):
        y = 33.5 - k * 5.9
        s.rect(1, y - 2, 1.2, 4, colour)
        s.text(3.5, y, part, mono=True, size=9.5, ha="left", colour=colour, bold=True)
        s.text(64, y, words, size=9, ha="left", colour=INK)
        s.line([3.7 + len(part) * 1.12, 62.8], [y, y], LINE, 0.8, ":")


@figure("15-pages", 28)
def pages(s, t):
    # 64 scenes found, 10 on each page, as section 2 of Chapter 15 finds
    w = 13.2
    for p in range(7):
        x0, n = 1 + p * 14.1, 10 if p < 6 else 4
        s.card(x0, 9, w, 13, edge=READ if p == 0 else LINE)
        for k in range(n):
            s.rect(x0 + 1.2 + (k % 5) * 2.2, 16.5 - (k // 5) * 4.4, 1.9, 3.6, READ if p == 0 else DATA)
        s.text(x0 + w / 2, 6.5, t(f"page {p + 1}", f"halaman {p + 1}"), size=8, colour=READ if p == 0 else QUIET, bold=p == 0)
        if p < 6:
            s.arrow(x0 + w - 3, 22.4, x0 + w + 4, 22.4, QUIET, bend=-0.6, lw=1)
    s.text(1, 2.5, t("the first answer: 10 scenes", "jawaban pertama: 10 citra"), size=8.5, colour=READ, bold=True, ha="left")
    s.text(99, 2.5, t("found: 64 scenes. Each page holds the link to the next.", "ditemukan: 64 citra. Setiap halaman memuat tautan ke berikutnya."), size=8.5, ha="right")
    s.text(40, 26.3, "next", mono=True, size=8.5, colour=QUIET)


@figure("15-two-days", 29)
def two_days(s, t):
    k, x0 = 1.9, 5                                             # one hour; the drawing starts at 26 May, 00:00 UTC
    event = 22 + 53 / 60
    months = t("May", "Mei")
    for y, shift, zone in ((17, 0, "UTC"), (6, 7, t("Yogyakarta, UTC+7", "Yogyakarta, UTC+7"))):
        cut = 24 - shift
        s.rect(x0, y, cut * k, 5, DATA, words=f"26 {months}")
        s.rect(x0 + cut * k, y, (48 - cut) * k, 5, MID, words=f"27 {months}")
        s.text(x0, y + 6.7, zone, ha="left", size=9, bold=True)
        s.text(x0 + cut * k, y - 1.5, t("00:00", "00.00"), size=8, colour=QUIET)
    x = x0 + event * k
    s.line([x, x], [4.5, 25], READ, 2.4, zorder=6)
    s.text(x, 27, t("one moment, two dates", "satu saat, dua tanggal"), bold=True, colour=READ, size=9)
    box_ = {"facecolor": "white", "edgecolor": "none", "pad": 1}
    s.text(x - 1.2, 14.8, t("22:53", "22.53"), size=8.5, ha="right", bold=True, bbox=box_)
    s.text(x + 1.2, 3.4, t("05:53", "05.53"), size=8.5, ha="left", bold=True, bbox=box_)


@figure("16-zoom", 33)
def zoom(s, t):
    lon, lat = 110.37, -7.80
    side = 21.5

    def world(x, y):                                          # shares of the web map, from the top left corner
        y = max(-85.05, min(85.05, y))
        return (x + 180) / 360, (1 - math.asinh(math.tan(math.radians(y))) / math.pi) / 2
    land = json.loads(LAND.read_text())
    px, py = world(lon, lat)
    for z in range(4):
        x0, y0, n = 2 + z * 25, 7, 2 ** z
        s.rect(x0, y0, side, side, "#eef5fd", edge="none")
        tx, ty = int(px * n), int(py * n)
        s.rect(x0 + tx * side / n, y0 + side - (ty + 1) * side / n, side / n, side / n, "#fbd0b8", edge="none")
        for ring in land:
            s.shape([(x0 + a * side, y0 + side - b * side) for a, b in (world(*p) for p in ring)], "#c9cfd1", "none", 0, zorder=3, alpha=0.8)
        for k in range(n + 1):
            s.line([x0 + k * side / n] * 2, [y0, y0 + side], INDEX, 0.7, zorder=4)
            s.line([x0, x0 + side], [y0 + k * side / n] * 2, INDEX, 0.7, zorder=4)
        s.frame(x0 + tx * side / n, y0 + side - (ty + 1) * side / n, side / n, side / n, READ, 2.2)
        s.dots([x0 + px * side], [y0 + side - py * side], INK, 14, zorder=7)
        s.text(x0 + side / 2, 31, f"zoom {z}", bold=True, size=9.5)
        s.text(x0 + side / 2, 3.6, t(f"tile {z}/{tx}/{ty}\nof {4 ** z}", f"tile {z}/{tx}/{ty}\ndari {4 ** z}"), size=8.5, colour=QUIET)


@figure("16-commands", 37)
def commands(s, t):
    points = [(2, 2), (8, 3), (9, 7), (4, 9)]
    k, x0, y0 = 2.8, 5, 4
    for v in range(11):
        s.line([x0 + v * k] * 2, [y0, y0 + 10 * k], REST, 0.8, zorder=1)
        s.line([x0, x0 + 10 * k], [y0 + v * k] * 2, REST, 0.8, zorder=1)

    def at(p):
        return x0 + p[0] * k, y0 + (10 - p[1]) * k             # y grows downwards in a tile
    s.shape([at(p) for p in points], DATA, "none", 0)
    s.arrow(*at((0, 0)), *at(points[0]), QUIET, dash=(0, (2, 2)))
    for a, b in zip(points, points[1:], strict=False):
        s.arrow(*at(a), *at(b), READ, lw=2)
    s.arrow(*at(points[-1]), *at(points[0]), INDEX, lw=2, dash=(0, (4, 2)))
    s.dots(*zip(*[at(p) for p in points], strict=True), INK, 26)
    for n, (p, d) in enumerate(zip(points, ((-1.9, -0.5), (1.4, 1.5), (1.8, 0), (-1.2, -1.6)), strict=True)):
        x, y = at(p)
        s.text(x + d[0], y + d[1], str(n + 1), size=9, bold=True)
    s.text(x0, y0 + 10 * k + 1.7, t("corner of the tile", "sudut tile"), size=8.5, ha="left", colour=QUIET)
    steps = [("1", t("move", "pindah"), "+2 +2", QUIET, "1"), ("2", t("line", "garis"), "+6 +1", READ, "2"), ("", "", "+1 +4", READ, "3"), ("", "", "-5 +2", READ, "4"), ("7", t("close", "tutup"), "", INDEX, "")]
    for x, words in ((46, t("command", "perintah")), (72, t("step", "langkah")), (89, t("point", "titik"))):
        s.text(x, 33.5, words, size=8.5, colour=QUIET, ha="left")
    for i, (code, name, step, colour, point) in enumerate(steps):
        y = 28.5 - i * 5.4
        if code:
            s.rect(46, y - 1.9, 4, 3.8, colour, words=code, mono=True, size=10)
            s.text(51.5, y, name, ha="left", size=9.5, bold=True)
        s.text(72, y, step, ha="left", mono=True, size=10)
        s.text(91, y, point, size=9.5)
    s.text(46, 2.2, t("Steps, not positions: small numbers take fewer bytes.", "Langkah, bukan posisi: angka kecil memakan lebih sedikit byte."), size=8.5, ha="left", colour=QUIET)
