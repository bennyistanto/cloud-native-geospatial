"""The drawing kit of the illustrations: a sheet 100 units wide, a few shapes, one set of colours."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "illustrations"
READ, REST, INDEX, DATA, MID, BLUE = "#f47230", "#e6eaea", "#0e3d7e", "#cce3fd", "#6aabf1", "#257de0"
INK, QUIET, LINE, GOOD, BAD = "#1a1a1a", "#5b6669", "#8a9496", "#00856b", "#c0392b"
FIGURES = {}


def number(t, words):
    """A number with the decimal sign of the language."""
    return t(words, words.replace(".", ","))


class Sheet:
    """100 units wide and `height` units high; y grows upwards. One unit is 0.08 inch."""

    def __init__(self, height):
        self.fig = plt.figure(figsize=(8, 8 * height / 100))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set(xlim=(0, 100), ylim=(0, height), aspect="equal")
        self.ax.axis("off")

    def text(self, x, y, words, size=9, colour=INK, ha="center", va="center", bold=False, mono=False, **more):
        self.ax.text(x, y, words, fontsize=size, color=colour, ha=ha, va=va, fontweight="bold" if bold else "normal",
                     family="DejaVu Sans Mono" if mono else "DejaVu Sans", linespacing=1.35, **more)

    def rect(self, x, y, w, h, fill=DATA, edge="white", lw=1.0, words=None, colour=None, zorder=2, **more):
        self.ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge, linewidth=lw, zorder=zorder))
        if words:
            dark = fill in (INDEX, READ, BLUE, INK, GOOD, BAD, QUIET)
            self.text(x + w / 2, y + h / 2, words, colour=colour or ("white" if dark else INK), zorder=zorder + 1, **more)

    def card(self, x, y, w, h, words=None, fill="white", edge=LINE, lw=1.2, colour=INK, **more):
        self.ax.add_patch(FancyBboxPatch((x + 0.8, y + 0.8), w - 1.6, h - 1.6, boxstyle="round,pad=0.8", facecolor=fill,
                                         edgecolor=edge, linewidth=lw, zorder=2))
        if words:
            self.text(x + w / 2, y + h / 2, words, colour=colour, zorder=3, **more)

    def frame(self, x, y, w, h, edge=INK, lw=1.8, style="-", zorder=6):
        self.ax.add_patch(Rectangle((x, y), w, h, facecolor="none", edgecolor=edge, linewidth=lw, linestyle=style, zorder=zorder))

    def shape(self, points, fill=DATA, edge=INDEX, lw=1.2, zorder=2, alpha=1.0):
        self.ax.add_patch(Polygon(points, closed=True, facecolor=fill, edgecolor=edge, linewidth=lw, zorder=zorder, alpha=alpha))

    def line(self, xs, ys, colour=LINE, lw=1.2, style="-", zorder=3, **more):
        self.ax.plot(xs, ys, color=colour, linewidth=lw, linestyle=style, zorder=zorder, solid_capstyle="round", **more)

    def dots(self, xs, ys, colour=INK, size=16, zorder=5, **more):
        self.ax.scatter(xs, ys, c=colour, s=size, zorder=zorder, linewidths=more.pop("linewidths", 0), **more)

    def arrow(self, x1, y1, x2, y2, colour=QUIET, lw=1.4, bend=0.0, zorder=5, style="-|>", dash="-"):
        self.ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=11, color=colour, linewidth=lw,
                                          linestyle=dash, connectionstyle=f"arc3,rad={bend}", shrinkA=0, shrinkB=0, zorder=zorder))

    def key(self, x, y, items, gap=2.5, size=8.5):
        """A row of small squares with their meaning."""
        for fill, words in items:
            self.rect(x, y - 0.9, 1.8, 1.8, fill, edge=LINE, lw=0.6)
            self.text(x + 2.6, y, words, size=size, ha="left", colour=QUIET)
            x += 2.6 + len(words) * 0.93 + gap


def figure(name, height):
    def keep(function):
        assert name not in FIGURES, name
        FIGURES[name] = (function, height)
        return function
    return keep


def render(name):
    """Draw one illustration in both languages; returns the bytes written."""
    function, height = FIGURES[name]
    OUT.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"svg.fonttype": "path", "svg.hashsalt": name})        # the same file on every run
    size = 0
    for k, lang in enumerate(("en", "id")):
        sheet = Sheet(height)
        function(sheet, lambda *words: words[k])
        path = OUT / f"{name}.{lang}.svg"
        sheet.fig.savefig(path, facecolor="white", metadata={"Date": None, "Creator": None})
        plt.close(sheet.fig)
        size += path.stat().st_size
    return size
