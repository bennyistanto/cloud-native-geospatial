"""Cut daily rainfall for Java, 2017 to 2020, out of CHIRPS version 3 and store it as Zarr.

    python sample-data/make_rainfall.py

It reads about 150 MB of the 13 GB on the server of the Climate Hazards Center, by range requests, and writes
sample-data/rain-java.zarr. Chapter 11 explains how: the script finds the chunks inside each netCDF file and fetches
only those that hold Java. Values are rounded to 1/64 mm, which makes the copy less than half as large. Readers do not
need to run it.
"""
import shutil
import tempfile
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import fsspec
import h5py
import numpy as np
import pandas as pd
import xarray as xr
from zarr.codecs import BloscCodec

SOURCE = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/sat/netcdf/byYear/chirps-v3.0.sat.{}.days_p05.nc"
YEARS = range(2017, 2021)
WEST, SOUTH, COLUMNS, ROWS = 105.0, -9.0, 192, 64                     # degrees, and pixels of 0.05 degrees


def read_year(year):
    url = SOURCE.format(year)
    with fsspec.filesystem("http").open(url, block_size=16_384, cache_type="blockcache") as file, h5py.File(file) as source:
        rain, chunks = source["precip"], []
        rain.id.chunk_iter(chunks.append)
        shape, size = rain.shape, rain.chunks
        latitude, longitude = source["latitude"][:], source["longitude"][:]
    row, column = int(np.argmin(abs(latitude - SOUTH - 0.025))), int(np.argmin(abs(longitude - WEST - 0.025)))
    corner = (row // size[1] * size[1], column // size[2] * size[2])   # one chunk holds all of Java
    y, x = row - corner[0], column - corner[1]
    assert y + ROWS <= size[1] and x + COLUMNS <= size[2]

    def read(chunk):
        last = chunk.byte_offset + chunk.size - 1
        request = urllib.request.Request(url, headers={"Range": f"bytes={chunk.byte_offset}-{last}"})
        with urllib.request.urlopen(request, timeout=120) as response:
            data = np.frombuffer(zlib.decompress(response.read()), "<f4").reshape(size)
        return data[:shape[0] - chunk.chunk_offset[0], y:y + ROWS, x:x + COLUMNS]

    wanted = sorted((c for c in chunks if c.chunk_offset[1:] == corner), key=lambda c: c.chunk_offset[0])
    with ThreadPoolExecutor(4) as pool:
        values = np.concatenate(list(pool.map(read, wanted)))
    return values, latitude[row:row + ROWS], longitude[column:column + COLUMNS]


if __name__ == "__main__":
    parts = [read_year(year) for year in YEARS]
    values = np.concatenate([part[0] for part in parts])[:, ::-1]      # north first, as on a map
    values = np.where(values < 0, np.nan, np.round(values * 64) / 64).astype("float32")
    rain = xr.DataArray(values, dims=("time", "latitude", "longitude"), name="rain", coords={
        "time": pd.date_range(f"{YEARS[0]}-01-01", periods=len(values)),
        "latitude": np.round(parts[0][1][::-1].astype("float64"), 3), "longitude": np.round(parts[0][2].astype("float64"), 3)},
        attrs={"units": "mm/day", "long_name": "Daily rainfall", "source": "CHIRPS version 3.0, daily, sat, rounded to 1/64 mm"})
    target = Path(__file__).with_name("rain-java.zarr")
    built = Path(tempfile.mkdtemp()) / target.name                     # a synchronised folder may lock files while we write
    rain.to_dataset().to_zarr(built, mode="w", zarr_format=3, encoding={
        "rain": {"chunks": (64, 16, 32), "shards": (512, 64, 192),
                 "compressors": BloscCodec(cname="zstd", clevel=9, shuffle="shuffle"), "fill_value": np.float32("nan")}})
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(built, target)
    shutil.rmtree(built.parent)
    size = sum(f.stat().st_size for f in target.rglob("*") if f.is_file())
    print(f"{target.name}: {rain.shape}, {size / 1e6:.1f} MB")
