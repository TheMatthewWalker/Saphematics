"""Transformations on a coordinate grid (Years 7 to 11). Diagram questions.

Translation, reflection, rotation and enlargement are separate generators.
Shapes are placed so that both the shape and its image fit on the grid, by
choosing the position from the allowed range directly (no retry loops).
Answers are the image's vertices, which lesson mode reveals one at a time,
then draws the image.
"""

from __future__ import annotations

import random
from fractions import Fraction

from ...core import Draft, Generator, Question
from ...diagrams.scene import Diagram, FigureBuilder, Grid, Part, Polygon
from ...fmt import LIST_SEP, frac
from ...registry import register
from .measures import _vec

STRAND = "Geometry and measures"
TOPIC = "Transformations"
SHAPES = [
    ((0, 0), (2, 0), (0, 3)),
    ((0, 0), (3, 0), (1, 2)),
    ((0, 0), (2, 0), (2, 2)),
    ((0, 0), (1, 0), (1, 3)),
    ((0, 1), (2, 0), (3, 2)),
    ((0, 0), (2, 0), (2, 1), (0, 2)),
]
NAMES = "PQRS"
G = 6  # grid runs from -G to G


def _shape(rng: random.Random, small: bool = False) -> tuple[tuple[int, int], ...]:
    shapes = [s for s in SHAPES if max(max(x, y) for x, y in s) <= 2] if small else SHAPES
    return rng.choice(shapes)


def _size(shape) -> tuple[int, int]:
    return max(x for x, _ in shape), max(y for _, y in shape)


def _place(shape, ox, oy):
    return tuple((x + ox, y + oy) for x, y in shape)


def _coords_tex(name: str, p) -> str:
    return rf"{name}'({frac(p[0])}, {frac(p[1])})"


def _coords_text(p) -> str:
    from ...diagrams.labels import number

    return f"({number(Fraction(p[0]))}, {number(Fraction(p[1]))})"


class _Transform(Generator):
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    grid = G
    ask = " Write down the coordinates of the vertices of the image."

    def _answer(self, shape, image, data, text) -> Draft:
        ans = LIST_SEP.join(_coords_tex(NAMES[i], p) for i, p in enumerate(image))
        data = {**data, "shape": shape, "image": tuple(image)}
        return Draft(instruction=text + self.ask, prompt="", answer=ans, answer_value=tuple(image), data=data)

    def _figure(self, q: Question, extra=None) -> Diagram:
        shape, image = q.data["shape"], q.data["image"]
        f = FigureBuilder()
        names = []
        for i, (x, y) in enumerate(shape):
            f.point(f"o{i}", x, y)
            names.append(f"o{i}")
        f.add(Polygon("object", tuple(names), label="A"))
        if extra:
            extra(f)
        parts = []
        show_image = q.level != 3 or not self.backwards
        if show_image:
            for i, p in enumerate(image):
                pid = f"v{i}"
                f.point(f"i{i}", float(p[0]), float(p[1]), label=f"{NAMES[i]}′", part=pid)
                parts.append(Part(pid, "", f"{NAMES[i]}′ {_coords_text(p)}", _coords_tex(NAMES[i], p), None))
            f.add(Polygon("image", tuple(f"i{i}" for i in range(len(image))), label="B", part=parts[-1].id, fill="image"))
        g = self.grid
        scene = f.scene(grid=Grid(-g, g, -g, g, step=2 if g > 6 else 1))
        # Vertex names on the object, so answers can say which vertex is which.
        named = []
        for e in scene.elements:
            if e.id.startswith("o") and hasattr(e, "x"):
                i = int(e.id[1:])
                e = type(e)(e.id, e.x, e.y, label=NAMES[i])
            named.append(e)
        scene = type(scene)(**{**scene.__dict__, "elements": tuple(named)})
        return Diagram((scene,), tuple(parts) + self._extra_parts(q))

    backwards = False

    def _extra_parts(self, q):
        return ()

    def draw(self, q: Question) -> Diagram:
        return self._figure(q)


@register
class Translation(_Transform):
    id = "geometry.transformations.translation"
    title = "Translation by a vector"
    levels = {1: "Positive vector components", 2: "Negative components", 3: "Work backwards: find the vector"}
    backwards = True

    def build(self, level: int, rng: random.Random) -> Draft:
        shape = _shape(rng)
        w, h = _size(shape)
        if level == 1:
            a, b = rng.randint(1, 5), rng.randint(1, 5)
        else:
            a, b = rng.choice([n for n in range(-5, 6) if n]), rng.randint(-5, -1)
            if rng.random() < 0.5:
                a, b = b, a
        ox = rng.randint(-G - min(0, a), G - w - max(0, a))
        oy = rng.randint(-G - min(0, b), G - h - max(0, b))
        obj = _place(shape, ox, oy)
        image = tuple((x + a, y + b) for x, y in obj)
        if level < 3:
            return self._answer(obj, image, {"vector": (a, b)}, rf"Translate shape A by the vector \({_vec(a, b)}\).")
        text = "Shape A is translated onto shape B. Write down the column vector of the translation."
        return Draft(instruction=text, prompt="", answer=_vec(a, b), answer_value=(a, b), data={"shape": obj, "image": image, "vector": (a, b)})

    def _extra_parts(self, q):
        if q.level == 3:
            a, b = q.data["vector"]
            return (Part("vector", "", f"({a}, {b}) as a column vector".replace("-", "−"), _vec(a, b), None),)
        return ()

    def draw(self, q: Question) -> Diagram:
        if q.level < 3:
            return self._figure(q)

        def extra(f):
            for i, (x, y) in enumerate(q.data["image"]):
                f.point(f"b{i}", x, y)
            f.add(Polygon("image", tuple(f"b{i}" for i in range(len(q.data["image"]))), label="B", fill="image"))

        return self._figure(q, extra)


def _mirror(line: str, p):
    x, y = p
    kind, k = line[0], line[1]
    if kind == "x":
        return (2 * k - x, y)
    if kind == "y":
        return (x, 2 * k - y)
    if kind == "y=x":
        return (y, x)
    return (-y, -x)


def _line_name(line) -> str:
    kind, k = line
    if kind in ("y=x", "y=-x"):
        return {"y=x": "y = x", "y=-x": "y = -x"}[kind]
    if k == 0:
        return {"x": "the y-axis", "y": "the x-axis"}[kind]
    return f"{kind} = {k}"


@register
class Reflection(_Transform):
    id = "geometry.transformations.reflection"
    title = "Reflection in a line"
    levels = {1: "Reflect in the x-axis or y-axis", 2: "Reflect in x = k or y = k", 3: "Reflect in y = x or y = -x"}

    def build(self, level: int, rng: random.Random) -> Draft:
        shape = _shape(rng)
        w, h = _size(shape)
        if level < 3:
            kind = rng.choice(["x", "y"])
            k = 0 if level == 1 else rng.choice([-2, -1, 1, 2])
            # Shape on the side of the line with more room, image on the other side.
            lo_side = k >= 0
            along = (w, h) if kind == "x" else (h, w)
            if lo_side:
                o1 = rng.randint(2 * k - G, k - 1 - along[0])
            else:
                o1 = rng.randint(k + 1, 2 * k + G - along[0])
            o2 = rng.randint(-G, G - along[1])
            ox, oy = (o1, o2) if kind == "x" else (o2, o1)
            line = (kind, k)
        else:
            kind = rng.choice(["y=x", "y=-x"])
            if kind == "y=x":
                m = min(x - y for x, y in shape)
                ox = rng.randint(-2, G - w)
                oy = rng.randint(-G, min(ox + m - 1, G - h))
            else:
                ox = rng.randint(-2, G - w)
                oy = rng.randint(max(-G, -ox + 1), G - h)
            line = (kind, 0)
        obj = _place(shape, ox, oy)
        image = tuple(_mirror(line, p) for p in obj)
        name = _line_name(line)
        where = name if name.startswith("the") else f"the line \\({name}\\)"
        return self._answer(obj, image, {"line": line}, f"Reflect shape A in {where}.")

    def draw(self, q: Question) -> Diagram:
        kind, k = q.data["line"]

        def extra(f):
            from ...diagrams.scene import Segment

            g = G
            ends = {
                "x": ((k, -g), (k, g)),
                "y": ((-g, k), (g, k)),
                "y=x": ((-g, -g), (g, g)),
                "y=-x": ((-g, g), (g, -g)),
            }[kind]
            f.point("m1", *ends[0])
            f.point("m2", *ends[1])
            label = _line_name(q.data["line"])
            label = "" if label.startswith("the ") else label.replace("-", "−")
            f.add(Segment("mirror", "m1", "m2", label=label, dashed=True, label_side=1))

        return self._figure(q, extra)


def _rotate(p, centre, turn: int):
    """turn: +90 anticlockwise, -90 clockwise, 180."""
    x, y = p[0] - centre[0], p[1] - centre[1]
    x, y = {90: (-y, x), -90: (y, -x), 180: (-x, -y)}[turn]
    return (x + centre[0], y + centre[1])


@register
class Rotation(_Transform):
    id = "geometry.transformations.rotation"
    title = "Rotation about a point"
    levels = {1: "180° about the origin", 2: "90° clockwise or anticlockwise about the origin", 3: "About a point that is not the origin"}

    def build(self, level: int, rng: random.Random) -> Draft:
        shape = _shape(rng)
        w, h = _size(shape)
        centre = (0, 0) if level < 3 else (rng.choice([-2, -1, 1, 2]), rng.choice([-2, -1, 1, 2]))
        turn = 180 if level == 1 else rng.choice([90, -90]) if level == 2 else rng.choice([90, -90, 180])
        # Shape kept within 4 squares of the centre, clear of it, so the image fits too.
        rx = rng.randint(1, 4 - w)
        ry = rng.randint(-4, 4 - h)
        obj = _place(shape, centre[0] + rx, centre[1] + ry)
        quarter = rng.choice([0, 90, 180, -90])
        if quarter:
            obj = tuple(_rotate(p, centre, quarter) for p in obj)
        image = tuple(_rotate(p, centre, turn) for p in obj)
        how = {180: "180°", 90: "90° anticlockwise", -90: "90° clockwise"}[turn]
        about = "the origin" if centre == (0, 0) else f"the point \\(({centre[0]}, {centre[1]})\\)"
        return self._answer(obj, image, {"centre": centre, "turn": turn}, f"Rotate shape A {how} about {about}.")

    def draw(self, q: Question) -> Diagram:
        cx, cy = q.data["centre"]

        def extra(f):
            if (cx, cy) != (0, 0):
                f.point("centre", cx, cy, dot=True)

        return self._figure(q, extra)


@register
class Enlargement(_Transform):
    id = "geometry.transformations.enlargement"
    title = "Enlargement from a centre"
    levels = {1: "Whole-number scale factor", 2: "Fractional scale factor (1/2)", 3: "Negative scale factor"}
    grid = 8

    def build(self, level: int, rng: random.Random) -> Draft:
        g = self.grid
        if level == 1:
            k = Fraction(rng.choice([2, 3]))
            shape = _shape(rng, small=True)
        elif level == 2:
            k = Fraction(1, 2)
            shape = tuple((2 * x, 2 * y) for x, y in _shape(rng, small=True))
        else:
            k = Fraction(rng.choice([-1, -2]))
            shape = _shape(rng, small=True)
        w, h = _size(shape)
        step = 2 if level == 2 else 1
        rel = (step * rng.choice([1, 2]), step * rng.choice([-1, 0, 1]))  # shape's offset from the centre
        rel_pts = [(x + rel[0], y + rel[1]) for x, y in shape]
        xs = [0] + [x for x, _ in rel_pts] + [k * x for x, _ in rel_pts]  # 0: the centre is on the grid too
        ys = [0] + [y for _, y in rel_pts] + [k * y for _, y in rel_pts]
        cx = rng.randint(int(-g - min(xs)), int(g - max(xs)))
        cy = rng.randint(int(-g - min(ys)), int(g - max(ys)))
        obj = tuple((x + cx, y + cy) for x, y in rel_pts)
        image = tuple((cx + k * x, cy + k * y) for x, y in rel_pts)
        image = tuple((int(x), int(y)) for x, y in image)
        sf = frac(k)
        text = rf"Enlarge shape A by scale factor \({sf}\), centre \(({cx}, {cy})\)."
        return self._answer(obj, image, {"centre": (cx, cy), "k": str(k)}, text)

    def draw(self, q: Question) -> Diagram:
        cx, cy = q.data["centre"]

        def extra(f):
            f.point("centre", cx, cy, dot=True)

        return self._figure(q, extra)
