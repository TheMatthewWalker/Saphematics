"""A diagram, described as plain data.

A generator builds its question first (``build``), then draws it (``draw``)
from the finished question's own numbers. ``draw`` never sees the random
generator, so a diagram can never disagree with its question: it is a picture
of ``question.data``, nothing more.

The description below is all a renderer needs:

* ``render.svg`` turns it into a static SVG for worksheets and answer keys
  (drawsvg for figures, matplotlib for charts);
* ``Diagram.to_json`` hands the same description to the lesson-mode player
  (JSXGraph in the browser), which can rotate it, highlight sides and angles,
  and reveal the answers one at a time.

Coordinates are maths units with y pointing up. They are floats because they
are only used for drawing; every *answer* is still computed exactly by the
generator. A test measures every drawn length and angle against its label, so
"drawn to scale" is checked, not assumed.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, fields
from typing import Any, Sequence


# --------------------------------------------------------------------------
# Answer parts
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Part:
    """One answer that lesson mode reveals on its own (a side, an angle, a
    table cell...). Diagram elements point to it by ``id``.

    ``label`` is what the question shows (``x``, ``?``, or blank); ``answer``
    is plain text for the diagram (``7.4 cm``); ``latex`` is the same answer
    for the answer list. ``value`` is the number the drawing should match, so
    the accuracy tests can measure it (``None`` when there is nothing to
    measure).
    """

    id: str
    label: str
    answer: str
    latex: str
    value: float | None = None


# --------------------------------------------------------------------------
# Figure elements (geometry scenes)
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Point:
    id: str
    x: float
    y: float
    label: str = ""  # vertex name, e.g. "A"
    dot: bool = False  # draw a visible dot
    part: str = ""  # a point whose position is an answer (transformations)


@dataclass(frozen=True)
class Segment:
    id: str
    a: str  # point ids
    b: str
    label: str = ""  # shown text, e.g. "8 cm"
    part: str = ""  # Part id: show the part's label, reveal its answer
    length: float | None = None  # the labelled value, for the to-scale test
    ticks: int = 0  # equal-length marks
    arrows: int = 0  # parallel-line arrow marks
    dashed: bool = False
    style: str = "line"  # line | faint | north (arrow + N) | answer (hidden until its part is revealed)
    label_side: int = 0  # +1 left of a->b, -1 right, 0 away from the centre
    mark_at: float = 0.5  # where along the side the ticks / arrows go


@dataclass(frozen=True)
class Polygon:
    id: str
    points: tuple[str, ...]
    label: str = ""  # name written inside, e.g. "A"
    part: str = ""  # whole shape is an answer (the image of a transformation)
    fill: str = "shape"  # shape | image | none


@dataclass(frozen=True)
class Circle:
    id: str
    centre: str
    radius: float


@dataclass(frozen=True)
class Angle:
    """The angle at ``vertex`` between rays to ``a`` and ``c``.

    Drawn as the angle turning anticlockwise from ray ``a`` to ray ``c``, so
    the caller chooses which side (and can mark a reflex angle).
    """

    id: str
    a: str
    vertex: str
    c: str
    label: str = ""
    part: str = ""
    degrees: float | None = None  # the labelled value, for the to-scale test
    right: bool = False  # draw a right-angle square


@dataclass(frozen=True)
class Text:
    id: str
    x: float
    y: float
    text: str = ""
    part: str = ""
    size: str = "normal"  # normal | small


@dataclass(frozen=True)
class Curve:
    """A graph drawn through many points (a plotted line or curve)."""

    id: str
    points: tuple[tuple[float, float], ...]
    part: str = ""  # hidden until this part is revealed


@dataclass(frozen=True)
class Table:
    """A small table (frequency table, sample-space grid, table of values).

    Each cell is plain text, or ``"@part_id"`` for a cell that is an answer.
    The first row is the header row.
    """

    id: str
    rows: tuple[tuple[str, ...], ...]
    header_column: bool = False  # first column is a header too


ELEMENT_TYPES = {cls.__name__.lower(): cls for cls in (Point, Segment, Polygon, Circle, Angle, Text, Table, Curve)}


@dataclass(frozen=True)
class Grid:
    """Squared paper with axes, for coordinates and graphs."""

    xmin: int
    xmax: int
    ymin: int
    ymax: int
    axes: bool = True
    step: int = 1  # number labels every ``step`` units


@dataclass(frozen=True)
class Scene:
    """One picture: a figure, a chart or a table.

    ``kind`` is ``figure`` (points, lines, angles; drawn with drawsvg / JSXGraph),
    ``chart`` (bar, pie, box plot, histogram, scatter; drawn with matplotlib),
    or ``table``.
    """

    kind: str
    elements: tuple[Any, ...] = ()
    grid: Grid | None = None
    chart: dict | None = None  # chart spec, see charts.py
    rotatable: bool = False  # lesson mode may turn it (not grids, bearings, charts)
    to_scale: bool = True  # lengths and angles are drawn to their labels
    answer_only: bool = False  # only shown with the answers (e.g. the finished pie)
    caption: str = ""
    size: float = 1.0  # relative drawing size (a smaller similar shape is drawn smaller)

    def points(self) -> dict[str, Point]:
        return {e.id: e for e in self.elements if isinstance(e, Point)}

    def by_type(self, cls):
        return [e for e in self.elements if isinstance(e, cls)]


@dataclass(frozen=True)
class Diagram:
    scenes: tuple[Scene, ...]
    parts: tuple[Part, ...] = ()

    def part(self, pid: str) -> Part:
        return next(p for p in self.parts if p.id == pid)

    def to_json(self) -> dict:
        """Plain dict for the lesson-mode player (and for saving)."""

        def element(e):
            d = {"type": type(e).__name__.lower()}
            d.update({f.name: getattr(e, f.name) for f in fields(e)})
            return d

        return {
            "parts": [asdict(p) for p in self.parts],
            "scenes": [
                {
                    "kind": s.kind,
                    "rotatable": s.rotatable,
                    "answer_only": s.answer_only,
                    "to_scale": s.to_scale,
                    "caption": s.caption,
                    "size": s.size,
                    "grid": asdict(s.grid) if s.grid else None,
                    "chart": s.chart,
                    "elements": [element(e) for e in s.elements],
                }
                for s in self.scenes
            ],
        }


# --------------------------------------------------------------------------
# Small geometry helpers used by generators' draw methods and the renderers
# --------------------------------------------------------------------------


def polar(r: float, degrees: float, origin: tuple[float, float] = (0.0, 0.0)) -> tuple[float, float]:
    t = math.radians(degrees)
    return origin[0] + r * math.cos(t), origin[1] + r * math.sin(t)


def measure_angle(a: Point, v: Point, c: Point) -> float:
    """Anticlockwise turn from ray v->a to ray v->c, in degrees (0 to 360)."""
    t1 = math.atan2(a.y - v.y, a.x - v.x)
    t2 = math.atan2(c.y - v.y, c.x - v.x)
    return math.degrees(t2 - t1) % 360


def distance(p: Point, q: Point) -> float:
    return math.hypot(p.x - q.x, p.y - q.y)


def centre_of(points: Sequence[Point]) -> tuple[float, float]:
    xs = [p.x for p in points]
    ys = [p.y for p in points]
    return sum(xs) / len(xs), sum(ys) / len(ys)


class FigureBuilder:
    """Collects the elements of a figure with short calls, for ``draw`` methods."""

    def __init__(self, turn: float = 0.0, mirror: bool = False):
        """``turn`` (degrees) and ``mirror`` (reflect in the y-axis) are applied
        to every point, so a figure can be printed in different orientations
        without changing its sizes."""
        self.elements = []
        self._pts = {}
        self._turn = math.radians(turn)
        self._mirror = mirror

    def point(self, pid: str, x: float, y: float, **kw) -> Point:
        if self._mirror:
            x = -x
        c, s = math.cos(self._turn), math.sin(self._turn)
        x, y = x * c - y * s, x * s + y * c
        p = Point(pid, float(x), float(y), **kw)
        self._pts[pid] = p
        self.elements.append(p)
        return p

    def segment(self, a: str, b: str, **kw) -> Segment:
        s = Segment(f"s_{a}{b}", a, b, **kw)
        self.elements.append(s)
        return s

    def angle(self, a: str, v: str, c: str, inside: bool = True, **kw) -> Angle:
        """Mark the angle a-v-c. With ``inside`` (the default) the smaller of
        the two angles is marked, whichever order a and c are given in."""
        if inside and measure_angle(self._pts[a], self._pts[v], self._pts[c]) > 180:
            a, c = c, a
        e = Angle(f"a_{a}{v}{c}", a, v, c, **kw)
        self.elements.append(e)
        return e

    def add(self, *elements) -> None:
        self.elements.extend(elements)

    def scene(self, **kw) -> "Scene":
        return Scene("figure", tuple(self.elements), **kw)
