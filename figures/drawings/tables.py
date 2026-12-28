"""Parts I and II: range requests, the tools, GeoParquet."""
import json
from pathlib import Path

import numpy as np

from .kit import BAD, BLUE, DATA, GOOD, INDEX, INK, LINE, MID, QUIET, READ, REST, figure


@figure("01-range-request", 37)
def range_request(s, t):
    for y, part, title, ask, answer in (
            (20, False, t("Download", "Mengunduh"), t("GET the file", "GET file"), t("200: everything", "200: seluruhnya")),
            (1.5, True, t("Range request", "Permintaan rentang"), t("GET, bytes 32 to 38 million", "GET, byte 32 sampai 38 juta"),
             t("206: just that part", "206: bagian itu saja"))):
        s.text(1, y + 14, title, size=10.5, bold=True, ha="left")
        s.card(1, y + 1.5, 19, 9.5, t("your\nprogram", "program\nAnda"))
        s.card(55, y + 1.5, 44, 9.5)
        s.text(77, y + 13, t("a file on a web server, 46 MB", "sebuah file di server web, 46 MB"), size=8.5, colour=QUIET)
        s.rect(57, y + 4, 40, 4.5, REST if part else READ, edge=LINE)
        if part:
            s.rect(85, y + 4, 5, 4.5, READ, edge=LINE)
        s.arrow(21, y + 8.3, 54, y + 8.3)
        s.text(37.5, y + 10, ask, size=8.5)
        s.arrow(54, y + 4.2, 21, y + 4.2, READ, lw=1.8 if part else 6)
        s.text(37.5, y + 1.6, answer, size=8.5, colour=READ, bold=True)


@figure("01-waiting", 41)
def waiting(s, t):
    left, wait, move = 25, 8.0, 1.6

    def request(x, y, bytes_, h=3.0):
        s.rect(x, y, wait, h, REST, edge=LINE, lw=0.6)
        s.rect(x + wait, y, bytes_, h, READ, edge=LINE, lw=0.6)
        return x + wait + bytes_

    s.text(1, 33.3, t("4 small pieces,\none after the other", "4 potongan kecil,\nsatu demi satu"), ha="left", size=8.5)
    x = left
    for _ in range(4):
        x = request(x, 32, move)
    s.text(1, 22.5, t("4 small pieces,\nat the same time", "4 potongan kecil,\nbersamaan"), ha="left", size=8.5)
    for k in range(4):
        end = request(left, 25.6 - k * 3.1, move, 2.7)
    s.text(1, 10.8, t("1 long piece,\ngaps included", "1 potongan panjang,\ntermasuk celahnya"), ha="left", size=8.5)
    request(left, 9.5, 12)
    s.arrow(left, 5.6, 99, 5.6, LINE)
    s.text(99, 3.4, t("time", "waktu"), size=8.5, colour=QUIET, ha="right")
    s.line([left, left], [5.6, 37], LINE, 0.8)
    s.text(x + 1.5, 33.5, t("waits 4 times", "menunggu 4 kali"), size=8.5, ha="left", colour=QUIET)
    s.text(end + 1.5, 20.9, t("the waits overlap", "waktu tunggunya bertumpuk"), size=8.5, ha="left", colour=QUIET)
    s.text(left + wait + 13.5, 11, t("waits once, moves bytes that nobody needs", "menunggu sekali, memindahkan byte yang tidak diperlukan"),
           size=8.5, ha="left", colour=QUIET)
    s.key(left, 39.3, [(REST, t("waiting for the answer", "menunggu jawaban")), (READ, t("bytes on their way", "byte dalam perjalanan"))])


@figure("02-tools", 45)
def tools(s, t):
    s.card(1, 34, 98, 10, fill="#f6f8f8")
    s.text(4, 39, t("your notebook", "notebook Anda"), bold=True, ha="left")
    s.text(97, 39, "Python: geopandas, NumPy, xarray, matplotlib", ha="right", colour=QUIET, size=8.5)
    s.card(1, 18, 47, 13, edge=BLUE)
    s.text(24.5, 27.5, "DuckDB", bold=True, size=11)
    s.text(24.5, 24.4, t("tables, with SQL", "tabel, dengan SQL"), colour=QUIET, size=8.5)
    s.rect(4, 19.6, 20, 3.4, DATA, words="spatial", mono=True, size=8.5)
    s.rect(25, 19.6, 20, 3.4, DATA, words="httpfs", mono=True, size=8.5)
    s.card(52, 18, 47, 13, edge=BLUE)
    s.text(75.5, 27.5, "GDAL, rasterio", bold=True, size=11)
    s.text(75.5, 24.4, t("rasters", "raster"), colour=QUIET, size=8.5)
    s.rect(55, 19.6, 41, 3.4, DATA, words=t("settings: no needless requests", "pengaturan: tanpa permintaan sia-sia"), size=8.5)
    s.arrow(24.5, 31.5, 24.5, 33.7, style="<|-|>")
    s.arrow(75.5, 31.5, 75.5, 33.7, style="<|-|>")
    s.card(1, 1, 60, 11, fill="#fff6f1", edge=READ)
    s.text(31, 8.4, t("files on web servers, read in parts", "file di server web, dibaca sebagian"), bold=True, size=9)
    s.text(31, 4.6, "GeoParquet   COG   Zarr   STAC", colour=QUIET)
    s.card(65, 1, 34, 11, fill="#f6f8f8")
    s.text(82, 8.4, t("files on your disk", "file di diska Anda"), bold=True, size=9)
    s.text(82, 4.6, "data/   sample-data/", mono=True, size=8.5, colour=QUIET)
    for x1, x2 in ((18, 18), (56, 50)):
        s.arrow(x2, 12.4, x1, 17.7, READ, style="<|-|>")
    s.arrow(35, 17.7, 68, 12.4, LINE, style="<|-|>")
    s.arrow(85, 17.7, 85, 12.4, LINE, style="<|-|>")


@figure("02-axis-order", 48)
def axis_order(s, t):
    land = json.loads((Path(__file__).parent / "land-110m.json").read_text())        # Natural Earth, public domain
    x0, y0, k = 12, 3, 0.21                                   # map corner; units per degree

    def at(lon, lat):
        return x0 + (lon + 180) * k, y0 + (lat + 90) * k
    s.rect(*at(-180, -90), 360 * k, 180 * k, "#eef5fd", edge=LINE)
    for ring in land:
        s.shape([at(*p) for p in ring], fill="#d5dadb", edge="none", lw=0, zorder=3)
    s.line([at(-180, 0)[0], at(180, 0)[0]], [at(0, 0)[1]] * 2, LINE, 0.7, "--")
    for lat in (-90, 0, 90):
        s.text(x0 - 1, at(0, lat)[1], f"{lat}", size=8, ha="right", colour=QUIET)
    s.text(4, at(0, 0)[1], t("latitude", "lintang"), size=8.5, rotation=90, colour=QUIET)
    good, bad = at(110.37, -7.80), (at(-7.80, 0)[0], at(0, 110.37)[1])
    s.dots(*[[v] for v in good], colour=GOOD, size=60, edgecolors="white", linewidths=1)
    s.dots(*[[v] for v in bad], colour=BAD, size=60)
    s.text(good[0] + 2, good[1] - 3.8, t("(110.37, -7.80)\nlongitude first", "(110.37, -7.80)\nbujur lebih dulu"), size=8.5, ha="center", colour=GOOD, bold=True,
           bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 1.5})
    s.text(bad[0] + 2.2, bad[1], t("read as latitude first: 110 degrees north does not exist",
                                   "dibaca lintang lebih dulu: 110 derajat utara tidak ada"), size=8.5, ha="left", colour=BAD, bold=True)


@figure("03-file-anatomy", 47)
def file_anatomy(s, t):
    y, h = 33, 7
    s.rect(1, y, 5, h, INK, words="PAR1", size=7, mono=True)
    for k in range(3):
        s.rect(6 + k * 22, y, 22, h, (DATA, MID, DATA)[k], words=t(f"row group {k + 1}", f"row group {k + 1}"))
    s.rect(72, y, 17, h, INDEX, words="footer")
    s.rect(89, y, 5, h, QUIET, words=t("length", "panjang"), size=6.5)
    s.rect(94, y, 5, h, INK, words="PAR1", size=7, mono=True)
    s.text(1, y + h + 2, t("first byte", "byte pertama"), size=8, ha="left", colour=QUIET)
    s.text(99, y - 2, t("last byte", "byte terakhir"), size=8, ha="right", colour=QUIET)
    s.arrow(91.5, y + h + 0.3, 80, y + h + 0.3, READ, bend=0.55)
    s.text(77, y + h + 4.6, t("1. read the end: where is the footer?", "1. baca akhirnya: di mana footer?"), size=8.5, colour=READ, bold=True, ha="right")
    s.arrow(76, y - 0.3, 44, y - 0.3, READ, bend=-0.22)
    s.text(63, y - 6, t("2. the footer says where each piece is", "2. footer menunjukkan letak setiap bagian"), size=8.5, colour=READ, bold=True, ha="left")
    s.line([28, 1], [y, 22], LINE, 0.9, ":")
    s.line([50, 56], [y, 22], LINE, 0.9, ":")
    widths = (5, 7, 5, 6, 32)
    names = ("a", "b", "c", "bbox", t("geometry", "geometry"))
    x = 1
    for w, n in zip(widths, names, strict=True):
        s.rect(x, 15, w, h, READ if n == "geometry" else MID, words=n, size=8, mono=True)
        x += w
    s.text(58, 18.5, t("a column chunk for each column", "satu column chunk untuk setiap kolom"), size=8.5, ha="left", colour=QUIET)
    s.line([24, 24], [15, 10], LINE, 0.9, ":")
    s.line([56, 78], [15, 10], LINE, 0.9, ":")
    for k in range(5):
        s.rect(24 + k * 10.8, 3, 10.8, h, "#fbd0b8", words=t(f"page {k + 1}", f"page {k + 1}"), size=8)
    s.text(22.5, 6.5, t("pages, each\ncompressed alone", "page, masing-masing\ndikompresi sendiri"), size=8.5, ha="right", colour=QUIET)


@figure("03-wkb", 27)
def wkb(s, t):
    # the first bytes of the first village, as Chapter 3 prints them
    groups = [("01", t("byte\norder", "urutan\nbyte"), INDEX), ("06 00 00 00", t("type 6:\nmultipolygon", "tipe 6:\nmultipolygon"), BLUE),
              ("02 00 00 00", t("2 parts", "2 bagian"), MID), ("01", t("byte\norder", "urutan\nbyte"), INDEX),
              ("03 00 00 00", t("type 3:\npolygon", "tipe 3:\npolygon"), BLUE), ("01 00 00 00", t("1 ring", "1 ring"), MID),
              ("19 00 00 00", t("25 points", "25 titik"), MID)]
    x = 1
    for code, words, fill in groups:
        w = 5.6 if code == "01" else 15.2
        s.rect(x, 17, w, 6, fill, words=code, mono=True, size=8.5)
        s.text(x + w / 2, 12.9, words, size=8)
        x += w
    s.rect(1, 2, 43, 5.5, DATA, words="2c 2f ff 0f da 99 5b ...", mono=True, size=8.5)
    s.rect(44, 2, 43, 5.5, DATA, words="...", mono=True, size=8.5)
    s.text(1, 9, t("then the points, 16 bytes each:  longitude (8 bytes)", "lalu titik-titiknya, masing-masing 16 byte:  bujur (8 byte)"), size=8, ha="left", colour=QUIET)
    s.text(65.5, 9, t("latitude (8 bytes)", "lintang (8 byte)"), size=8, colour=QUIET)
    s.text(89, 4.7, t("and so on", "dan seterusnya"), size=8, ha="left", colour=QUIET)


@figure("03-skip", 44)
def skip(s, t):
    cols = ["id", "names", "class", "height", "bbox", "geometry"]
    widths = [12, 11, 9, 9, 10, 25]
    y0, h = 6, 5.4
    x = 21
    for name, w in zip(cols, widths, strict=True):
        wanted = name in ("bbox", "geometry")
        s.text(x + w / 2, y0 + 5 * h + 1.8, name, mono=True, size=8.5, colour=INK if wanted else QUIET, bold=wanted)
        for r in range(5):
            hit = r == 2 and wanted
            s.rect(x, y0 + (4 - r) * h, w, h, READ if hit else REST)
        x += w
    for r in range(5):
        s.text(20, y0 + (4 - r) * h + h / 2, f"row group {r + 1}", size=8.5, ha="right", colour=INK if r == 2 else QUIET, bold=r == 2)
    s.text(21, 41.5, t("columns that the query does not name: skipped", "kolom yang tidak disebut kueri: dilewati"), size=8.5, ha="left", colour=QUIET)
    s.line([21.5, 61.5], [38.3, 38.3], LINE, 1)
    s.text(58, 3, t("row groups whose limits rule them out: skipped", "row group yang batasnya tidak cocok: dilewati"), size=8.5, colour=QUIET)


@figure("04-hilbert", 40)
def hilbert(s, t):
    def curve(n):
        pts = []
        for d in range(4 ** n):
            x = y = 0
            q, k = d, 1
            while k < 2 ** n:
                rx = 1 & (q // 2)
                ry = 1 & (q ^ rx)
                if ry == 0:
                    if rx == 1:
                        x, y = k - 1 - x, k - 1 - y
                    x, y = y, x
                x, y = x + k * rx, y + k * ry
                q //= 4
                k *= 2
            pts.append((x, y))
        return np.array(pts, dtype=float)
    colours = [DATA, "#a5cdf8", MID, BLUE]
    for p, n in enumerate((1, 2, 4)):
        x0, y0, side = 2 + p * 33.5, 4, 29
        pts = (curve(n) + 0.5) / 2 ** n
        for q in range(4):                                    # one colour for each quarter of the file
            part = pts[len(pts) * q // 4:len(pts) * (q + 1) // 4]
            lo = np.floor(part.min(0) * 2) / 2
            s.rect(x0 + lo[0] * side, y0 + lo[1] * side, side / 2, side / 2, colours[q])
        s.line(x0 + pts[:, 0] * side, y0 + pts[:, 1] * side, INDEX, 1.8)
        s.dots([x0 + pts[0, 0] * side], [y0 + pts[0, 1] * side], READ, 34)
        s.text(x0 + side / 2, 36, t(f"{4 ** n} cells", f"{4 ** n} sel"), size=9)
    s.text(2, 1.6, t("The file starts at the orange dot. Each quarter of the file, one shade, is one quarter of the map.",
                     "File dimulai di titik oranye. Setiap perempat file, satu warna, adalah seperempat peta."), size=8.5, ha="left", colour=QUIET)


@figure("04-page-index", 33)
def page_index(s, t):
    hits = (7, 8, 15)
    for y, with_index, title in ((19, False, t("without a page index", "tanpa page index")), (4, True, t("with a page index", "dengan page index"))):
        s.text(1, y + 9, title, bold=True, ha="left", size=9.5)
        for k in range(20):
            s.rect(1 + k * 3.7, y, 3.7, 6, READ if (not with_index or k in hits) else REST)
        for k in hits:
            s.dots([1 + k * 3.7 + 1.85], [y + 3], INK, 14)
        if with_index:
            s.rect(78, y, 5, 6, INDEX)
            s.text(80.5, y + 8, t("index", "indeks"), size=8.5, colour=INDEX)
            for k in hits:
                s.arrow(80, y - 0.3, 1 + k * 3.7 + 1.85, y - 0.3, INDEX, lw=0.9, bend=-0.08)
        s.rect(83, y, 9, 6, INDEX, words="footer", size=8)
    s.text(93, 22, t("fetch\nthe row\ngroup", "ambil\nseluruh\ngroup"), size=8, ha="left", colour=READ, bold=True)
    s.text(93, 7, t("fetch\n3 pages", "ambil\n3 page"), size=8, ha="left", colour=READ, bold=True)
    s.key(40, 28.2, [(REST, t("a page of the row group", "satu page dari row group")), (READ, t("fetched", "diambil"))])
    s.dots([86], [28.2], INK, 14)
    s.text(87.5, 28.2, t("rows wanted", "baris dicari"), size=8.5, ha="left", colour=QUIET)


@figure("05-three-skips", 42)
def three_skips(s, t):
    s.text(15, 39.5, t("1. choose the files", "1. pilih file"), bold=True, size=9.5)
    for r in range(8):
        for c in range(8):
            s.rect(2 + c * 3.3, 9 + r * 3.3, 3, 3, READ if (r, c) == (4, 5) else REST)
    s.text(15, 4.5, t("the catalogue lists\nthe box of each file", "katalog mencatat\nkotak setiap file"), size=8.5, colour=QUIET)
    s.text(50, 39.5, t("2. choose the row groups", "2. pilih row group"), bold=True, size=9.5)
    for k in range(9):
        s.rect(39, 9 + k * 2.9, 22, 2.6, READ if k in (4, 5) else REST)
    s.text(50, 4.5, t("the footer holds the\nlimits of each group", "footer menyimpan\nbatas setiap group"), size=8.5, colour=QUIET)
    s.text(85, 39.5, t("3. choose the columns", "3. pilih kolom"), bold=True, size=9.5)
    for k in range(7):
        s.rect(73 + k * 3.5, 9, 3.2, 26, READ if k in (2, 6) else REST)
    s.text(85, 4.5, t("the query names\nwhat it needs", "kueri menyebut\nyang diperlukan"), size=8.5, colour=QUIET)
    s.line([21.5, 39], [25.2, 35], READ, 0.9, ":")
    s.line([21.5, 39], [22.2, 9], READ, 0.9, ":")
    s.line([61, 73], [26.4, 35], READ, 0.9, ":")
    s.line([61, 73], [20.6, 9], READ, 0.9, ":")


@figure("05-small-files", 38)
def small_files(s, t):
    def file(x, y, w, data, read_foot, read_data):
        s.rect(x, y, w, data, READ if read_data else DATA, edge=LINE, lw=0.5)
        s.rect(x, y - 1.7, w, 1.7, READ if read_foot else INDEX, edge=LINE, lw=0.5)
    s.text(12, 35.5, t("one file", "satu file"), bold=True)
    file(4, 9, 16, 22, True, False)
    s.rect(4, 17, 16, 3, READ, edge=LINE, lw=0.5)
    s.text(12, 3.4, t("1 footer,\nthen the piece", "1 footer,\nlalu bagiannya"), size=8.5, colour=QUIET)
    s.text(45, 35.5, t("many files", "banyak file"), bold=True)
    s.text(80, 35.5, t("many files and an index", "banyak file dan indeks"), bold=True)
    for x0, index in ((30, False), (66, True)):
        for r in range(4):
            for c in range(8):
                hit = (r, c) == (1, 4)
                file(x0 + c * 3.7, 11 + r * 6.2, 2.9, 3, hit or not index, hit)
    s.text(45, 3.4, t("every footer, only to learn\nthat the file is not needed", "semua footer, hanya untuk tahu\nbahwa filenya tidak diperlukan"), size=8.5, colour=QUIET)
    s.rect(96.5, 9.3, 3, 22, READ, edge=LINE, lw=0.5)
    s.text(98, 20, t("index", "indeks"), rotation=90, colour="white", size=8.5, zorder=8)
    s.text(80, 3.4, t("the index, then one footer\nand one piece", "indeks, lalu satu footer\ndan satu bagian"), size=8.5, colour=QUIET)
