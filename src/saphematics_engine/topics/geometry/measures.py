"""Geometry and measures that need no diagram: angle facts, polygons, area,
perimeter, circles, volume, surface area, Pythagoras, trigonometry, unit
conversion and vectors (Years 7 to 11).

Each shape and each fact is its own generator, so a level never swaps one
formula for another. Levels move from whole numbers to decimals, then to
working backwards from the answer. Diagram-based topics (constructions,
transformations, bearings, circle theorems...) come later with a drawing
layer.

pi, square roots and trig values are computed with 60-digit Decimals, so
rounding to 1 or 2 decimal places is always correct.
"""

from __future__ import annotations

import math
import random
from decimal import Decimal, getcontext
from fractions import Fraction

from ...core import Draft, Generator
from ...fmt import PI, dec, frac, join_list, num, round_dp, strip
from ...registry import register

getcontext().prec = 60
STRAND = "Geometry and measures"


def unit_ans(value, unit: str) -> str:
    return rf"{num(value)}\ \text{{{unit}}}"


def deg(x) -> str:
    return rf"{num(x)}^{{\circ}}"


# --------------------------------------------------------------------------
# Angles
# --------------------------------------------------------------------------


class _AngleFact(Generator):
    strand = STRAND
    topic = "Angle facts"
    total = 180
    where = ""
    levels = {
        1: "One missing angle",
        2: "Several known angles",
        3: "Angles written with algebra (form and solve an equation)",
    }
    count = (1, 1, 2)  # known angles at levels 1, 2, and for the algebra level

    extra_known = 0  # known angles shown alongside the two algebra angles

    def build(self, level: int, rng: random.Random) -> Draft:
        if level < 3:
            k = self.count[level - 1]
            known = self._split(rng, k + 1)
            missing = known.pop()
            listed = join_list(deg(a) for a in known)
            are = "angles are" if len(known) > 1 else "angle is"
            text = rf"{self.where} The other {are} \({listed}\). Find the missing angle."
            return Draft(instruction=text, prompt="", answer=deg(missing), answer_value=missing, data={"known": tuple(known)})
        # Algebra level: angles (a x + b) and (c x + d), plus any known angles.
        parts = self._split(rng, 2 + self.extra_known)
        first, second, others = parts[0], parts[1], parts[2:]
        x = rng.randint(2, 12)
        a, c = rng.randint(1, 4), rng.randint(1, 4)
        a = min(a, (first - 1) // x) or 1  # keep b = first - a x within reason
        c = min(c, (second - 1) // x) or 1
        b, d = first - a * x, second - c * x
        bits = [rf"\(({_lin(a, b)})^{{\circ}}\)", rf"\(({_lin(c, d)})^{{\circ}}\)"]
        shown = " and ".join(bits)
        extra = f" The other angle{'s are' if len(others) > 1 else ' is'} \\({join_list(deg(o) for o in others)}\\)." if others else ""
        text = f"{self.where} Two of the angles are {shown}.{extra} Find \\(x\\)."
        return Draft(instruction=text, prompt="", answer=f"x = {x}", answer_value=x, data={"a": a, "b": b, "c": c, "d": d, "others": tuple(others)})

    def _split(self, rng: random.Random, parts: int) -> list[int]:
        """``parts`` positive whole angles adding to ``total``, each at least 5."""
        cuts = sorted(rng.sample(range(1, self.total // 5), parts - 1))
        sizes = [b - a for a, b in zip([0] + cuts, cuts + [self.total // 5])]
        return [5 * s for s in sizes] if rng.random() < 0.3 else self._jiggle(rng, [5 * s for s in sizes])

    @staticmethod
    def _jiggle(rng: random.Random, angles: list[int]) -> list[int]:
        """Move a few degrees between angles so not everything is a multiple of 5."""
        out = angles[:]
        for i in range(len(out) - 1):
            j = rng.randint(0, 4)
            if out[i] - j >= 10:
                out[i] -= j
                out[i + 1] += j
        return out


def _lin(a: int, b: int) -> str:
    from ...fmt import poly

    return poly([a, b])


@register
class AnglesOnALine(_AngleFact):
    id = "geometry.angles.straight_line"
    title = "Angles on a straight line"
    total = 180
    where = "Some angles meet on a straight line and fill it."
    count = (1, 2, 2)


@register
class AnglesAroundAPoint(_AngleFact):
    id = "geometry.angles.around_point"
    title = "Angles around a point"
    total = 360
    where = "Some angles meet at a point and go all the way round."
    count = (2, 3, 2)
    extra_known = 1


@register
class AnglesInATriangle(_AngleFact):
    id = "geometry.angles.triangle"
    title = "Angles in a triangle"
    total = 180
    where = "This is about the three angles of a triangle."
    count = (2, 2, 2)
    extra_known = 1
    levels = {1: "Two angles given", 2: "Isosceles triangles", 3: "Angles written with algebra"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level != 2:
            return super().build(level, rng)
        if rng.random() < 0.5:
            apex = rng.randint(10, 160)
            if apex % 2:
                apex += 1
            base = (180 - apex) // 2
            text = rf"An isosceles triangle has one angle of \({deg(apex)}\) between its two equal sides. Find the size of each of the other angles."
            return Draft(instruction=text, prompt="", answer=deg(base), answer_value=base, data={"apex": apex})
        base = rng.randint(20, 85)
        apex = 180 - 2 * base
        text = rf"An isosceles triangle has two equal angles of \({deg(base)}\). Find the third angle."
        return Draft(instruction=text, prompt="", answer=deg(apex), answer_value=apex, data={"base": base})


@register
class AnglesInAQuadrilateral(_AngleFact):
    id = "geometry.angles.quadrilateral"
    title = "Angles in a quadrilateral"
    total = 360
    where = "This is about the four angles of a quadrilateral."
    count = (3, 3, 2)
    extra_known = 2
    levels = {1: "Three angles given", 3: "Angles written with algebra"}


@register
class PolygonAngleSum(Generator):
    id = "geometry.polygons.interior_sum"
    title = "Sum of the interior angles of a polygon"
    strand = STRAND
    topic = "Polygons"
    levels = {1: "Polygons up to 10 sides", 2: "Polygons up to 30 sides", 3: "Find the number of sides from the sum"}

    def build(self, level: int, rng: random.Random) -> Draft:
        n = rng.randint(3, 10) if level == 1 else rng.randint(11, 30)
        total = (n - 2) * 180
        if level < 3:
            return Draft(
                instruction=f"Work out the sum of the interior angles of a polygon with {n} sides.",
                prompt="",
                answer=deg(total),
                answer_value=total,
                data={"n": n},
            )
        return Draft(
            instruction=rf"The interior angles of a polygon add up to \({deg(num(total))}\). How many sides does it have?",
            prompt="",
            answer=str(n),
            answer_value=n,
            data={"total": total},
        )


@register
class RegularPolygonAngles(Generator):
    id = "geometry.polygons.regular_angles"
    title = "Interior and exterior angles of regular polygons"
    strand = STRAND
    topic = "Polygons"
    levels = {
        1: "Exterior angle from the number of sides",
        2: "Interior angle from the number of sides",
        3: "Number of sides from an interior or exterior angle",
    }
    SIDES = [3, 4, 5, 6, 8, 9, 10, 12, 15, 18, 20, 24, 30, 36]

    def build(self, level: int, rng: random.Random) -> Draft:
        n = rng.choice(self.SIDES)
        ext = 360 // n
        interior = 180 - ext
        if level == 1:
            text, ans, value = f"A regular polygon has {n} sides. Work out the size of each exterior angle.", deg(ext), ext
        elif level == 2:
            text, ans, value = f"A regular polygon has {n} sides. Work out the size of each interior angle.", deg(interior), interior
        else:
            which, angle = rng.choice([("exterior", ext), ("interior", interior)])
            text = rf"Each {which} angle of a regular polygon is \({deg(angle)}\). How many sides does it have?"
            ans, value = str(n), n
        return Draft(instruction=text, prompt="", answer=ans, answer_value=value, data={"n": n})


# --------------------------------------------------------------------------
# Area, perimeter and volume
# --------------------------------------------------------------------------


def _length(rng: random.Random, level: int, lo: int = 2, hi: int = 20) -> Decimal:
    """Whole numbers at level 1, one decimal place at level 2."""
    if level == 2:
        return strip(Decimal(rng.randint(lo * 10 + 1, hi * 10)) / 10)
    return Decimal(rng.randint(lo, hi))


class _Shape(Generator):
    """A formula area = f(lengths). Level 3 gives the area and asks for a length."""

    strand = STRAND
    levels = {1: "Whole-number lengths", 2: "Decimal lengths", 3: "Work backwards: find a length from the area"}
    unit = "cm"
    quantity = "area"
    shape = ""
    names: tuple[str, ...] = ()

    def formula(self, dims: list[Decimal]) -> Decimal:
        raise NotImplementedError

    def build(self, level: int, rng: random.Random) -> Draft:
        dims = [_length(rng, min(level, 2)) for _ in self.names]
        dims = self.adjust(rng, dims)
        value = strip(self.formula(dims))
        power = "^2" if self.quantity == "area" else "^3" if self.quantity == "volume" else ""
        u = self.unit + ("²" if power == "^2" else "³" if power == "^3" else "")
        if level < 3:
            given = ", ".join(rf"{n} \({num(d)}\) {self.unit}" for n, d in zip(self.names, dims))
            text = f"A {self.shape} has {given}. Work out its {self.quantity}."
            return Draft(instruction=text, prompt="", answer=unit_ans(value, u), answer_value=value, data={"dims": tuple(map(str, dims))})
        hide = rng.randrange(len(self.names)) if self.can_hide_any else 0
        given = ", ".join(rf"{n} \({num(d)}\) {self.unit}" for i, (n, d) in enumerate(zip(self.names, dims)) if i != hide)
        text = rf"A {self.shape} has {self.quantity} \({num(value)}\) {u} and {given}. Work out its {self.names[hide]}."
        return Draft(
            instruction=text,
            prompt="",
            answer=unit_ans(dims[hide], self.unit),
            answer_value=dims[hide],
            data={"dims": tuple(map(str, dims)), "hidden": hide},
        )

    can_hide_any = True

    def adjust(self, rng: random.Random, dims: list[Decimal]) -> list[Decimal]:
        return dims


@register
class RectangleArea(_Shape):
    id = "geometry.area.rectangle"
    title = "Area of a rectangle"
    topic = "Area and perimeter"
    shape = "rectangle"
    names = ("length", "width")

    def formula(self, d):
        return d[0] * d[1]


@register
class RectanglePerimeter(_Shape):
    id = "geometry.perimeter.rectangle"
    title = "Perimeter of a rectangle"
    topic = "Area and perimeter"
    shape = "rectangle"
    quantity = "perimeter"
    names = ("length", "width")

    def formula(self, d):
        return 2 * (d[0] + d[1])


@register
class TriangleArea(_Shape):
    id = "geometry.area.triangle"
    title = "Area of a triangle"
    topic = "Area and perimeter"
    shape = "triangle"
    names = ("base", "perpendicular height")

    def formula(self, d):
        return d[0] * d[1] / 2


@register
class ParallelogramArea(_Shape):
    id = "geometry.area.parallelogram"
    title = "Area of a parallelogram"
    topic = "Area and perimeter"
    shape = "parallelogram"
    names = ("base", "perpendicular height")

    def formula(self, d):
        return d[0] * d[1]


@register
class TrapeziumArea(_Shape):
    id = "geometry.area.trapezium"
    title = "Area of a trapezium"
    topic = "Area and perimeter"
    shape = "trapezium"
    names = ("parallel side", "other parallel side", "perpendicular height")
    can_hide_any = False  # level 3 asks for the height

    def adjust(self, rng, dims):
        if dims[0] == dims[1]:
            dims[1] += 1
        return dims

    def formula(self, d):
        return (d[0] + d[1]) * d[2] / 2

    def build(self, level, rng):
        if level < 3:
            return super().build(level, rng)
        a, b, h = (Decimal(rng.randint(2, 20)) for _ in range(3))
        if a == b:
            b += 1
        area = strip((a + b) * h / 2)
        text = rf"A trapezium has parallel sides \({num(a)}\) cm and \({num(b)}\) cm and area \({num(area)}\) cm². Work out its perpendicular height."
        return Draft(instruction=text, prompt="", answer=unit_ans(h, "cm"), answer_value=h, data={"a": str(a), "b": str(b)})


@register
class CuboidVolume(_Shape):
    id = "geometry.volume.cuboid"
    title = "Volume of a cuboid"
    topic = "Volume and surface area"
    shape = "cuboid"
    quantity = "volume"
    names = ("length", "width", "height")

    def formula(self, d):
        return d[0] * d[1] * d[2]


@register
class CuboidSurfaceArea(_Shape):
    id = "geometry.surface_area.cuboid"
    title = "Surface area of a cuboid"
    topic = "Volume and surface area"
    shape = "cuboid"
    quantity = "surface area"
    names = ("length", "width", "height")
    levels = {1: "Whole-number lengths", 2: "Decimal lengths"}

    def formula(self, d):
        return 2 * (d[0] * d[1] + d[1] * d[2] + d[0] * d[2])

    def build(self, level, rng):
        draft = super().build(level, rng)
        # surface area is an area: fix the unit the base class chose
        return Draft(
            instruction=draft.instruction,
            prompt=draft.prompt,
            answer=unit_ans(draft.answer_value, "cm²"),
            answer_value=draft.answer_value,
            data=draft.data,
        )


@register
class PrismVolume(Generator):
    id = "geometry.volume.prism"
    title = "Volume of a prism"
    strand = STRAND
    topic = "Volume and surface area"
    levels = {1: "Area of cross-section given", 2: "Triangular prism (find the cross-section first)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        length = Decimal(rng.randint(2, 25))
        if level == 1:
            area = Decimal(rng.randint(5, 80))
            text = rf"A prism has a cross-section of area \({num(area)}\) cm² and length \({num(length)}\) cm. Work out its volume."
        else:
            b, h = rng.randint(2, 15), rng.randint(2, 15)
            area = Decimal(b * h) / 2
            text = rf"A triangular prism has length \({num(length)}\) cm. Its cross-section is a triangle with base \({b}\) cm and perpendicular height \({h}\) cm. Work out its volume."
        value = strip(area * length)
        return Draft(instruction=text, prompt="", answer=unit_ans(value, "cm³"), answer_value=value, data={})


# --------------------------------------------------------------------------
# Circles, cylinders, spheres and cones
# --------------------------------------------------------------------------


def _pi_answer(coef: Fraction, unit: str, exact: bool) -> tuple[str, object]:
    if exact:
        c = frac(coef)
        text = (r"\pi" if coef == 1 else f"{c}\\pi")
        return rf"{text}\ \text{{{unit}}}", coef
    value = round_dp(Decimal(coef.numerator) * PI / coef.denominator, 1)
    return unit_ans(value, unit), value


@register
class CircleCircumference(Generator):
    id = "geometry.circles.circumference"
    title = "Circumference of a circle"
    strand = STRAND
    topic = "Circles"
    levels = {1: "Answer in terms of π", 2: "Answer to 1 decimal place", 3: "Given the diameter or radius, mixed"}

    def build(self, level: int, rng: random.Random) -> Draft:
        r = rng.randint(1, 20)
        use_d = level == 3 and rng.random() < 0.5
        given = rf"diameter \({2 * r}\) cm" if use_d else rf"radius \({r}\) cm"
        exact = level == 1
        ans, value = _pi_answer(Fraction(2 * r), "cm", exact)
        how = r"Give your answer in terms of \(\pi\)." if exact else "Give your answer to 1 decimal place."
        return Draft(instruction=f"A circle has {given}. Work out its circumference. {how}", prompt="", answer=ans, answer_value=value, data={"r": r})


@register
class CircleArea(Generator):
    id = "geometry.circles.area"
    title = "Area of a circle"
    strand = STRAND
    topic = "Circles"
    levels = {
        1: "Answer in terms of π",
        2: "Answer to 1 decimal place",
        3: "Find the radius from the area (in terms of π)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        r = rng.randint(1, 20)
        if level == 3:
            return Draft(
                instruction=rf"A circle has area \({r * r}\pi\) cm². Work out its radius.",
                prompt="",
                answer=unit_ans(r, "cm"),
                answer_value=r,
                data={"r": r},
            )
        use_d = rng.random() < 0.3
        given = rf"diameter \({2 * r}\) cm" if use_d else rf"radius \({r}\) cm"
        exact = level == 1
        ans, value = _pi_answer(Fraction(r * r), "cm²", exact)
        how = r"Give your answer in terms of \(\pi\)." if exact else "Give your answer to 1 decimal place."
        return Draft(instruction=f"A circle has {given}. Work out its area. {how}", prompt="", answer=ans, answer_value=value, data={"r": r})


@register
class ArcAndSector(Generator):
    id = "geometry.circles.arc_sector"
    title = "Arc length and sector area"
    strand = STRAND
    topic = "Circles"
    levels = {1: "Arc length (in terms of π)", 2: "Sector area (in terms of π)", 3: "Arc length or sector area to 1 decimal place"}

    def build(self, level: int, rng: random.Random) -> Draft:
        angle = rng.choice([30, 40, 45, 60, 72, 80, 90, 120, 135, 150, 210, 240, 270, 300])
        r = rng.randint(2, 15)
        kind = "arc" if level == 1 else "sector" if level == 2 else rng.choice(["arc", "sector"])
        coef = Fraction(angle, 360) * (2 * r if kind == "arc" else r * r)
        unit = "cm" if kind == "arc" else "cm²"
        exact = level < 3
        ans, value = _pi_answer(coef, unit, exact)
        what = "the arc length" if kind == "arc" else "the area of the sector"
        how = r"Give your answer in terms of \(\pi\)." if exact else "Give your answer to 1 decimal place."
        text = rf"A sector of a circle has radius \({r}\) cm and angle \({deg(angle)}\). Work out {what}. {how}"
        return Draft(instruction=text, prompt="", answer=ans, answer_value=value, data={"r": r, "angle": angle, "kind": kind})


@register
class CylinderVolume(Generator):
    id = "geometry.volume.cylinder"
    title = "Volume of a cylinder"
    strand = STRAND
    topic = "Volume and surface area"
    levels = {1: "Answer in terms of π", 2: "Answer to 1 decimal place"}

    def build(self, level: int, rng: random.Random) -> Draft:
        r, h = rng.randint(1, 12), rng.randint(2, 20)
        ans, value = _pi_answer(Fraction(r * r * h), "cm³", level == 1)
        how = r"Give your answer in terms of \(\pi\)." if level == 1 else "Give your answer to 1 decimal place."
        text = rf"A cylinder has radius \({r}\) cm and height \({h}\) cm. Work out its volume. {how}"
        return Draft(instruction=text, prompt="", answer=ans, answer_value=value, data={"r": r, "h": h})


@register
class SphereConeVolume(Generator):
    id = "geometry.volume.sphere_cone"
    title = "Volume of spheres, cones and pyramids"
    strand = STRAND
    topic = "Volume and surface area"
    levels = {1: "Square-based pyramid", 2: "Cone (in terms of π)", 3: "Sphere (in terms of π)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            side, h = rng.randint(2, 12), rng.randint(2, 15)
            value = Fraction(side * side * h, 3)
            text = rf"A pyramid has a square base of side \({side}\) cm and perpendicular height \({h}\) cm. Work out its volume."
            shown = frac(value) if value.denominator != 1 else num(value.numerator)
            return Draft(instruction=text, prompt="", answer=rf"{shown}\ \text{{cm³}}", answer_value=value, data={})
        r, h = rng.randint(1, 10), rng.randint(2, 15)
        if level == 2:
            coef = Fraction(r * r * h, 3)
            text = rf"A cone has radius \({r}\) cm and perpendicular height \({h}\) cm. Work out its volume. Give your answer in terms of \(\pi\)."
        else:
            coef = Fraction(4 * r**3, 3)
            text = rf"A sphere has radius \({r}\) cm. Work out its volume. Give your answer in terms of \(\pi\)."
        ans, value = _pi_answer(coef, "cm³", True)
        return Draft(instruction=text, prompt="", answer=ans, answer_value=value, data={"r": r})


# --------------------------------------------------------------------------
# Pythagoras and trigonometry
# --------------------------------------------------------------------------

TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)]


def _sqrt(n: int | Decimal) -> Decimal:
    return Decimal(n).sqrt()


@register
class PythagorasHypotenuse(Generator):
    id = "geometry.pythagoras.hypotenuse"
    title = "Pythagoras: finding the hypotenuse"
    strand = STRAND
    topic = "Pythagoras and trigonometry"
    levels = {1: "Whole-number answers (Pythagorean triples)", 2: "Answers to 1 decimal place", 3: "Exact answers in surd form"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            a, b, c = rng.choice(TRIPLES)
            k = rng.randint(1, 4) if c * 4 <= 100 else 1
            a, b = a * k, b * k
        else:
            a, b = rng.randint(2, 15), rng.randint(2, 15)
            if math.isqrt(a * a + b * b) ** 2 == a * a + b * b:
                b += 1
        sq = a * a + b * b
        if level == 1:
            value, ans = math.isqrt(sq), unit_ans(math.isqrt(sq), "cm")
        elif level == 2:
            value = round_dp(_sqrt(sq), 1)
            ans = unit_ans(value, "cm")
        else:
            from ..number.surds import simplify_root, surd_sum

            k, m = simplify_root(sq)
            value, ans = (k, m), rf"{surd_sum(0, k, m)}\ \text{{cm}}"
        how = {1: "", 2: " Give your answer to 1 decimal place.", 3: " Give your answer as a surd in its simplest form."}[level]
        text = rf"A right-angled triangle has shorter sides \({a}\) cm and \({b}\) cm. Work out the length of the hypotenuse.{how}"
        return Draft(instruction=text, prompt="", answer=ans, answer_value=value, data={"a": a, "b": b})


@register
class PythagorasShorterSide(Generator):
    id = "geometry.pythagoras.shorter_side"
    title = "Pythagoras: finding a shorter side"
    strand = STRAND
    topic = "Pythagoras and trigonometry"
    levels = {1: "Whole-number answers (Pythagorean triples)", 2: "Answers to 1 decimal place"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            a, b, c = rng.choice(TRIPLES)
            k = rng.randint(1, 3)
            a, b, c = a * k, b * k, c * k
            value, ans = a, unit_ans(a, "cm")
        else:
            c = rng.randint(6, 25)
            b = rng.randint(2, c - 1)
            sq = c * c - b * b
            if math.isqrt(sq) ** 2 == sq:
                b = b - 1 if b > 2 else b + 1
                sq = c * c - b * b
            value = round_dp(_sqrt(sq), 1)
            ans = unit_ans(value, "cm")
        how = "" if level == 1 else " Give your answer to 1 decimal place."
        text = rf"A right-angled triangle has hypotenuse \({c}\) cm and one shorter side \({b}\) cm. Work out the length of the other shorter side.{how}"
        return Draft(instruction=text, prompt="", answer=ans, answer_value=value, data={"b": b, "c": c})


@register
class DistanceBetweenPoints(Generator):
    id = "geometry.pythagoras.distance_between_points"
    title = "Distance between two points"
    strand = STRAND
    topic = "Pythagoras and trigonometry"
    levels = {1: "Whole-number answers", 2: "Answers to 1 decimal place"}

    def build(self, level: int, rng: random.Random) -> Draft:
        x1, y1 = rng.randint(-8, 8), rng.randint(-8, 8)
        if level == 1:
            a, b, _ = rng.choice(TRIPLES[:3])
        else:
            a, b = rng.randint(1, 9), rng.randint(1, 9)
            if math.isqrt(a * a + b * b) ** 2 == a * a + b * b:
                b += 1
        dx, dy = a * rng.choice([1, -1]), b * rng.choice([1, -1])
        if rng.random() < 0.5:
            dx, dy = dy, dx
        sq = a * a + b * b
        value = math.isqrt(sq) if level == 1 else round_dp(_sqrt(sq), 1)
        how = "" if level == 1 else " Give your answer to 1 decimal place."
        text = rf"Work out the distance between \(({x1}, {y1})\) and \(({x1 + dx}, {y1 + dy})\).{how}"
        return Draft(instruction=text, prompt="", answer=num(value), answer_value=value, data={})


def _sin(deg_: Decimal) -> Decimal:
    """sin of an angle in degrees, by Taylor series at 60-digit precision."""
    x = deg_ * PI / 180
    term, total, n = x, x, 1
    while abs(term) > Decimal("1e-55"):
        term = -term * x * x / ((2 * n) * (2 * n + 1))
        total += term
        n += 1
    return total


def _cos(deg_: Decimal) -> Decimal:
    return _sin(90 - deg_)


def _tan(deg_: Decimal) -> Decimal:
    return _sin(deg_) / _cos(deg_)


def _inverse(func, target: Decimal) -> Decimal:
    """Angle in (0, 90) degrees with func(angle) = target, by bisection.
    sin and tan increase on (0, 90); cos decreases."""
    lo, hi = Decimal(0), Decimal(90)
    increasing = func(Decimal(30)) < func(Decimal(60))
    for _ in range(200):
        mid = (lo + hi) / 2
        if (func(mid) < target) == increasing:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


TRIG = {"sin": (_sin, "opposite", "hypotenuse"), "cos": (_cos, "adjacent", "hypotenuse"), "tan": (_tan, "opposite", "adjacent")}


@register
class TrigFindSide(Generator):
    id = "geometry.trigonometry.find_side"
    title = "Trigonometry: finding a side"
    strand = STRAND
    topic = "Pythagoras and trigonometry"
    levels = {
        1: "The unknown side is on top of the fraction (multiply)",
        2: "The unknown side is on the bottom of the fraction (divide)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        ratio = rng.choice(list(TRIG))
        func, top, bottom = TRIG[ratio]
        angle = Decimal(rng.randint(10, 80))
        known = Decimal(rng.randint(3, 30))
        if level == 1:
            given, find = bottom, top
            exact = known * func(angle)
        else:
            given, find = top, bottom
            exact = known / func(angle)
        value = round_dp(exact, 1)
        text = (
            rf"In a right-angled triangle, one angle is \({deg(angle)}\). The side {given} to this angle is \({num(known)}\) cm. "
            rf"Work out the length of the {find} side. Give your answer to 1 decimal place."
        )
        text = text.replace("side hypotenuse to this angle", "hypotenuse").replace("the hypotenuse side", "the hypotenuse")
        return Draft(instruction=text, prompt="", answer=unit_ans(value, "cm"), answer_value=value, data={"ratio": ratio, "angle": int(angle), "known": int(known)})


@register
class TrigFindAngle(Generator):
    id = "geometry.trigonometry.find_angle"
    title = "Trigonometry: finding an angle"
    strand = STRAND
    topic = "Pythagoras and trigonometry"
    levels = {1: "Answers to 1 decimal place"}

    def build(self, level: int, rng: random.Random) -> Draft:
        ratio = rng.choice(list(TRIG))
        func, top, bottom = TRIG[ratio]
        if bottom == "hypotenuse":
            b = rng.randint(5, 30)
            a = rng.randint(1, b - 1)
        else:
            a, b = rng.randint(1, 30), rng.randint(1, 30)
            if a == b:
                b += 1
        angle = round_dp(_inverse(func, Decimal(a) / Decimal(b)), 1)
        text = (
            rf"In a right-angled triangle, the side {top} to the angle \(\theta\) is \({a}\) cm and the {bottom} side is \({b}\) cm. "
            r"Work out \(\theta\). Give your answer to 1 decimal place."
        ).replace("the hypotenuse side", "the hypotenuse")
        return Draft(instruction=text, prompt="", answer=deg(angle), answer_value=angle, data={"ratio": ratio, "a": a, "b": b})


@register
class ExactTrigValues(Generator):
    id = "geometry.trigonometry.exact_values"
    title = "Exact trigonometric values"
    strand = STRAND
    topic = "Pythagoras and trigonometry"
    levels = {1: "sin, cos and tan of 0°, 30°, 45°, 60° and 90°"}
    VALUES = {
        ("sin", 0): "0", ("sin", 30): r"\frac{1}{2}", ("sin", 45): r"\frac{\sqrt{2}}{2}", ("sin", 60): r"\frac{\sqrt{3}}{2}", ("sin", 90): "1",
        ("cos", 0): "1", ("cos", 30): r"\frac{\sqrt{3}}{2}", ("cos", 45): r"\frac{\sqrt{2}}{2}", ("cos", 60): r"\frac{1}{2}", ("cos", 90): "0",
        ("tan", 0): "0", ("tan", 30): r"\frac{\sqrt{3}}{3}", ("tan", 45): "1", ("tan", 60): r"\sqrt{3}",
    }  # fmt: skip

    def build(self, level: int, rng: random.Random) -> Draft:
        func, angle = rng.choice(sorted(self.VALUES))
        return Draft(
            instruction="Write down the exact value.",
            prompt=rf"\{func} {deg(angle)}",
            answer=self.VALUES[(func, angle)],
            answer_value=(func, angle),
            data={},
        )


# --------------------------------------------------------------------------
# Units and vectors
# --------------------------------------------------------------------------

METRIC = {
    "length": [("mm", 1), ("cm", 10), ("m", 1000), ("km", 1_000_000)],
    "mass": [("mg", 1), ("g", 1000), ("kg", 1_000_000)],
    "capacity": [("ml", 1), ("l", 1000)],
}


@register
class MetricConversion(Generator):
    id = "geometry.units.metric_conversion"
    title = "Converting metric units"
    strand = STRAND
    topic = "Units and measures"
    levels = {
        1: "Whole numbers, to a smaller unit",
        2: "Decimals, either direction",
        3: "Area and volume units (cm² to m², cm³ to m³)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 3:
            power = rng.choice([2, 3])
            small, big, factor = rng.choice([("cm", "m", 100), ("mm", "cm", 10)])
            f = factor**power
            sup = "²" if power == 2 else "³"
            if rng.random() < 0.5:
                x = Decimal(rng.randint(1, 50))
                value = x * f
                frm, to = big + sup, small + sup
            else:
                value = Decimal(rng.randint(1, 50))
                x = value * f
                frm, to = small + sup, big + sup
            text = rf"Convert \({num(x)}\) {frm} into {to}."
            return Draft(instruction=text, prompt="", answer=unit_ans(value, to), answer_value=value, data={})
        kind = rng.choice(list(METRIC))
        units = METRIC[kind]
        i, j = sorted(rng.sample(range(len(units)), 2))
        (small, fs), (big, fb) = units[i], units[j]
        factor = Decimal(fb // fs)
        if level == 1:
            x = Decimal(rng.randint(1, 50))
            frm, to, value = big, small, x * factor
        else:
            x = strip(Decimal(rng.randint(1, 9999)) / 100)
            if rng.random() < 0.5:
                frm, to, value = big, small, x * factor
            else:
                frm, to, value = small, big, x / factor
        return Draft(
            instruction=rf"Convert \({num(x)}\) {frm} into {to}.",
            prompt="",
            answer=unit_ans(strip(value), to),
            answer_value=strip(value),
            data={"from": frm, "to": to},
        )


def _vec(x: int, y: int) -> str:
    return rf"\begin{{pmatrix}} {x} \\ {y} \end{{pmatrix}}"


@register
class ColumnVectors(Generator):
    id = "geometry.vectors.column_vectors"
    title = "Calculating with column vectors"
    strand = STRAND
    topic = "Vectors"
    levels = {1: "Adding and subtracting", 2: "Multiplying by a number", 3: "Combinations, e.g. 2a - 3b"}

    def build(self, level: int, rng: random.Random) -> Draft:
        a = (rng.randint(-9, 9), rng.randint(-9, 9))
        b = (rng.randint(-9, 9), rng.randint(-9, 9))
        if level == 1:
            op = rng.choice("+-")
            s = 1 if op == "+" else -1
            res = (a[0] + s * b[0], a[1] + s * b[1])
            prompt = f"{_vec(*a)} {op} {_vec(*b)}"
        elif level == 2:
            k = rng.choice([-3, -2, 2, 3, 4, 5])
            res = (k * a[0], k * a[1])
            prompt = f"{k}{_vec(*a)}"
        else:
            k, m = rng.randint(2, 4), rng.choice([-3, -2, 2, 3])
            res = (k * a[0] + m * b[0], k * a[1] + m * b[1])
            prompt = rf"{k}{_vec(*a)} {'+' if m > 0 else '-'} {abs(m)}{_vec(*b)}"
        return Draft(instruction="Work out", prompt=prompt, answer=_vec(*res), answer_value=res, data={"a": a, "b": b})
