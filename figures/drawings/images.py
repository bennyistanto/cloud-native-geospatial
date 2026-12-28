"""Part III: Cloud Optimized GeoTIFF."""
import numpy as np

from .kit import BAD, BLUE, DATA, GOOD, INDEX, INK, LINE, MID, QUIET, READ, REST, figure, number

CLASSES = {10: "#006400", 30: "#ffff4c", 40: "#f096ff", 50: "#fa0000"}               # the colours of ESA WorldCover


@figure("06-strips-blocks", 43)
def strips_blocks(s, t):
    side, y0 = 30, 6
    window = (0.56, 0.30, 0.22, 0.20)                          # the same window in both, as shares of the image
    for x0, title, blocks in ((8, t("strips", "strip"), False), (58, t("blocks", "blok"), True)):
        s.text(x0 + side / 2, y0 + side + 4, title, bold=True, size=10)
        if blocks:
            n = 6
            for r in range(n):
                for c in range(n):
                    hit = c / n < window[0] + window[2] and (c + 1) / n > window[0] and r / n < window[1] + window[3] and (r + 1) / n > window[1]
                    s.rect(x0 + c * side / n, y0 + r * side / n, side / n, side / n, READ if hit else REST)
        else:
            n = 24
            for r in range(n):
                hit = r / n < window[1] + window[3] and (r + 1) / n > window[1]
                s.rect(x0, y0 + r * side / n, side, side / n, READ if hit else REST, lw=0.7)
        s.frame(x0 + window[0] * side, y0 + window[1] * side, window[2] * side, window[3] * side, lw=2.2)
    s.text(23, 3, t("the full width, for a narrow window", "selebar gambar, untuk jendela yang sempit"), size=8.5, colour=QUIET)
    s.text(73, 3, t("only the blocks that it touches", "hanya blok yang tersentuh"), size=8.5, colour=QUIET)
    s.text(48, 24, t("the same\nwindow", "jendela\nyang sama"), size=8.5)
    s.arrow(43.8, 22, 31.8, 18, INK, lw=1)
    s.arrow(52.2, 22, 74.4, 18, INK, lw=1)


@figure("06-pyramid", 48)
def pyramid(s, t):
    levels = [(3600, "30 m"), (1800, "60 m"), (900, "120 m"), (450, "250 m")]         # Chapter 6, section 2
    x = 2
    for width, pixel in levels:
        side = 36 * width / 3600
        n = -(-width // 1024)
        for r in range(n):
            for c in range(n):
                w = min(1024, width - c * 1024) / width * side
                h = min(1024, width - r * 1024) / width * side
                s.rect(x + c * 1024 / width * side, 43 - r * 1024 / width * side - h, w, h, DATA if width == 3600 else MID, lw=1.2)
        lo, hi = 0.36, 0.53                                    # the window, at the same place on each level
        s.frame(x + lo * side, 43 - 0.62 * side, (hi - lo) * side, 0.14 * side, READ, lw=2)
        s.text(x + side / 2, 43 - side - 2.2, t(f"{width} x {width}", f"{width:,} x {width:,}".replace(",", ".")), size=8.5, bold=True)
        s.text(x + side / 2, 43 - side - 4.8, t(f"{n * n} block" + ("s" if n > 1 else ""), f"{n * n} blok") + f", {pixel}", size=8, colour=QUIET)
        x += side + (7 if width > 1800 else 9)
    s.text(3, 46, t("full image", "gambar penuh"), size=9, ha="left", colour=QUIET)
    s.text(46, 46, t("overviews: smaller copies in the same file", "overview: salinan lebih kecil dalam file yang sama"), size=9, ha="left", colour=QUIET)
    s.text(46, 13, t("The same window at each level: from many pixels to a few.\nThe reader takes the coarsest level that is still fine enough,\nand fetches the blocks that the window touches.",
                     "Jendela yang sama di setiap tingkat: dari banyak piksel\nmenjadi sedikit. Pembaca memilih tingkat terkasar yang masih\ncukup rinci, lalu mengambil blok yang tersentuh jendela."), size=8.5, ha="left")


@figure("06-predictor", 43)
def predictor(s, t):
    values = np.array([202.24382, 201.94496, 197.95316, 193.19562], dtype=">f4")      # the heights that Chapter 6 prints
    raw = np.frombuffer(values.tobytes(), dtype=np.uint8).reshape(4, 4)               # one row for each value
    shades = [INDEX, BLUE, MID, DATA]
    w, h, x0 = 5.6, 4.6, 6
    s.text(x0, 40.5, t("four heights, 4 bytes each", "empat ketinggian, masing-masing 4 byte"), size=8.5, ha="left", colour=QUIET)
    for v in range(4):
        s.text(x0 + (v * 4 + 2) * w, 37.7, number(t, f"{values[v]:.2f} m"), size=8.5, bold=True)
        for b in range(4):
            s.rect(x0 + (v * 4 + b) * w, 31, w, h, shades[b], words=str(raw[v, b]), size=8.5)
    grouped = raw.T.ravel()
    s.text(x0, 26.2, t("1. all first bytes together, then all second bytes, and so on", "1. semua byte pertama dikumpulkan, lalu semua byte kedua, dan seterusnya"), size=8.5, ha="left", colour=QUIET)
    for k in range(16):
        s.rect(x0 + k * w, 19.5, w, h, shades[k // 4], words=str(grouped[k]), size=8.5)
    difference = np.diff(grouped.astype(int), prepend=0) % 256
    s.text(x0, 14.7, t("2. each byte replaced by its difference from the one before", "2. setiap byte diganti dengan selisihnya dari byte sebelumnya"), size=8.5, ha="left", colour=QUIET)
    for k in range(16):
        small = difference[k] == 0
        s.rect(x0 + k * w, 8, w, h, READ if small else REST, words=str(difference[k]), size=8.5)
    s.text(x0, 3.6, t("Real rows are longer, with long runs of zeros and other small numbers: easy to compress.",
                      "Baris yang sebenarnya lebih panjang, dengan deret panjang nol dan angka kecil lain: mudah dikompresi."), size=8.5, ha="left")


@figure("07-block-size", 36)
def block_size(s, t):
    side, y0, extent = 22, 7, 2048
    window = (700, 830, 256)                                   # column, row and size of the window, in pixels
    for p, block in enumerate((128, 256, 512, 1024)):
        x0 = 2 + p * 25
        n, k = extent // block, side / extent
        touched = 0
        for r in range(n):
            for c in range(n):
                hit = (c * block < window[0] + window[2] and (c + 1) * block > window[0]
                       and r * block < window[1] + window[2] and (r + 1) * block > window[1])
                touched += hit
                s.rect(x0 + c * block * k, y0 + side - (r + 1) * block * k, block * k, block * k, READ if hit else REST, lw=0.7)
        s.frame(x0 + window[0] * k, y0 + side - (window[1] + window[2]) * k, window[2] * k, window[2] * k, lw=1.8)
        s.text(x0 + side / 2, y0 + side + 3, t(f"blocks of {block}", f"blok {block:,}".replace(",", ".")), bold=True, size=9)
        share = f"{100 * window[2] ** 2 / (touched * block ** 2):.1f}".removesuffix(".0")
        s.text(x0 + side / 2, 3.2, t(f"{touched} blocks,\n{share}% of them used", f"{touched} blok,\n" + share.replace(".", ",") + "% terpakai"), size=8.5, colour=QUIET)


@figure("07-overview-classes", 41)
def overview_classes(s, t):
    pixels = np.array([[10, 10, 50, 50], [10, 40, 50, 50], [10, 10, 10, 50], [10, 10, 40, 10]])
    codes, counts = np.unique(pixels, return_counts=True)
    mode, mean = int(codes[counts.argmax()]), pixels.mean()
    nearest = int(pixels[2, 2])
    cell = 6.2
    for r in range(4):
        for c in range(4):
            v = int(pixels[r, c])
            s.rect(3 + c * cell, 28 - r * cell, cell, cell, CLASSES[v], words=str(v), size=9, colour="white" if v in (10, 50) else INK)
    s.text(3 + 2 * cell, 37.3, t("16 pixels of land cover", "16 piksel tutupan lahan"), size=9, bold=True)
    s.arrow(30, 22, 39, 22, INK)
    rows = (("NEAREST", nearest, t("one of the pixels: a real class", "salah satu piksel: kelas yang nyata"), GOOD),
            ("MODE", mode, t("the most common class", "kelas yang paling sering muncul"), GOOD),
            ("AVERAGE", mean, t("closest code 30: grassland, which is not there", "kode terdekat 30: padang rumput, yang tidak ada di sana"), BAD))
    for k, (name, value, words, colour) in enumerate(rows):
        y = 28 - k * 9.6
        fill = CLASSES[int(value)] if value in CLASSES else CLASSES[30]
        s.rect(41, y, cell, cell, fill, edge=LINE, words=f"{value:.0f}", size=9, colour="white" if value in (10, 50) else INK)
        s.text(49.5, y + 4.5, name, mono=True, bold=True, ha="left", size=9)
        s.text(49.5, y + 1.4, words, ha="left", size=8.5, colour=colour)
    s.key(3, 3.2, [(CLASSES[10], t("10 trees", "10 pepohonan")), (CLASSES[30], t("30 grassland", "30 padang rumput")),
                   (CLASSES[40], t("40 cropland", "40 lahan pertanian")), (CLASSES[50], t("50 built-up", "50 lahan terbangun"))])


@figure("08-points-by-block", 41)
def points_by_block(s, t):
    rng = np.random.default_rng(8)
    pts = rng.uniform(0.04, 0.96, (14, 2))
    side, y0, n = 28, 7, 4
    for x0, grouped in ((8, False), (61, True)):
        cells = (pts * n).astype(int)
        keys = cells[:, 1] * n + cells[:, 0]
        for r in range(n):
            for c in range(n):
                s.rect(x0 + c * side / n, y0 + r * side / n, side / n, side / n, "#fbd0b8" if (r * n + c) in keys else REST)
        order = np.argsort(keys, kind="stable") if grouped else np.arange(len(pts))
        q = pts[order]
        s.line(x0 + q[:, 0] * side, y0 + q[:, 1] * side, LINE, 0.9)
        s.dots(x0 + pts[:, 0] * side, y0 + pts[:, 1] * side, INK, 20)
        reads = len(set(keys)) if grouped else len(pts)
        s.text(x0 + side / 2, 38, t("sorted by block", "diurutkan menurut blok") if grouped else t("point after point", "titik demi titik"), bold=True)
        s.text(x0 + side / 2, 3.4, t(f"{len(pts)} points, {reads} blocks read" if grouped else f"{len(pts)} points, {reads} blocks read,\nsome again and again",
                                     f"{len(pts)} titik, {reads} blok dibaca" if grouped else f"{len(pts)} titik, {reads} blok dibaca,\nsebagian berulang kali"), size=8.5, colour=QUIET)
    s.arrow(40, 21, 57, 21, INK)
    s.text(48.5, 24, t("sort first", "urutkan dulu"), size=8.5)


@figure("08-share", 35)
def share(s, t):
    built = np.array([[1, 1, 0], [0, 1, 0], [0, 1, 0]])
    cell, y0 = 7, 7
    codes = np.array([[50, 50, 40], [10, 50, 40], [10, 50, 10]])
    for x0, title in ((2, t("land cover, 10 m", "tutupan lahan, 10 m")), (38, t("built-up: yes or no", "terbangun: ya atau tidak"))):
        for r in range(3):
            for c in range(3):
                v = int(codes[r, c]) if x0 == 2 else int(built[r, c])
                fill = CLASSES[v] if x0 == 2 else (READ if v else REST)
                s.rect(x0 + c * cell, y0 + (2 - r) * cell, cell, cell, fill, words=str(v), size=9.5, colour="white" if v in (10, 50, 1) else INK)
        s.text(x0 + 1.5 * cell, 31.5, title, bold=True, size=9)
    s.rect(75, y0, 3 * cell, 3 * cell, "#f9b48f", words=number(t, f"{built.mean():.2f}"), size=15)
    s.text(75 + 1.5 * cell, 31.5, t("one height pixel, 30 m", "satu piksel ketinggian, 30 m"), bold=True, size=9)
    s.arrow(24.5, 17.5, 36.5, 17.5, INK)
    s.arrow(60.5, 17.5, 73.5, 17.5, INK)
    s.text(67, 20.3, t("average", "rata-rata"), size=8.5)
    s.text(12.5, 3.4, t("codes: never average", "kode: jangan dirata-ratakan"), size=8.5, colour=BAD)
    s.text(48.5, 3.4, t("numbers: may be averaged", "angka: boleh dirata-ratakan"), size=8.5, colour=GOOD)
    s.text(85.5, 3.4, t("44% of it is built-up", "44% di antaranya terbangun"), size=8.5, colour=QUIET)
