"""Static SVG charts (bar, pie, box plot, histogram, scatter) with matplotlib.

A chart is described by a plain dict (``Scene.chart``) so the lesson-mode
player and saved worksheets can keep it as JSON. Charts are drawn to their
exact values: the accuracy tests read the values back from the spec and the
generator's question data.
"""

from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from . import style as S  # noqa: E402
from .scene import Diagram, Scene  # noqa: E402

plt.rcParams.update(
    {
        "svg.hashsalt": "saphematics",
        "svg.fonttype": "none",
        "font.family": "sans-serif",
        "font.sans-serif": ["Atkinson Hyperlegible", "Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 11,
        "axes.edgecolor": S.INK,
        "axes.labelcolor": S.INK,
        "xtick.color": S.INK,
        "ytick.color": S.INK,
        "text.color": S.INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def _grid(ax, axis="y"):
    ax.grid(True, axis=axis, color=S.FAINT, linewidth=0.8)
    ax.set_axisbelow(True)


def _bar(ax, c):
    xs = range(len(c["categories"]))
    ax.bar(xs, c["values"], width=0.6, color=S.SHAPE_FILL, alpha=0.85, edgecolor=S.INK, linewidth=1)
    ax.set_xticks(list(xs), c["categories"])
    ax.set_ylim(0, c["ymax"])
    ax.set_yticks(range(0, c["ymax"] + 1, c["step"]))
    if c.get("minor"):
        ax.set_yticks(range(0, c["ymax"] + 1, c["minor"]), minor=True)
        ax.grid(True, axis="y", which="minor", color=S.FAINT, linewidth=0.4)
    ax.set_ylabel(c.get("ylabel", "Frequency"))
    ax.set_xlabel(c.get("xlabel", ""))
    _grid(ax)


def _pie(ax, c, diagram: Diagram, answers: bool):
    angles = c["angles"]
    colours = ["#1f6f8b", "#c2412d", "#d9a441", "#5b8c5a", "#7a5c99", "#8a8f99"]
    wedges, _ = ax.pie(
        angles,
        startangle=90,
        counterclock=False,
        colors=colours[: len(angles)],
        wedgeprops={"edgecolor": "white", "linewidth": 1.5, "alpha": 0.85},
    )
    import math

    start = 90.0
    for w, name, ang, shown in zip(wedges, c["labels"], angles, c.get("angle_labels", [None] * len(angles))):
        mid = math.radians(start - ang / 2)
        start -= ang
        ax.text(1.22 * math.cos(mid), 1.22 * math.sin(mid), name, ha="center", va="center")
        if shown:
            text = shown
            if shown.startswith("@"):
                part = diagram.part(shown[1:])
                text = part.answer if answers else part.label
            if text:
                ax.text(0.62 * math.cos(mid), 0.62 * math.sin(mid), text, ha="center", va="center", color="white", fontweight="bold")
    ax.set_aspect("equal")


def _box(ax, c):
    lo, q1, med, q3, hi = c["five"]
    y = 0.5
    ax.plot([lo, q1], [y, y], color=S.INK, lw=1.6)
    ax.plot([q3, hi], [y, y], color=S.INK, lw=1.6)
    ax.add_patch(matplotlib.patches.Rectangle((q1, y - 0.18), q3 - q1, 0.36, fill=True, facecolor=S.SHAPE_FILL, alpha=0.18, edgecolor=S.INK, lw=1.6))
    ax.add_patch(matplotlib.patches.Rectangle((q1, y - 0.18), q3 - q1, 0.36, fill=False, edgecolor=S.INK, lw=1.6))
    for x, h in ((lo, 0.1), (med, 0.18), (hi, 0.1)):
        ax.plot([x, x], [y - h, y + h], color=S.INK, lw=1.6)
    ax.set_xlim(c["xmin"], c["xmax"])
    ax.set_xticks(range(c["xmin"], c["xmax"] + 1, c["step"]))
    if c.get("minor"):
        ax.set_xticks(range(c["xmin"], c["xmax"] + 1, c["minor"]), minor=True)
        ax.grid(True, axis="x", which="minor", color=S.FAINT, linewidth=0.4)
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel(c.get("xlabel", ""))
    _grid(ax, "x")


def _histogram(ax, c):
    b = c["bounds"]
    for lo, hi, dens in zip(b, b[1:], c["densities"]):
        ax.bar(lo, dens, width=hi - lo, align="edge", color=S.SHAPE_FILL, alpha=0.85, edgecolor=S.INK, linewidth=1)
    ax.set_xlim(b[0], b[-1])
    ax.set_xticks(c.get("xticks", b))
    ax.set_ylim(0, c["ymax"])
    ystep = c["ystep"]
    ax.set_yticks([i * ystep for i in range(int(round(c["ymax"] / ystep)) + 1)])
    if c.get("yminor"):
        m = c["yminor"]
        ax.set_yticks([i * m for i in range(int(round(c["ymax"] / m)) + 1)], minor=True)
        ax.grid(True, axis="y", which="minor", color=S.FAINT, linewidth=0.4)
    ax.set_ylabel("Frequency density")
    ax.set_xlabel(c.get("xlabel", ""))
    _grid(ax)


def _scatter(ax, c):
    xs = [p[0] for p in c["points"]]
    ys = [p[1] for p in c["points"]]
    ax.scatter(xs, ys, marker="x", color=S.INK, s=36, linewidths=1.6)
    ax.set_xlim(*c["xlim"])
    ax.set_ylim(*c["ylim"])
    ax.set_xlabel(c.get("xlabel", ""))
    ax.set_ylabel(c.get("ylabel", ""))
    _grid(ax, "both")


def chart_svg(diagram: Diagram, scene: Scene, answers: bool) -> str:
    c = scene.chart
    kind = c["type"]
    size = {"pie": (4.2, 4.2), "box": (6, 2.2)}.get(kind, (5.4, 3.6))
    fig, ax = plt.subplots(figsize=size)
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")
    if kind == "bar":
        _bar(ax, c)
    elif kind == "pie":
        _pie(ax, c, diagram, answers)
    elif kind == "box":
        _box(ax, c)
    elif kind == "histogram":
        _histogram(ax, c)
    elif kind == "scatter":
        _scatter(ax, c)
    else:  # pragma: no cover
        raise ValueError(kind)
    if c.get("title"):
        ax.set_title(c["title"], fontsize=12)
    fig.tight_layout()
    buf = io.StringIO()
    fig.savefig(buf, format="svg", metadata={"Date": None})
    plt.close(fig)
    return buf.getvalue()
