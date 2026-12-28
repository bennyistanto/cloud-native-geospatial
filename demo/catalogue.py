"""A static STAC catalogue from plain dictionaries. Chapter 18 explains every field."""
import hashlib
import json
from pathlib import Path

VERSION = "1.1.0"
FILE_EXTENSION = "https://stac-extensions.github.io/file/v2.1.0/schema.json"
TYPES = {".tif": "image/tiff; application=geotiff; profile=cloud-optimized", ".parquet": "application/vnd.apache.parquet",
         ".pmtiles": "application/vnd.pmtiles", ".zarr": "application/vnd+zarr"}


def box(west, south, east, north):
    return {"type": "Polygon", "coordinates": [[[west, south], [east, south], [east, north], [west, north], [west, south]]]}


def asset(path, href, title):
    """An asset with its size and checksum, so that a reader can tell whether the file is still the same."""
    data = Path(path).read_bytes()
    return {"href": href, "type": TYPES[Path(path).suffix], "title": title, "roles": ["data"],
            "file:size": len(data), "file:checksum": "1220" + hashlib.sha256(data).hexdigest()}


def item(name, bbox, when, assets, **properties):
    """`when` is one time, or a pair (start, end). Times are UTC, like 2021-01-01T00:00:00Z."""
    start, end = (when, None) if isinstance(when, str) else when
    times = {"datetime": start} if end is None else {"datetime": None, "start_datetime": start, "end_datetime": end}
    return {"type": "Feature", "stac_version": VERSION, "stac_extensions": [FILE_EXTENSION], "id": name,
            "geometry": box(*bbox), "bbox": list(bbox), "properties": {**times, **properties},
            "links": [], "assets": assets}


def save(folder, name, title, description, licence, items, extra_links=()):
    """Write catalog.json, one collection and its items, with relative links only."""
    folder = Path(folder)
    root = {"rel": "root", "href": "../catalog.json", "type": "application/json"}
    boxes = [i["bbox"] for i in items]
    spans = [(p["datetime"] or p["start_datetime"], p["datetime"] or p["end_datetime"]) for p in (i["properties"] for i in items)]
    whole = [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]
    collection = {"type": "Collection", "stac_version": VERSION, "stac_extensions": [], "id": name, "title": title, "description": description,
                  "license": licence, "extent": {"spatial": {"bbox": [whole]},
                                                 "temporal": {"interval": [[min(s for s, _ in spans), max(e for _, e in spans)]]}},
                  "links": [root, {**root, "rel": "parent"}, *extra_links,
                            *({"rel": "item", "href": f"./{i['id']}.json", "type": "application/geo+json"} for i in items)]}
    catalog = {"type": "Catalog", "stac_version": VERSION, "id": f"{name}-catalogue", "description": description,
               "links": [{**root, "href": "./catalog.json"}, {"rel": "child", "href": f"./{name}/collection.json", "type": "application/json", "title": title}]}
    (folder / name).mkdir(parents=True, exist_ok=True)
    (folder / "catalog.json").write_text(json.dumps(catalog, indent=1), encoding="utf-8")
    (folder / name / "collection.json").write_text(json.dumps(collection, indent=1), encoding="utf-8")
    for one in items:
        up = {"href": "./collection.json", "type": "application/json"}
        full = {**one, "collection": name, "links": [root, {"rel": "parent", **up}, {"rel": "collection", **up}]}
        (folder / name / f"{one['id']}.json").write_text(json.dumps(full, indent=1), encoding="utf-8")
