"""Hero image of the two home pages (en/index.qmd, id/index.qmd) and the card for links to the site: the idea of the
tutorial in one picture. A file covers a whole landscape, and a reader takes only the blocks it needs.

The landscape is the plain between the Menoreh hills and Gunungkidul with the city of Yogyakarta, from the elevation
model of Chapter 7 (`data/dem_diy.tif`) as shaded relief, and every building of Chapter 12 (`data/buildings_diy.parquet`)
counted by the middle of its bounding box: the darker, the more crowded. The white lines are the real blocks of the GeoTIFF. The blocks that
touch the city are in colour, as if they were the only ones fetched; the rest is grey.

Reads data/, so run Chapters 3, 7 and 12 first. Writes assets/hero/hero.webp, 1800 x 517 px like the hero of the other
OSGeo Indonesia tutorials, and assets/hero/card.jpg, 1200 x 630 px, and prints the numbers that the caption uses.
Run from the repository root: python figures/hero.py
"""
import warnings
from pathlib import Path

import duckdb
import geopandas as gpd
import matplotlib
import numpy as np
import rasterio
from matplotlib.colors import LightSource, LinearSegmentedColormap
from PIL import Image, ImageDraw
from rasterio.windows import Window

matplotlib.use("Agg")
warnings.filterwarnings("ignore", category=DeprecationWarning)

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "data", ROOT / "assets" / "hero"
OUT.mkdir(parents=True, exist_ok=True)
SCALE = 2                                                # drawn at twice the size, then reduced
LAND = LinearSegmentedColormap.from_list("land", ["#dcefe3", "#a9d3b5", "#e3d9a8", "#c79a5b", "#8a5a35"])
CROWD = LinearSegmentedColormap.from_list("crowd", ["#ffd9a0", "#f47230", "#b8330f", "#6d1408"])


def draw(name, width, height, columns, centre, **options):
    """One picture, `columns` pixels of the elevation model wide, around `centre` (longitude, latitude)."""
    with rasterio.open(DATA / "dem_diy.tif") as dem:
        block = dem.block_shapes[0][0]
        rows = round(columns * height / width)
        row, col = dem.index(*centre)
        left = min(max(col - columns // 2, 0), dem.width - columns)
        top = min(max(row - rows // 2, 0), dem.height - rows)
        heights = dem.read(1, window=Window(left, top, columns, rows))
        t = dem.transform
    w, h = width * SCALE, height * SCALE
    size = w / columns                                   # picture pixels for one pixel of the elevation model
    big = np.asarray(Image.fromarray(heights).resize((w, h), Image.BICUBIC))
    shade = LightSource(315, 45).hillshade(big, vert_exag=3, dx=30.9 / size, dy=30.9 / size)
    norm = np.clip(big / 600, 0, 1) ** 0.6
    colour = LAND(norm)[..., :3] * (0.45 + 0.65 * shade[..., None])
    grey = np.repeat((0.70 + 0.28 * shade)[..., None], 3, axis=2)

    x, y = duckdb.sql(f"""SELECT (bbox.xmin + bbox.xmax) / 2 AS x, (bbox.ymin + bbox.ymax) / 2 AS y
                          FROM '{(DATA / 'buildings_diy.parquet').as_posix()}'""").fetchnumpy().values()
    px = ((np.asarray(x) - t.c) / t.a - left) * size
    py = ((np.asarray(y) - t.f) / t.e - top) * size
    seen = (px >= 0) & (px < w) & (py >= 0) & (py < h)
    count, _, _ = np.histogram2d(py[seen], px[seen], bins=(h, w), range=((0, h), (0, w)))
    count = sum(np.roll(count, (i, k), (0, 1)) for i in (-1, 0, 1) for k in (-1, 0, 1)) / 9 * size ** 2          # buildings per pixel of the model
    ink = (count / (count + 3))[..., None]             # 0 without buildings, near 1 where they are crowded

    # the blocks that touch the city
    villages = gpd.read_parquet(DATA / "villages.parquet")
    city = villages[villages["WADMKK"] == "Kota Yogyakarta"].union_all()
    inv = ~t
    (x0, y0), (x1, y1) = inv * (city.bounds[0], city.bounds[3]), inv * (city.bounds[2], city.bounds[1])
    c0, c1, r0, r1 = int(x0 // block), int(x1 // block), int(y0 // block), int(y1 // block)
    box = [round((c0 * block - left) * size), round((r0 * block - top) * size),
           round(((c1 + 1) * block - left) * size), round(((r1 + 1) * block - top) * size)]
    fetched = np.zeros((h, w, 1))
    fetched[max(box[1], 0):box[3], max(box[0], 0):box[2]] = 1

    vivid = colour * (1 - ink ** 0.5) + CROWD(np.clip(ink[..., 0] * 1.35 - 0.12, 0, 1))[..., :3] * ink ** 0.5
    faint = grey * (1 - 0.42 * ink)
    image = Image.fromarray((np.clip(vivid * fetched + faint * (1 - fetched), 0, 1) * 255).astype("uint8"))
    pen = ImageDraw.Draw(image)
    for k in range(-(-left // block), (left + columns) // block + 1):
        pen.line([((k * block - left) * size, 0), ((k * block - left) * size, h)], fill="white", width=2 * SCALE)
    for k in range(-(-top // block), (top + rows) // block + 1):
        pen.line([(0, (k * block - top) * size), (w, (k * block - top) * size)], fill="white", width=2 * SCALE)
    pen.rectangle(box, outline="#0e3d7e", width=3 * SCALE)
    image.resize((width, height), Image.LANCZOS).save(OUT / name, **options)

    inside = (px >= box[0]) & (px < box[2]) & (py >= box[1]) & (py < box[3])
    km = t.a * 111.32
    print(f"{name}: {columns * km * np.cos(np.radians(centre[1])):.0f} by {rows * km:.0f} km, blocks of {block} pixels, "
          f"{(c1 - c0 + 1) * (r1 - r0 + 1)} of them in colour; {seen.sum():,} buildings, {inside.sum():,} in colour; "
          f"{(OUT / name).stat().st_size / 1000:.0f} kB")


draw("hero.webp", 1800, 517, 3000, (110.40, -7.795), quality=86, method=6)
draw("card.jpg", 1200, 630, 1500, (110.375, -7.80), quality=88)
