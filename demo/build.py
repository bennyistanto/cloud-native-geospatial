"""Build the live map of the tutorial: every file it needs, in one folder that any static web server can serve.

    pip install -r demo/requirements.txt
    python demo/build.py _site/demo

Villages and buildings come from sample-data/, heights and land cover from public COGs, of which only the parts for
Yogyakarta are read. Chapters 18 to 20 explain the steps. The GitHub Actions workflow runs this after Quarto.
"""
import base64
import hashlib
import json
import shutil
import sys
import time
import urllib.request
import warnings
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.io import MemoryFile
from rasterio.shutil import copy as copy_raster
from rasterio.transform import from_origin
from rasterio.vrt import WarpedVRT
from rasterio.windows import from_bounds

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import catalogue
import pmtiles

ROOT = HERE.parent
warnings.filterwarnings("ignore")                              # PNG tiles know no place, and rasterio says so for each one
BOX = (110.0, -8.21, 110.84, -7.54)
WIDE = (109.4, -8.75, 111.45, -7.0)                             # what the map can show; the terrain goes this far when zoomed out
WORLD = 40075016.68557849
DEM = "/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{0}/{0}.tif"
COVER = "/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S09E108_Map.tif"
GDAL = {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "GDAL_HTTP_MAX_RETRY": "4", "GDAL_HTTP_RETRY_DELAY": "2"}

# The map libraries are copied into the site, so that visitors contact no other server. Each file must match its checksum.
LIBRARIES = {
    "maplibre-gl.mjs": ("maplibre-gl@6.23.1/dist/maplibre-gl.mjs", "+Z6zvoWNgoK7fQLHtVI+cztaHb0u2fzYDKBDnZ7isvU="),
    "maplibre-gl-worker.mjs": ("maplibre-gl@6.23.1/dist/maplibre-gl-worker.mjs", "4/y26/EvYZImcBk4e51DDIQwOngQLoJwNA9TZgmdvVc="),
    "maplibre-gl.css": ("maplibre-gl@6.23.1/dist/maplibre-gl.css", "+T/hjl2XrgJTzSRmeB5fsPRFBPiVBrjXputZE8EKXwg="),
    "pmtiles.js": ("pmtiles@4.5.0/dist/pmtiles.js", "yvmBvEb2Mn7n5l1dyWTYnTimn2DtyivUxciQwhtVTGw="),
    "cog-protocol.js": ("@geomatico/maplibre-cog-protocol@0.10.0/dist/index.js", "eOQq6BclxpFyl8WqMkrNQPUlgCM2taUxnZ3aDyJpPuw="),
    "maplibre-gl-LICENSE.txt": ("maplibre-gl@6.23.1/LICENSE.txt", "7l/AWgZ36vaWAdLH2w2ezWzCfDq8HQczvJ7TRwfPjvI="),
    "cog-protocol-LICENSE.txt": ("@geomatico/maplibre-cog-protocol@0.10.0/LICENSE", "GnL/EfjjQKqedcMqWXShKExvlnfa25qrlJuS3M/8tSo="),
}


def libraries(out):
    (out / "lib").mkdir(exist_ok=True)
    for name, (address, checksum) in LIBRARIES.items():
        with urllib.request.urlopen(f"https://unpkg.com/{address}", timeout=60) as answer:
            data = answer.read()
        found = base64.b64encode(hashlib.sha256(data).digest()).decode()
        assert found == checksum, f"{name} is not the file this page was tested with"
        (out / "lib" / name).write_bytes(data)
    (out / "lib" / "README.txt").write_text(
        "maplibre-gl 6.23.1 (BSD-3-Clause), pmtiles 4.5.0 (BSD-3-Clause), @geomatico/maplibre-cog-protocol 0.10.0 (MIT).\n"
        "Unchanged copies from npm. The licence texts are beside this file.\n", encoding="utf-8")
    shutil.copy(HERE / "PMTILES-LICENSE.txt", out / "lib" / "pmtiles-LICENSE.txt")


def tile_range(z, box=BOX):
    """First and last column and row of the tiles that touch the box."""
    n, lat = 2 ** z, np.radians([box[3], box[1]])
    y = (1 - np.log(np.tan(lat) + 1 / np.cos(lat)) / np.pi) / 2 * n
    return int((box[0] + 180) / 360 * n), int((box[2] + 180) / 360 * n), int(y[0]), int(y[1])


# --- heights -----------------------------------------------------------------------------------------------------

def heights(crs, transform, width, height, overview=None):
    """Heights on any grid, from as many COGs as it touches. Sea, where no file exists, is 0."""
    out = np.zeros((height, width), dtype="float32")
    west, south, east, north = rasterio.warp.transform_bounds(crs, "EPSG:4326", *rasterio.transform.array_bounds(height, width, transform))
    for lat in range(int(np.floor(south)), int(np.floor(north)) + 1):
        for lon in range(int(np.floor(west)), int(np.floor(east)) + 1):
            name = f"Copernicus_DSM_COG_10_S{-lat:02}_00_E{lon:03}_00_DEM"
            options = {} if overview is None else {"OVERVIEW_LEVEL": overview}
            try:
                source = rasterio.open(DEM.format(name), **options)
            except rasterio.errors.RasterioIOError as error:
                if "404" not in str(error) and "not exist" not in str(error).lower():
                    raise                                       # a real failure must not turn land into sea
                continue
            with source, WarpedVRT(source, crs=crs, transform=transform, width=width, height=height,
                                   resampling=Resampling.bilinear, nodata=-9999, src_nodata=None, add_alpha=False) as view:
                part = view.read(1)
                out = np.where(part > -9000, part, out)
    return out


def terrarium(height):
    """Heights as colours: red * 256 + green + blue / 256 - 32768. Rounded to 1/8 m, which the PNG packs better."""
    value = np.round(height * 8).astype("int64") * 32 + 32768 * 256
    return np.stack([value >> 16, value >> 8 & 255, value & 255]).astype("uint8")


def png(bands):
    with MemoryFile() as memory:
        with memory.open(driver="PNG", width=bands.shape[2], height=bands.shape[1], count=len(bands), dtype="uint8", ZLEVEL=9) as image:
            image.write(bands)
        return memory.read()


def terrain(out, zooms=(9, 10, 11, 12)):
    def level(z):
        x0, x1, y0, y1 = tile_range(z, WIDE if z <= 11 else BOX)
        size = WORLD / 2 ** z / 256
        place = from_origin(x0 * 256 * size - WORLD / 2, WORLD / 2 - y0 * 256 * size, size, size)
        wide, high = (x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256
        with rasterio.Env(**GDAL):
            grid = terrarium(heights("EPSG:3857", place, wide, high, {9: 2, 10: 1, 11: 0}.get(z)))
        return {(z, x0 + i, y0 + j): png(grid[:, j * 256:(j + 1) * 256, i * 256:(i + 1) * 256])
                for j in range(high // 256) for i in range(wide // 256)}
    with ThreadPoolExecutor(4) as pool:
        tiles = {k: v for part in pool.map(level, zooms) for k, v in part.items()}
    pmtiles.write(out / "terrain.pmtiles", tiles, "png", WIDE, {"name": "terrain", "encoding": "terrarium", "attribution": "Copernicus DEM"})


# --- land cover --------------------------------------------------------------------------------------------------

def landcover(out):
    """A COG on the grid of web maps, because the plugin in the browser does not reproject."""
    with rasterio.Env(**GDAL), rasterio.open(COVER) as source:
        window = from_bounds(*BOX, source.transform).round_offsets().round_lengths()
        data, place, palette = source.read(1, window=window), source.window_transform(window), source.colormap(1)
    profile = dict(driver="GTiff", width=data.shape[1], height=data.shape[0], count=1, dtype="uint8", crs="EPSG:4326", transform=place, nodata=0)
    with MemoryFile() as memory:
        with memory.open(**profile) as image:
            image.write(data, 1)
            image.write_colormap(1, palette)
        with memory.open() as image:
            copy_raster(image, out / "landcover.tif", driver="COG", TILING_SCHEME="GoogleMapsCompatible", COMPRESS="DEFLATE", LEVEL="9",
                        WARP_RESAMPLING="NEAREST", OVERVIEW_RESAMPLING="MODE", ADD_ALPHA="NO")
    return data, place


# --- villages and buildings --------------------------------------------------------------------------------------

def vector_tiles(con, table, layer, columns, zooms, tolerance):
    """Tiles of a table with the columns id and geometry (EPSG:3857). `tolerance` is in units of the tile's grid."""
    con.sql(f"""CREATE OR REPLACE MACRO tile_x(x, z) AS floor((x / {WORLD} + 0.5) * 2**z)::INT;
                CREATE OR REPLACE MACRO tile_y(y, z) AS floor((0.5 - y / {WORLD}) * 2**z)::INT""")
    fields, tiles = ", ".join(f"'{c}': {c}" for c in columns), {}
    for z in zooms:
        if tolerance:                                           # all polygons together, so that shared borders stay shared
            shapes = f"""
                WITH one AS (SELECT list(id ORDER BY id) AS ids,
                                    ST_CoverageSimplify(list(geometry::GEOMETRY ORDER BY id)::GEOMETRY[], {tolerance * WORLD / 2 ** z / 4096}::DOUBLE, true) AS g FROM {table}),
                     parts AS (SELECT ids, unnest(ST_Dump(g)) AS d FROM one)
                SELECT ids[d.path[1]] AS id, ST_Collect(list(d.geom)) AS geometry FROM parts GROUP BY 1"""
        else:
            shapes = f"SELECT id, geometry FROM {table}"
        rows = con.sql(f"""
            WITH shapes AS MATERIALIZED ({shapes}),
                 a AS (SELECT *, unnest(range(tile_x(ST_XMin(geometry), {z}), tile_x(ST_XMax(geometry), {z}) + 1))::INT AS x FROM shapes),
                 b AS (SELECT *, unnest(range(tile_y(ST_YMax(geometry), {z}), tile_y(ST_YMin(geometry), {z}) + 1))::INT AS y FROM a),
                 cut AS (SELECT x, y, id, ST_AsMVTGeom(geometry, ST_Extent(ST_TileEnvelope({z}, x, y)), 4096, 64, true) AS geometry FROM b)
            SELECT x, y, ST_AsMVT({{'geometry': cut.geometry, {fields}}}, '{layer}', 4096, 'geometry' ORDER BY id)
            FROM cut JOIN {table} t USING (id) WHERE cut.geometry IS NOT NULL AND NOT ST_IsEmpty(cut.geometry) GROUP BY x, y""").fetchall()
        tiles |= {(z, x, y): bytes(data) for x, y, data in rows}
    return tiles


def villages(con, out, cover, cover_place):
    con.sql(f"""
        CREATE TABLE shapes AS
        SELECT row_number() OVER (ORDER BY KDEPUM)::INT AS id, KDEPUM AS code, WADMKD AS village, WADMKC AS district, WADMKK AS regency,
               STATUS AS status, ST_SetCRS(ST_Force2D(geom), 'EPSG:4326') AS geometry
        FROM ST_Read('{next((ROOT / "sample-data" / "villages-diy").glob("*.shp")).as_posix()}')""")
    shapes = con.sql("SELECT id, ST_AsGeoJSON(geometry)::VARCHAR, ST_Area_Spheroid(geometry) / 1e6 FROM shapes ORDER BY id").fetchall()
    outlines = [(json.loads(g), i) for i, g, _ in shapes]
    size = 1 / 3600
    grid = from_origin(BOX[0], BOX[3], size, size)
    wide, high = round((BOX[2] - BOX[0]) / size), round((BOX[3] - BOX[1]) / size)
    with rasterio.Env(**GDAL):
        height = heights("EPSG:4326", grid, wide, high)
    def mean(values, place):
        zone = rasterize(outlines, out_shape=values.shape, transform=place, fill=0, dtype="int32").ravel()
        n = np.bincount(zone, minlength=len(shapes) + 1)
        return (np.bincount(zone, weights=values.ravel(), minlength=len(shapes) + 1) / np.maximum(n, 1))[1:]
    tall, built = mean(height.astype("float64"), grid), 100 * mean((cover == 50).astype("float64"), cover_place)
    con.execute("CREATE TABLE numbers (id INT, km2 DOUBLE, height INT, built INT)")
    con.executemany("INSERT INTO numbers VALUES (?, ?, ?, ?)", [(i, round(a, 2), round(h), round(b)) for (i, _, a), h, b in zip(shapes, tall, built)])
    con.sql("""CREATE TABLE villages AS SELECT s.* REPLACE (ST_Transform(geometry, 'EPSG:4326', 'EPSG:3857') AS geometry), km2, height, built
               FROM shapes s JOIN numbers USING (id)""")
    columns = {"id": "Number", "code": "String", "village": "String", "district": "String", "regency": "String", "km2": "Number", "height": "Number", "built": "Number"}
    tiles = vector_tiles(con, "villages", "villages", columns, range(8, 13), 2)
    points = con.sql("SELECT village, ST_X(p), ST_Y(p), km2 FROM (SELECT village, km2, ST_PointOnSurface(geometry) AS p FROM shapes JOIN numbers USING (id))").fetchall()
    labels = {"type": "FeatureCollection", "features": [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(x, 5), round(y, 5)]},
                                                         "properties": {"village": n, "km2": a}} for n, x, y, a in points]}
    (out / "labels.geojson").write_text(json.dumps(labels, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    pmtiles.write(out / "villages.pmtiles", tiles, "mvt", BOX,
                  {"name": "villages", "attribution": "Badan Informasi Geospasial (BIG)", "vector_layers": [{"id": "villages", "fields": columns}]})


def buildings(con, out):
    con.sql(f"""
        CREATE TABLE buildings AS
        SELECT row_number() OVER ()::INT AS id, coalesce(class, 'unknown') AS class, coalesce(height, 0)::DOUBLE AS height,
               ST_Transform(geometry, 'EPSG:4326', 'EPSG:3857') AS geometry FROM '{(ROOT / "sample-data" / "buildings-jogja.parquet").as_posix()}'""")
    release = con.sql(f"SELECT any_value(release) FROM '{(ROOT / 'sample-data' / 'buildings-jogja.parquet').as_posix()}'").fetchall()[0][0]
    box = con.sql("""SELECT min(ST_XMin(g)), min(ST_YMin(g)), max(ST_XMax(g)), max(ST_YMax(g))
                     FROM (SELECT ST_Transform(geometry, 'EPSG:3857', 'EPSG:4326') AS g FROM buildings)""").fetchall()[0]
    fields = {"class": "String", "height": "Number"}
    pmtiles.write(out / "buildings.pmtiles", vector_tiles(con, "buildings", "buildings", fields, [14], None), "mvt", box,
                  {"name": "buildings", "attribution": "OpenStreetMap contributors, Microsoft, Google, Overture Maps Foundation",
                   "vector_layers": [{"id": "buildings", "fields": fields}]})
    return release, box


# --- catalogue ---------------------------------------------------------------------------------------------------

def stac(out, release, city):
    one = lambda name, file, title, box, when, **more: catalogue.item(
        name, box, when, {"data": catalogue.asset(out / file, f"../../{file}", title)}, title=title, **more)
    items = [
        one("villages", "villages.pmtiles", "Villages of DI Yogyakarta", BOX, "2026-06-01T00:00:00Z", license="other"),
        one("buildings", "buildings.pmtiles", "Buildings of Yogyakarta and its surroundings", tuple(round(v, 6) for v in city),
            f"{release[:10]}T00:00:00Z", license="ODbL-1.0"),
        one("terrain", "terrain.pmtiles", "Heights as terrain tiles", WIDE, ("2011-01-01T00:00:00Z", "2015-12-31T23:59:59Z"), license="other"),
        one("landcover", "landcover.tif", "Land cover 2021, 10 m", BOX, ("2021-01-01T00:00:00Z", "2021-12-31T23:59:59Z"), license="CC-BY-4.0"),
    ]
    catalogue.save(out / "stac", "yogyakarta-demo", "Files behind the Yogyakarta map",
                   "The files that the live map of the tutorial reads. Each item names its own licence; see the map for the credits.", "other", items)


def main(folder):
    out = Path(folder).resolve()
    out.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.sql("SET enable_progress_bar = false; INSTALL spatial; LOAD spatial; SET geometry_always_xy = true")
    start = time.perf_counter()

    def step(label, work):
        begin = time.perf_counter()
        result = work()
        print(f"{label:12} {time.perf_counter() - begin:5.1f} s", flush=True)
        return result

    with ThreadPoolExecutor(3) as pool:                          # these wait for the network, and need no database
        later = [pool.submit(step, "libraries", lambda: libraries(out)), pool.submit(step, "terrain", lambda: terrain(out))]
        cover, place = pool.submit(step, "land cover", lambda: landcover(out)).result()
        step("villages", lambda: villages(con, out, cover, place))
        release, city = step("buildings", lambda: buildings(con, out))
        for job in later:
            job.result()
    step("catalogue", lambda: stac(out, release, city))
    shutil.copy(HERE / "index.html", out / "index.html")
    (out / "built.txt").write_text(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC, Overture release {release}\n", encoding="utf-8")
    files = sorted(f for f in out.rglob("*") if f.is_file())
    for f in files:
        if f.parent == out:
            print(f"  {f.relative_to(out).as_posix():20} {f.stat().st_size / 1e3:9,.0f} kB")
    total = sum(f.stat().st_size for f in files) / 1e6
    print(f"{len(files)} files, {total:.1f} MB, {time.perf_counter() - start:.0f} s")
    assert total < 60, "the demo is much larger than expected"


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "_site" / "demo")
