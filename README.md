# Cloud-Native Geospatial: GeoParquet, COG, Zarr and STAC with DuckDB

<!-- working-repo -->
> This is the working repository. The published version is rendered at <https://osgeo.id/cloud-native-geospatial/en/>
> from the source at <https://github.com/osgeoid/cloud-native-geospatial>, where issues and pull requests go.
<!-- /working-repo -->

A tutorial by [OSGeo Indonesia](https://osgeo.id/) about reading maps and satellite images where they are stored, without
downloading whole files. It takes data about Yogyakarta to GeoParquet, Cloud Optimized GeoTIFF, Zarr and STAC, opens each
format by hand, measures what every choice costs a reader, queries the tables with DuckDB, and ends in a live map with no
server. Bahasa Indonesia: [README.id.md](README.id.md).

**Read it at [osgeo.id/cloud-native-geospatial](https://osgeo.id/cloud-native-geospatial/)**, in English and Bahasa
Indonesia, with the [live map](https://osgeo.id/cloud-native-geospatial/demo/).

![The middle of DI Yogyakarta, 92 by 27 km, cut into the blocks in which the elevation file of Chapter 7 is stored. To draw the city of Yogyakarta, a reader fetches the four blocks in colour and leaves the rest. The dots are 1,974,648 buildings, 568,398 of them in the four blocks.](assets/hero/hero.webp)

**Both editions are complete**: 20 chapters in six parts, in English and Bahasa Indonesia. Each is an executed
notebook that ran in about three minutes or less when tested:

| Part | | Chapter | Bahasa Indonesia |
|---|---|---|---|
| I. Start | 1 | [What cloud-native means](en/01-what-cloud-native-means.ipynb) | [Apa arti cloud-native](id/01-what-cloud-native-means.ipynb) |
|  | 2 | [Setting up](en/02-setting-up.ipynb) | [Persiapan](id/02-setting-up.ipynb) |
| II. Tables | 3 | [Inside a GeoParquet file](en/03-inside-geoparquet.ipynb) | [Isi sebuah file GeoParquet](id/03-inside-geoparquet.ipynb) |
|  | 4 | [Tuning GeoParquet](en/04-tuning-geoparquet.ipynb) | [Menyetel GeoParquet](id/04-tuning-geoparquet.ipynb) |
|  | 5 | [Datasets of many files](en/05-datasets-of-many-files.ipynb) | [Dataset dengan banyak file](id/05-datasets-of-many-files.ipynb) |
| III. Images | 6 | [Inside a COG](en/06-inside-a-cog.ipynb) | [Isi sebuah COG](id/06-inside-a-cog.ipynb) |
|  | 7 | [Tuning a COG](en/07-tuning-cogs.ipynb) | [Menyetel COG](id/07-tuning-cogs.ipynb) |
|  | 8 | [Reading many COGs](en/08-reading-many-cogs.ipynb) | [Membaca banyak COG](id/08-reading-many-cogs.ipynb) |
| IV. Time series | 9 | [Inside a Zarr store](en/09-inside-a-zarr-store.ipynb) | [Isi sebuah Zarr store](id/09-inside-a-zarr-store.ipynb) |
|  | 10 | [Chunks and shards](en/10-chunks-and-shards.ipynb) | [Chunk dan shard](id/10-chunks-and-shards.ipynb) |
|  | 11 | [Appending to Zarr, and virtual Zarr](en/11-appending-and-virtual-zarr.ipynb) | [Menambah data Zarr, dan Zarr virtual](id/11-appending-and-virtual-zarr.ipynb) |
| V. DuckDB | 12 | [Spatial SQL with DuckDB](en/12-duckdb-spatial.ipynb) | [SQL spasial dengan DuckDB](id/12-duckdb-spatial.ipynb) |
|  | 13 | [Rasters as tables](en/13-rasters-as-tables.ipynb) | [Raster sebagai tabel](id/13-rasters-as-tables.ipynb) |
|  | 14 | [Comparing two data releases](en/14-comparing-two-releases.ipynb) | [Membandingkan dua rilis data](id/14-comparing-two-releases.ipynb) |
|  | 15 | [Web services as tables](en/15-web-services-as-tables.ipynb) | [Layanan web sebagai tabel](id/15-web-services-as-tables.ipynb) |
|  | 16 | [Tiles and topology](en/16-tiles-and-topology.ipynb) | [Tile dan topologi](id/16-tiles-and-topology.ipynb) |
| VI. Publish | 17 | [Choosing a format](en/17-choosing-a-format.ipynb) | [Memilih format](id/17-choosing-a-format.ipynb) |
|  | 18 | [Building a STAC catalogue](en/18-building-a-stac-catalogue.ipynb) | [Membuat katalog STAC](id/18-building-a-stac-catalogue.ipynb) |
|  | 19 | [A MapLibre map from PMTiles](en/19-a-maplibre-map-from-pmtiles.ipynb) | [Peta MapLibre dari PMTiles](id/19-a-maplibre-map-from-pmtiles.ipynb) |
|  | 20 | [Rasters, terrain and publishing](en/20-rasters-terrain-and-publishing.ipynb) | [Raster, relief, dan penerbitan](id/20-rasters-terrain-and-publishing.ipynb) |

The tutorial is written in English first, and the Indonesian edition is translated from it.

## Who it is for

People who know basic Python and GIS (geopandas, rasterio or QGIS) and want to stop downloading whole files, and people who
publish data and want others to be able to read it in parts. You should be able to read and run a Jupyter notebook.

## What it is, and is not

- **A course in formats, not an atlas.** The maps and counts are there to test the formats, and are not an official source.
- **Python and DuckDB first.** Short boxes show how to open the same files in QGIS.
- **No server.** Everything published is static files. Map servers such as GeoServer are not covered.
- **Every chapter ends with a checkpoint** that stops with an error if its results are not what the text states.
- **Every number has a source**: a cell output of the same chapter, or a row of the ledger.

## Running the chapters

1. **Create the environment**: `conda env create -f environment.yml`, then `conda activate cloud-native-geospatial`. The chapters were
   run on Windows 11, and not yet on macOS or Linux.
2. **Download this repository** (on GitHub: **Code > Download ZIP**). Most chapters also read remote files, so they need an
   internet connection.
3. **Open the notebooks** in `en/` or `id/` with that environment's kernel and run them in order. Many chapters use files that
   earlier ones wrote to `data/`; "At a glance" at the top of each says which.

The notebooks are stored with the outputs of the author's run; running them replaces those outputs with yours.

## The live map

`demo/build.py` builds the map of the last part, and `demo/check.py` checks it. To see it on your computer:

```
python demo/build.py data/demo
python demo/check.py data/demo
python tools/range_server.py data/demo 8000
```

Then open <http://127.0.0.1:8000/>. The publishing workflow does the same after each change.

## Data

| Data | Where it comes from | Terms | Chapters |
|---|---|---|---|
| Village boundaries | Badan Informasi Geospasial (BIG), 1 June 2026 | non-commercial use only | from 3 on |
| Buildings, divisions | Overture Maps Foundation; © OpenStreetMap contributors, Microsoft, Google | ODbL | 1 to 5, 12, 14, 16, 17, 19 |
| Copernicus DEM GLO-30 | European Union and ESA, on Amazon S3 | free licence with a notice, see the home page | 1, 2, 6 to 8, 13, 17 to 20 |
| WorldCover 2021 | ESA WorldCover consortium | CC BY 4.0 | 6 to 8, 13, 18, 20 |
| ERA5 | Copernicus Climate Change Service, Zarr copy by Google | notice, see the home page | 9 |
| CHIRPS v3 rainfall | Climate Hazards Center, UC Santa Barbara | CC BY 4.0 | 9 to 11, 17 |
| Sentinel-2 scene lists | Copernicus Sentinel data, Earth Search by Element 84 | name the source | 15, 18 |
| Earthquakes | U.S. Geological Survey | public domain | 15 |

Three small sets are in `sample-data/`, with the scripts that made them and their terms
([`sample-data/README.md`](sample-data/README.md)). The rest is read from where it is stored.

## Where the numbers come from

Every number in the chapters comes from a cell output in the same chapter or from a row of [`ledger.md`](ledger.md),
published as the sources page of the website. Each row says how a fact was measured, with which script and when, or where
and when it was read.

## Repository layout

| Path | What it holds |
|---|---|
| `en/`, `id/` | the chapters as executed notebooks, and the home pages, in English and Bahasa Indonesia |
| `tutorial.yml` | chapter titles, summaries, parts and order in both languages; menus and chapter tables are built from it |
| `ledger.md` | the source ledger |
| `i18n/` | the Bahasa Indonesia text of every chapter as YAML, next to its English, for review; the `id/` notebooks are built from it ([`i18n/README.md`](i18n/README.md)) |
| `sample-data/` | the data in the repository and the scripts that made it (`make_*.py`) |
| `figures/` | `hero.py`, which draws the image above, and `illustrations.py` with `drawings/`, which draw the illustrations of the chapters in both languages |
| `demo/` | the live map: the build, its check, and the page |
| `tools/` | the site tools (`site.py`, `prepare.py`, `check_site.py`, `check_size.py`), `translations.py`, which says whether each translation is up to date, `i18n.py`, which builds the `id/` chapters from `i18n/`, and `range_server.py`, a small web server for tests |
| `environment.yml` | the conda environment of the chapters |
| `.github/workflows/` | `publish.yml`, which builds the map and publishes the site, and `check-sources.yml`, a weekly test of the map's sources |
| `_quarto.yml`, `index.qmd`, `assets/` | the website, in the structure and style of [osgeo.id](https://osgeo.id/) |

The website is built by GitHub Actions with [Quarto](https://quarto.org/): the notebooks already hold their outputs, so
publishing runs no chapter. To build it yourself: `python tools/site.py render` (add `--outside <folder>` when the
repository sits in a cloud-synced folder), or `python tools/site.py preview` while writing.

## Contributing

Corrections, new chapters and translations are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Questions and
corrections: [issues](https://github.com/osgeoid/cloud-native-geospatial/issues).

## Licence and citation

Code under the [Mozilla Public License 2.0](LICENSE); text and figures under [CC BY 4.0](LICENSE-CONTENT.md). The data keep
their own terms, listed above and on the sources page. To cite the tutorial, use [CITATION.cff](CITATION.cff) ("Cite this
repository" on GitHub).

Maintained by Benny Istanto for OSGeo Indonesia.
