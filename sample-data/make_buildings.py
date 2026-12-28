"""Write sample-data/buildings-jogja.parquet from data/buildings_city.parquet, which Chapter 5 fetches from Overture Maps.

Overture deletes its releases after 60 days, so the demo needs a copy of its own. Shapes keep six decimals (about 10 cm).
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SOURCE, OUT = ROOT / "data" / "buildings_city.parquet", ROOT / "sample-data" / "buildings-jogja.parquet"
assert SOURCE.exists(), "run Chapter 5 first: it writes data/buildings_city.parquet"
con = duckdb.connect()
con.sql("INSTALL spatial; LOAD spatial; SET geometry_always_xy = true")
con.sql(f"""
    COPY (SELECT class, height, release, ST_ReducePrecision(ST_SetCRS(geometry, 'EPSG:4326'), 0.000001) AS geometry
          FROM '{SOURCE.as_posix()}' ORDER BY ST_Hilbert(ST_SetCRS(geometry, 'EPSG:4326'), ST_Extent(ST_MakeEnvelope(110, -8, 111, -7))))
    TO '{OUT.as_posix()}' (FORMAT parquet, COMPRESSION zstd, COMPRESSION_LEVEL 19)""")
print(f"{OUT.name}: {con.sql(f"SELECT count(*), any_value(release) FROM '{OUT.as_posix()}'").fetchall()[0]}, {OUT.stat().st_size / 1e6:.1f} MB")
