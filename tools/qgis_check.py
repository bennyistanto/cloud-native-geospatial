"""Check what the "In QGIS" boxes of the chapters say, with QGIS itself and without a window.

Run it with the Python of QGIS, from the folder of the tutorial, after Chapters 3, 5 and 19:

    <OSGeo4W folder>\\bin\\python-qgis.bat tools\\qgis_check.py

It opens the same files as the boxes, draws them, and stops at the first difference from the text. The dialogs
themselves are not clicked. It writes nothing into the tutorial's folder. Needs an internet connection.
"""

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
WORK = Path(tempfile.mkdtemp())
os.environ["QGIS_CUSTOM_CONFIG_PATH"] = str(WORK / "profile")          # leave the user's own settings alone

from osgeo import gdal
from qgis.core import (Qgis, QgsApplication, QgsMapRendererParallelJob, QgsMapSettings, QgsPointXY, QgsRasterLayer,
                       QgsRectangle, QgsVectorLayer)
from qgis.PyQt.QtCore import QSize

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from range_server import serve

WORLDCOVER = ("https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
              "ESA_WorldCover_10m_2021_v200_S09E108_Map.tif")
gdal.UseExceptions()
gdal.SetConfigOption("GDAL_PAM_ENABLED", "NO")                         # no .aux.xml files beside the data
gdal.SetConfigOption("CPL_VSIL_NETWORK_STATS_ENABLED", "YES")
app = QgsApplication([], True)
app.initQgis()
print("QGIS", Qgis.version(), "- GDAL", gdal.__version__)


def draw(layer, extent=None):
    settings = QgsMapSettings()
    settings.setLayers([layer])
    settings.setDestinationCrs(layer.crs())
    settings.setExtent(extent or layer.extent())
    settings.setOutputSize(QSize(1000, 700))
    job = QgsMapRendererParallelJob(settings)
    job.start()
    job.waitForFinished()
    assert not job.errors(), [e.message for e in job.errors()]


def fetched(action):
    """kB that GDAL downloads while action runs."""
    gdal.NetworkStatsReset()
    result = action()
    methods = json.loads(gdal.NetworkStatsGetAsSerializedJSON()).get("methods", {})
    return result, methods.get("GET", {}).get("downloaded_bytes", 0) / 1e3


# Chapter 3
villages = QgsVectorLayer(str(ROOT / "data" / "villages.parquet"), "villages", "ogr")
assert villages.isValid() and villages.featureCount() == 438
print("3: villages.parquet,", villages.featureCount(), "features")

# Chapter 5: a small window of the city, through a server that counts bytes
store = serve(ROOT / "data", delay=0)
buildings = QgsVectorLayer(f"/vsicurl/{store.url}/buildings_city.parquet", "buildings", "ogr")
assert buildings.isValid()
draw(buildings, QgsRectangle(110.360, -7.800, 110.370, -7.793))
size = (ROOT / "data" / "buildings_city.parquet").stat().st_size
assert sum(store.sent) < size / 2
print(f"5: {sum(store.sent) / 1e6:.1f} MB of {size / 1e6:.1f} MB for 1.1 by 0.8 km")
store.stop()

# Chapter 6: the remote COG
cover, opened = fetched(lambda: QgsRasterLayer(f"/vsicurl/{WORLDCOVER}", "cover", "gdal"))
assert cover.isValid() and cover.renderer().type() == "paletted"
_, whole = fetched(lambda: draw(cover))
_, city = fetched(lambda: draw(cover, QgsRectangle(110.34, -7.82, 110.40, -7.77)))
print(f"6: {opened:.0f} kB to open, {whole:.0f} kB for the whole image, {city:.0f} kB for the city, paletted")

# Chapter 9: a copy of the store, because here we let QGIS write its .aux.xml file
gdal.SetConfigOption("GDAL_PAM_ENABLED", None)
copy = shutil.copytree(ROOT / "sample-data" / "rain-java.zarr", WORK / "rain-java.zarr").as_posix()
assert QgsRasterLayer(copy, "rain", "gdal").bandCount() == 1461
day = QgsRasterLayer(f'ZARR:"{copy}":/rain:331', "day", "gdal")
assert day.isValid() and day.bandCount() == 1 and not day.crs().isValid()
assert not QgsRasterLayer(f"ZARR:{copy}:/rain:331", "day", "gdal").isValid(), "works without quotes now"
value, found = day.dataProvider().sample(QgsPointXY(110.37, -7.79), 1)
left = [p.name for p in Path(copy).rglob("*.aux.xml")]
print(f"9: 1,461 bands; day 331 at Yogyakarta {value:.1f} mm; no coordinate system; left behind: {left}")
assert found and round(value) == 83 and left

# Chapter 19: pieces, not villages
tiles = QgsVectorLayer(str(ROOT / "data" / "map" / "villages.pmtiles"), "tiles", "ogr")
codes = {feature["code"] for feature in tiles.getFeatures()}
assert tiles.isValid() and tiles.featureCount() > len(codes) == 438
print(f"19: {tiles.featureCount()} features for {len(codes)} villages")
shutil.rmtree(WORK, ignore_errors=True)
print("qgis_check: ok")
sys.stdout.flush()
os._exit(0)                                                            # QGIS may crash while it closes without a window
