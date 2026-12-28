# Sample data

`villages-diy/` holds the boundaries of the 438 villages (desa and kelurahan) of DI Yogyakarta, as a Shapefile in
longitude and latitude (EPSG:4326). It was cut by `make_villages.py` from the national village layer of
**Badan Informasi Geospasial (BIG)**, release of 1 June 2026.

| Column | Meaning |
|---|---|
| `KDEPUM` | Village code of the Ministry of Home Affairs |
| `WADMKD`, `WADMKC`, `WADMKK`, `WADMPR` | Names of the village, district, regency or city, and province |
| `LUASWH` | Area (km2) |
| `STATUS` | How far the boundary has been settled: `Batas Definitif` (definitive), `Hasil Kesepakatan` (agreed) or `Batas Indikatif` (indicative) |

**Terms.** Source: Badan Informasi Geospasial (BIG). This data is included for non-commercial use only. It is **not**
covered by the tutorial's own licences (CC BY 4.0 and MPL 2.0). For any other use, ask BIG.

`rain-java.zarr/` holds daily rainfall for Java (105 to 114.6 E, 9 to 5.8 S), 2017 to 2020, on a grid of 0.05 degrees, as
Zarr version 3 with shards. It was cut by `make_rainfall.py` from the daily `sat` files of **CHIRPS version 3**, and
rounded to 1/64 mm.

**Terms.** Source: Climate Hazards Center, University of California, Santa Barbara, CHIRPS version 3,
<https://doi.org/10.15780/G2JQ0P>, under CC BY 4.0. Changes: cut to Java and rounded.

`buildings-jogja.parquet` holds the outlines, class and height of 141,303 buildings in and around the city of Yogyakarta, as
GeoParquet. It was written by `make_buildings.py` from the extract of Chapter 5, of the **Overture Maps** release 2026-12-16.0, and
its coordinates are rounded to six decimals. The live map needs it, because Overture deletes its releases after 60 days.

**Terms.** Source: © OpenStreetMap contributors, Microsoft, Google, by Overture Maps Foundation, under the
[Open Database License](https://opendatacommons.org/licenses/odbl/) (ODbL). It is **not** covered by the tutorial's own licences: a
database that you derive from it must stay under the ODbL.
