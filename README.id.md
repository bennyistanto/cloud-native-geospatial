# Geospasial Cloud-Native: GeoParquet, COG, Zarr, dan STAC dengan DuckDB

<!-- working-repo -->
> Ini adalah repositori kerja. Versi terbitnya dirender di <https://osgeo.id/cloud-native-geospatial/id/> dari sumber di
> <https://github.com/osgeoid/cloud-native-geospatial>, tempat issue dan pull request diajukan.
<!-- /working-repo -->

Tutorial dari [OSGeo Indonesia](https://osgeo.id/) tentang membaca peta dan citra satelit langsung di tempat penyimpanannya,
tanpa mengunduh seluruh file. Tutorial ini memindahkan data Yogyakarta ke GeoParquet, Cloud Optimized GeoTIFF, Zarr, dan STAC,
membuka setiap format langsung dari byte-nya, mengukur biaya setiap pilihan bagi pembaca, mengolah tabelnya dengan DuckDB,
dan berakhir pada peta daring tanpa server. English: [README.md](README.md).

**Baca di [osgeo.id/cloud-native-geospatial](https://osgeo.id/cloud-native-geospatial/id/)**, dalam bahasa
Indonesia dan bahasa Inggris, bersama [peta daringnya](https://osgeo.id/cloud-native-geospatial/demo/?lang=id).

![Bagian tengah DI Yogyakarta, 92 kali 27 km, dipotong menjadi blok-blok tempat file elevasi dari Bab 7 disimpan. Untuk menggambar Kota Yogyakarta, pembaca mengambil empat blok yang berwarna dan membiarkan sisanya. Titik-titiknya adalah 1.974.648 bangunan, 568.398 di antaranya di keempat blok itu.](assets/hero/hero.webp)

**Kedua edisi sudah lengkap**: 20 bab dalam enam bagian, dalam bahasa Indonesia dan bahasa Inggris. Masing-masing adalah
notebook yang sudah dijalankan, dalam sekitar tiga menit atau kurang saat diuji:

| Bagian | | Bab | English |
|---|---|---|---|
| I. Awal | 1 | [Apa arti cloud-native](id/01-what-cloud-native-means.ipynb) | [What cloud-native means](en/01-what-cloud-native-means.ipynb) |
|  | 2 | [Persiapan](id/02-setting-up.ipynb) | [Setting up](en/02-setting-up.ipynb) |
| II. Tabel | 3 | [Isi sebuah file GeoParquet](id/03-inside-geoparquet.ipynb) | [Inside a GeoParquet file](en/03-inside-geoparquet.ipynb) |
|  | 4 | [Menyetel GeoParquet](id/04-tuning-geoparquet.ipynb) | [Tuning GeoParquet](en/04-tuning-geoparquet.ipynb) |
|  | 5 | [Dataset dengan banyak file](id/05-datasets-of-many-files.ipynb) | [Datasets of many files](en/05-datasets-of-many-files.ipynb) |
| III. Citra | 6 | [Isi sebuah COG](id/06-inside-a-cog.ipynb) | [Inside a COG](en/06-inside-a-cog.ipynb) |
|  | 7 | [Menyetel COG](id/07-tuning-cogs.ipynb) | [Tuning a COG](en/07-tuning-cogs.ipynb) |
|  | 8 | [Membaca banyak COG](id/08-reading-many-cogs.ipynb) | [Reading many COGs](en/08-reading-many-cogs.ipynb) |
| IV. Deret waktu | 9 | [Isi sebuah Zarr store](id/09-inside-a-zarr-store.ipynb) | [Inside a Zarr store](en/09-inside-a-zarr-store.ipynb) |
|  | 10 | [Chunk dan shard](id/10-chunks-and-shards.ipynb) | [Chunks and shards](en/10-chunks-and-shards.ipynb) |
|  | 11 | [Menambah data Zarr, dan Zarr virtual](id/11-appending-and-virtual-zarr.ipynb) | [Appending to Zarr, and virtual Zarr](en/11-appending-and-virtual-zarr.ipynb) |
| V. DuckDB | 12 | [SQL spasial dengan DuckDB](id/12-duckdb-spatial.ipynb) | [Spatial SQL with DuckDB](en/12-duckdb-spatial.ipynb) |
|  | 13 | [Raster sebagai tabel](id/13-rasters-as-tables.ipynb) | [Rasters as tables](en/13-rasters-as-tables.ipynb) |
|  | 14 | [Membandingkan dua rilis data](id/14-comparing-two-releases.ipynb) | [Comparing two data releases](en/14-comparing-two-releases.ipynb) |
|  | 15 | [Layanan web sebagai tabel](id/15-web-services-as-tables.ipynb) | [Web services as tables](en/15-web-services-as-tables.ipynb) |
|  | 16 | [Tile dan topologi](id/16-tiles-and-topology.ipynb) | [Tiles and topology](en/16-tiles-and-topology.ipynb) |
| VI. Terbitkan | 17 | [Memilih format](id/17-choosing-a-format.ipynb) | [Choosing a format](en/17-choosing-a-format.ipynb) |
|  | 18 | [Membuat katalog STAC](id/18-building-a-stac-catalogue.ipynb) | [Building a STAC catalogue](en/18-building-a-stac-catalogue.ipynb) |
|  | 19 | [Peta MapLibre dari PMTiles](id/19-a-maplibre-map-from-pmtiles.ipynb) | [A MapLibre map from PMTiles](en/19-a-maplibre-map-from-pmtiles.ipynb) |
|  | 20 | [Raster, relief, dan penerbitan](id/20-rasters-terrain-and-publishing.ipynb) | [Rasters, terrain and publishing](en/20-rasters-terrain-and-publishing.ipynb) |

Tutorial ini ditulis dalam bahasa Inggris lebih dulu, dan edisi bahasa Indonesia diterjemahkan darinya.

## Untuk siapa

Anda yang sudah mengenal dasar Python dan SIG (geopandas, rasterio, atau QGIS) dan ingin berhenti mengunduh file utuh, juga
Anda yang menerbitkan data dan ingin orang lain dapat membacanya sebagian. Anda perlu bisa membaca dan menjalankan notebook
Jupyter.

## Cakupan dan batasan

- **Kursus tentang format, bukan atlas.** Peta dan jumlah di sini dipakai untuk menguji formatnya, dan bukan sumber resmi.
- **Python dan DuckDB lebih dulu.** Kotak-kotak singkat menunjukkan cara membuka file yang sama di QGIS.
- **Tanpa server.** Semua yang diterbitkan berupa file statis. Server peta seperti GeoServer tidak dibahas.
- **Setiap bab diakhiri titik periksa** yang berhenti dengan galat bila hasilnya tidak sesuai dengan teks.
- **Setiap angka punya sumber**: keluaran sel di bab yang sama, atau baris di ledger.

## Menjalankan bab-bab

1. **Buat lingkungan**: `conda env create -f environment.yml`, lalu `conda activate cloud-native-geospatial`. Bab-bab dijalankan di
   Windows 11, dan belum di macOS atau Linux.
2. **Unduh repositori ini** (di GitHub: **Code > Download ZIP**). Sebagian besar bab juga membaca file jarak jauh, jadi
   memerlukan koneksi internet.
3. **Buka notebook** di `id/` atau `en/` dengan kernel lingkungan tersebut, lalu jalankan secara berurutan. Banyak bab memakai
   file yang ditulis bab sebelumnya ke `data/`; "Sekilas" di awal setiap bab menyebutkan yang mana.

Notebook disimpan bersama keluaran dari eksekusi penulis; menjalankannya akan mengganti keluaran itu dengan keluaran Anda.

## Peta daring

`demo/build.py` membangun peta dari bagian terakhir, dan `demo/check.py` memeriksanya. Untuk melihatnya di komputer Anda:

```
python demo/build.py data/demo
python demo/check.py data/demo
python tools/range_server.py data/demo 8000
```

Lalu buka <http://127.0.0.1:8000/>. Alur kerja penerbitan melakukan hal yang sama setelah setiap perubahan.

## Data

| Data | Asalnya | Ketentuan | Bab |
|---|---|---|---|
| Batas desa | Badan Informasi Geospasial (BIG), 1 Juni 2026 | hanya untuk penggunaan nonkomersial | mulai 3 |
| Bangunan, wilayah | Overture Maps Foundation; © OpenStreetMap contributors, Microsoft, Google | ODbL | 1 sampai 5, 12, 14, 16, 17, 19 |
| Copernicus DEM GLO-30 | Uni Eropa dan ESA, di Amazon S3 | lisensi bebas dengan pemberitahuan, lihat halaman beranda | 1, 2, 6 sampai 8, 13, 17 sampai 20 |
| WorldCover 2021 | ESA WorldCover consortium | CC BY 4.0 | 6 sampai 8, 13, 18, 20 |
| ERA5 | Copernicus Climate Change Service, salinan Zarr oleh Google | pemberitahuan, lihat halaman beranda | 9 |
| Curah hujan CHIRPS v3 | Climate Hazards Center, UC Santa Barbara | CC BY 4.0 | 9 sampai 11, 17 |
| Daftar citra Sentinel-2 | Copernicus Sentinel data, Earth Search oleh Element 84 | sebutkan sumbernya | 15, 18 |
| Gempa | U.S. Geological Survey | domain publik | 15 |

Tiga kumpulan data kecil ada di `sample-data/`, bersama skrip yang membuatnya dan ketentuannya
([`sample-data/README.md`](sample-data/README.md)). Selebihnya dibaca dari tempat penyimpanannya.

## Asal angka

Setiap angka dalam bab-bab berasal dari keluaran sel di bab yang sama atau dari baris di [`ledger.md`](ledger.md), yang
diterbitkan sebagai halaman sumber di situs web. Setiap baris menyatakan bagaimana sebuah fakta diukur, dengan skrip apa dan
kapan, atau di mana dan kapan dibaca.

## Susunan repositori

| Lokasi | Isinya |
|---|---|
| `en/`, `id/` | bab-bab sebagai notebook yang sudah dijalankan, dan halaman beranda, dalam bahasa Inggris dan bahasa Indonesia |
| `tutorial.yml` | judul, ringkasan, bagian, dan urutan bab dalam kedua bahasa; menu dan tabel bab dibuat dari file ini |
| `ledger.md` | ledger sumber |
| `i18n/` | teks bahasa Indonesia setiap bab sebagai YAML, di samping teks Inggrisnya, untuk ditinjau; notebook di `id/` dibuat dari sini ([`i18n/README.md`](i18n/README.md)) |
| `sample-data/` | data di dalam repositori dan skrip yang membuatnya (`make_*.py`) |
| `figures/` | `hero.py`, yang menggambar gambar di atas, serta `illustrations.py` dengan `drawings/`, yang menggambar ilustrasi bab dalam kedua bahasa |
| `demo/` | peta daring: pembuatannya, pemeriksaannya, dan halamannya |
| `tools/` | alat situs (`site.py`, `prepare.py`, `check_site.py`, `check_size.py`), `translations.py`, yang menyatakan apakah setiap terjemahan masih mutakhir, `i18n.py`, yang membuat bab `id/` dari `i18n/`, dan `range_server.py`, server web kecil untuk pengujian |
| `environment.yml` | lingkungan conda untuk bab-bab |
| `.github/workflows/` | `publish.yml`, yang membangun peta dan menerbitkan situs, dan `check-sources.yml`, uji mingguan terhadap sumber peta |
| `_quarto.yml`, `index.qmd`, `assets/` | situs web, dengan struktur dan gaya [osgeo.id](https://osgeo.id/) |

Situs web dibangun oleh GitHub Actions dengan [Quarto](https://quarto.org/): notebook sudah memuat keluarannya, jadi
penerbitan tidak menjalankan bab apa pun. Untuk membangunnya sendiri: `python tools/site.py render` (tambahkan
`--outside <folder>` bila repositori berada di folder yang disinkronkan ke cloud), atau `python tools/site.py preview` saat
menulis.

## Berkontribusi

Koreksi, bab baru, dan terjemahan sangat diterima: lihat [CONTRIBUTING.id.md](CONTRIBUTING.id.md). Pertanyaan dan koreksi:
[issues](https://github.com/osgeoid/cloud-native-geospatial/issues).

## Lisensi dan sitasi

Kode berlisensi [Mozilla Public License 2.0](LICENSE); teks dan gambar berlisensi [CC BY 4.0](LICENSE-CONTENT.md). Data tetap
mengikuti ketentuannya sendiri, yang didaftar di atas dan di halaman sumber. Untuk menyitasi tutorial ini, gunakan
[CITATION.cff](CITATION.cff) ("Cite this repository" di GitHub).

Dikelola oleh Benny Istanto untuk OSGeo Indonesia.
