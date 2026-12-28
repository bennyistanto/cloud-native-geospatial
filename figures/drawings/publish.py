"""Part VI: choosing, describing and publishing."""
import math

import numpy as np

from .kit import BAD, BLUE, DATA, GOOD, INDEX, INK, LINE, MID, QUIET, READ, REST, figure, number


@figure("17-decision", 56)
def decision(s, t):
    s.card(30, 47.5, 40, 7.5, t("What do people ask for most?", "Apa yang paling sering diminta?"), fill="#f6f8f8", bold=True)
    groups = ((t("pixels", "piksel"), 1, ((t("windows of\nan image", "jendela dari\nsebuah citra"), "COG"), (t("series and slices\nof a cube", "deret dan irisan\nsebuah kubus"), "Zarr"))),
              (t("shapes and tables", "bentuk dan tabel"), 34, ((t("columns, counts,\njoins", "kolom, hitungan,\njoin"), "GeoParquet"), (t("a few shapes,\nin a GIS program", "beberapa bentuk,\ndi program GIS"), "FlatGeobuf"))),
              (t("something else", "hal lain"), 67, ((t("a map in the\nbrowser", "peta di\nperamban"), "PMTiles"), (t("editing on one\ncomputer", "menyunting di\nsatu komputer"), "GeoPackage"), (t("handing over a\nfew shapes", "menyerahkan\nbeberapa bentuk"), "GeoJSON"))))
    for title, x, leaves in groups:
        s.arrow(50, 47.2, x + 16, 42.8, LINE)
        s.rect(x, 37, 32, 5.5, INDEX, words=title, bold=True, size=9.5)
        for k, (words, name) in enumerate(leaves):
            y = 26 - k * 11.5
            s.text(x + 0.5, y + 4.2, words, size=8.5, ha="left")
            s.arrow(x + 15.6, y + 4.2, x + 18, y + 4.2, LINE, lw=1)
            s.card(x + 18.3, y, 13.7, 8.4, name, edge=READ, fill="#fff6f1", bold=True, size=8)


@figure("18-links", 43)
def links(s, t):
    s.card(1, 16, 20, 11, t("catalogue", "katalog"), fill=INDEX, colour="white", edge=INDEX, bold=True)
    s.card(30, 16, 20, 11, t("collection", "koleksi"), fill=BLUE, colour="white", edge=BLUE, bold=True)
    s.text(11, 13, "catalog.json", mono=True, size=8, colour=QUIET)
    s.text(40, 13, "collection.json", mono=True, size=8, colour=QUIET)
    s.arrow(21.6, 23.5, 29.4, 23.5, INK)
    s.arrow(29.4, 19.5, 21.6, 19.5, LINE)
    for k, y in enumerate((30, 17.5, 5)):
        s.card(59, y, 16, 8, t(f"item {k + 1}", f"item {k + 1}"), fill=DATA, edge=MID, bold=True)
        s.arrow(50.6, 22.5 + (1 - k) * 1.6, 58.4, y + 4.8, INK)
        s.arrow(58.4, y + 2.6, 50.6, 20.7 + (1 - k) * 1.6, LINE)
        s.card(84, y, 15, 8, t("the data file", "file datanya"), edge=READ, fill="#fff6f1", size=8)
        s.arrow(75.6, y + 4, 83.4, y + 4, READ, lw=1.8)
    s.text(67, 40.7, t("what, where, when", "apa, di mana, kapan"), size=8.5, colour=QUIET)
    s.text(91.5, 40.7, t("asset", "aset"), size=8.5, colour=QUIET)
    s.arrow(1, 4.6, 6, 4.6, INK)
    s.text(7, 4.6, t("child, item: down", "child, item: ke bawah"), size=8.5, ha="left", colour=QUIET)
    s.arrow(6, 1.6, 1, 1.6, LINE)
    s.text(7, 1.6, t("parent: up. All relative, so the folder can move.", "parent: ke atas. Semua relatif, jadi foldernya bisa dipindah."), size=8.5, ha="left", colour=QUIET)


@figure("18-one-file", 36)
def one_file(s, t):
    # the counts of section 6 of Chapter 18: 661 requests for the folder, 3 for the table
    s.text(22, 33.5, t("a folder of items", "folder berisi item"), bold=True)
    for r in range(22):
        for c in range(30):
            s.rect(2 + c * 1.35, 8 + r * 1.05, 1.1, 0.8, READ, lw=0)
    s.text(22, 4, t("a request for every item: 661", "satu permintaan per item: 661"), size=9, colour=READ, bold=True)
    s.text(77, 33.5, t("the same items as rows of one Parquet file", "item yang sama sebagai baris satu file Parquet"), bold=True, size=8.5)
    for k in range(8):
        s.rect(57, 28.4 - k * 2.5, 40, 2.3, READ if k == 5 else REST)
    s.rect(57, 8, 40, 2.6, READ)
    s.text(77, 9.3, "footer", colour="white", size=8, zorder=8)
    s.text(77, 4, t("the footer, then one row group: 3", "footer, lalu satu row group: 3"), size=9, colour=READ, bold=True)
    s.arrow(45, 19, 54, 19, INK)


@figure("19-pmtiles", 34)
def pmtiles(s, t):
    parts = ((8, INDEX, "header"), (13, BLUE, t("root\ndirectory", "direktori\nakar")), (13, REST, "metadata\nJSON"))
    x = 1
    for w, fill, words in parts:
        s.rect(x, 17, w, 9, fill, words=words, size=7.5)
        x += w
    for k in range(16):
        s.rect(x + k * 4, 17, 4, 9, READ if k == 9 else DATA)
    s.text(x + 14, 21.5, "tiles", bold=True, zorder=8)
    s.line([1, 1, 41, 41], [27.2, 28.4, 28.4, 27.2], READ, 1.8)
    s.text(1, 31, t("request 1: the first 16,384 bytes, always enough to find the way", "permintaan 1: 16.384 byte pertama, selalu cukup untuk menemukan jalan"), size=8.5, colour=READ, bold=True, ha="left")
    s.arrow(15.5, 16.6, x + 38, 16.6, READ, bend=0.18, lw=1.8)
    s.text(1, 6.5, t("The directory says at which byte each tile starts\nand how long it is.", "Direktori menyebutkan di byte ke berapa setiap tile\ndimulai dan berapa panjangnya."), size=8.5, ha="left", colour=QUIET)
    s.text(x + 38, 13.8, t("request 2: one tile", "permintaan 2: satu tile"), size=8.5, colour=READ, bold=True, ha="left")


@figure("19-join", 38)
def join(s, t):
    shapes = {"A": [(2, 8), (12, 6), (14, 17), (4, 19)], "B": [(12, 6), (25, 8), (24, 18), (14, 17)], "C": [(4, 19), (14, 17), (24, 18), (22, 29), (8, 30)]}
    colour = {"A": DATA, "B": MID, "C": INDEX}
    names = {"A": (8, 12.5), "B": (19, 12.5), "C": (14.5, 24)}
    s.text(14, 35.5, t("tiles: shapes and codes", "tile: bentuk dan kode"), bold=True, size=9)
    s.text(50, 35.5, t("a small file: numbers", "file kecil: angka"), bold=True, size=9)
    s.text(85, 35.5, t("the browser joins them", "peramban menyatukannya"), bold=True, size=9)
    for x0, coloured in ((0, False), (72, True)):
        for name, ring in shapes.items():
            s.shape([(x0 + a, b) for a, b in ring], colour[name] if coloured else "white", "white" if coloured else INDEX, 1.6)
            s.text(x0 + names[name][0], names[name][1], name, bold=True, colour="white" if coloured and name == "C" else INK, mono=True)
    for i, (code, value) in enumerate((("A", 12), ("B", 48), ("C", 95))):
        s.rect(41, 24 - i * 5, 8, 4.6, "#f6f8f8", words=code, mono=True)
        s.rect(49.4, 24 - i * 5, 10, 4.6, colour[code], words=str(value), mono=True)
    s.text(31.5, 19, "+", size=18, colour=QUIET)
    s.arrow(62, 19, 70, 19, INK)
    s.text(14, 2.8, t("cut once", "dipotong sekali"), size=8.5, colour=QUIET)
    s.text(50, 2.8, t("replaced whenever the numbers change", "diganti setiap kali angkanya berubah"), size=8.5, colour=QUIET)


@figure("20-terrarium", 30)
def terrarium(s, t):
    height = 2909.8
    total = height + 32768
    red, rest = divmod(total, 256)
    green, part = divmod(rest, 1)
    blue = round(part * 256)
    r, g = int(red), int(green)
    s.card(1, 11, 18, 10, t(f"{height} m", f"{height:,} m".translate(str.maketrans(",.", ".,"))), bold=True, size=11)
    s.arrow(19.8, 16, 26.6, 16, INK)
    s.text(23.2, 19, "+ 32768", size=8, mono=True, colour=QUIET)
    for k, (value, fill, words) in enumerate(((r, "#c0392b", t("steps of 256 m", "langkah 256 m")), (g, "#1e8449", t("metres", "meter")), (blue, "#2159c4", t("parts of a metre", "bagian dari satu meter")))):
        x = 28 + k * 18
        s.rect(x, 11, 16.5, 10, fill, words=str(value), size=15, colour="white", bold=True)
        s.text(x + 8.2, 23.5, (t("red", "merah"), t("green", "hijau"), t("blue", "biru"))[k], bold=True, size=9)
        s.text(x + 8.2, 8.2, words, size=8.5, colour=QUIET)
    s.arrow(81.5, 16, 87, 16, INK)
    s.rect(88, 11, 10.5, 10, f"#{r:02x}{g:02x}{blue:02x}", edge=LINE)
    s.text(93.2, 23.5, t("the pixel", "pikselnya"), bold=True, size=9)
    back = r * 256 + g + blue / 256 - 32768
    s.text(28, 3.2, f"{r} * 256 + {g} + {blue} / 256 - 32768 = {back:.1f}", mono=True, size=9, ha="left")


def web_area(lat):
    """How much larger an area is on the web map than on the WGS 84 ellipsoid, at a latitude in degrees."""
    e2, phi = 0.00669438, math.radians(lat)
    return (1 - e2 * math.sin(phi) ** 2) ** 2 / ((1 - e2) * math.cos(phi) ** 2)


@figure("20-stretch", 37)
def stretch(s, t):
    for k, (lat, place) in enumerate(((0, t("equator", "khatulistiwa")), (-7.8, "Yogyakarta"), (45, "45°"), (60, "60°"))):
        side = 9 * math.sqrt(web_area(lat))
        x0 = (4, 25, 47, 74)[k]
        s.rect(x0, 11, side, side, "#fbd0b8", edge=READ, lw=1.6)
        s.rect(x0, 11, 9, 9, MID, edge=INDEX, lw=1.2, zorder=4)
        s.text(x0, 34.5, place, bold=True, ha="left")
        s.text(x0, 6.8, t("counted area", "luas terhitung"), size=8.5, ha="left", colour=QUIET)
        s.text(x0, 3.2, number(t, f"x {web_area(lat):.2f}"), size=10.5, ha="left", bold=True)
    s.key(47, 31.4, [(MID, t("true size", "ukuran sebenarnya")), ("#fbd0b8", t("on the web map", "di peta web"))])


@figure("20-pipeline", 27)
def pipeline(s, t):
    steps = ((t("build", "bangun"), t("read the sources,\nwrite the files", "baca sumber,\ntulis file"), BLUE), (t("check", "periksa"), t("sizes, checksums,\nwhat the map needs", "ukuran, sidik data,\nkebutuhan peta"), READ),
             (t("publish", "terbitkan"), t("GitHub Pages", "GitHub Pages"), GOOD))
    for k, (title, words, colour) in enumerate(steps):
        x = 1 + k * 36.5
        s.card(x, 12, 25, 13, edge=colour, lw=1.8)
        s.text(x + 12.5, 21.6, title, bold=True, size=10.5, colour=colour)
        s.text(x + 12.5, 16.6, words, size=8.5, colour=QUIET)
        if k < 2:
            s.arrow(x + 25.8, 18.5, x + 35.8, 18.5, INK)
            s.text(x + 30.8, 20.5, t("passed", "lulus") if k else "", size=8, colour=GOOD)
    s.arrow(50, 11.6, 50, 7, BAD, lw=1.6)
    s.text(50, 4, t("failed: stop here, the old map stays online", "gagal: berhenti di sini, peta lama tetap daring"), size=8.5, colour=BAD, bold=True)
