"""Draw the illustrations of the chapters: how a format is laid out, what a reader fetches, what goes wrong.

  python figures/illustrations.py            all of them
  python figures/illustrations.py 04 09-shard   those whose name starts with one of the words

Each drawing is a function in figures/drawings/, one file per part of the tutorial. It is drawn twice, with English and
with Indonesian labels, into assets/illustrations/<name>.en.svg and <name>.id.svg. The chapters show them with an
ordinary image link; the Indonesian ones link to the .id.svg.

One set of colours for all: orange is what a reader fetches, grey is what it leaves alone, dark blue is an index or
other metadata, light blue is data. The drawings explain ideas. Where they hold numbers, these come from the outputs of
the same chapter or are computed here from the tutorial's files.
"""
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from drawings.kit import FIGURES, render  # noqa: E402

for part in ("tables", "images", "time", "queries", "publish"):
    import_module(f"drawings.{part}")

if __name__ == "__main__":
    wanted = tuple(sys.argv[1:]) or ("",)
    names = [n for n in FIGURES if n.startswith(wanted)]
    total = sum(render(n) for n in names)
    print(f"{len(names)} illustrations in two languages, {total / 1000:,.0f} kB")
