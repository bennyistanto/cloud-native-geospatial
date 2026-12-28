"""Cut the village boundaries of DI Yogyakarta out of BIG's national layer (sample-data/villages-diy/).

  python sample-data/make_villages.py <the national village layer, a GeoParquet file>

Readers do not need to run this: the result is in the repository. The input is BIG's layer of village
(desa and kelurahan) boundaries, release 2026-06-01, with province codes in the column a1wapp. The script keeps
the rows of province 34 and seven columns, drops the height coordinate, and writes a Shapefile. No vertex moves.
"""
import sys
from pathlib import Path

import duckdb
import geopandas as gpd
import shapely

OUT = Path(__file__).resolve().parent / "villages-diy" / "villages_diy.shp"
con = duckdb.connect()
con.load_extension("spatial")
rows = con.execute("""
    SELECT KDEPUM, WADMKD, WADMKC, WADMKK, WADMPR, LUASWH, Status AS STATUS,
           ST_AsWKB(ST_Force2D(geometry)) AS wkb
    FROM read_parquet(?) WHERE a1wapp = '34' ORDER BY KDEPUM""", [sys.argv[1]]).df()
villages = gpd.GeoDataFrame(rows.drop(columns="wkb"), crs="EPSG:4326",
                            geometry=shapely.from_wkb([bytes(b) for b in rows["wkb"]]))
OUT.parent.mkdir(exist_ok=True)
villages.to_file(OUT, encoding="utf-8")
print(f"{len(villages)} villages, {shapely.get_num_coordinates(villages.geometry.values).sum():,} vertices")
