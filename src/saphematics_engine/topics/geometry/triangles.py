"""Sine rule, cosine rule, area of a triangle (1/2 ab sin C) and similar
triangles (Years 10 to 11). Diagram questions.

The triangle is drawn from the question's own sides and angles (worked out in
full for the picture), so it is to scale: a test measures every labelled side
and angle. Answers are still computed exactly with 60-digit Decimals.
"""

from __future__ import annotations

import math
import random
from decimal import Decimal
from fractions import Fraction

from ...core import Draft, Generator, Question
from ...diagrams import labels as L
from ...diagrams.scene import Diagram, FigureBuilder, Part
from ...fmt import num, round_dp
from ...registry import register
from .measures import _cos, _inverse, _sin, deg, unit_ans

STRAND = "Geometry and measures"
DP1 = " Give your answer to 1 decimal place."


def _acos(t: Decimal) -> Decimal:
    """Inverse cosine in degrees, 0 to 180, at 60 digits."""
    if t >= 0:
        return 90 - _inverse(_sin, t)
    return 90 + _inverse(_sin, -t)


def _side(rng: random.Random, level_decimal: bool, lo: int = 4, hi: int = 20) -> Decimal:
    if level_decimal:
        return Decimal(rng.randint(lo * 10, hi * 10) + rng.choice([1, 3, 7, 9])) / 10
    return Decimal(rng.randint(lo, hi))


def triangle_from(A: float, b: float, c: float):
    """Vertices for a triangle with angle A between sides b (AC) and c (AB)."""
    t = math.radians(A)
    return (0.0, 0.0), (c, 0.0), (b * math.cos(t), b * math.sin(t))


def _draw_triangle(q: Question, A: float, b: float, c: float, sides: dict, angles: dict, parts) -> Diagram:
    """``sides`` maps 'a'/'b'/'c' and ``angles`` maps 'A'/'B'/'C' to
    (label, part, exact value) for the ones to mark."""
    rng = random.Random(q.seed)
    f = FigureBuilder(turn=rng.choice([0, 15, 30, 60, 90, 120, 150, 180, 210, 300]), mirror=rng.random() < 0.5)
    pa, pb, pc = triangle_from(A, b, c)
    f.point("A", *pa, label="A")
    f.point("B", *pb, label="B")
    f.point("C", *pc, label="C")
    ends = {"a": ("B", "C"), "b": ("C", "A"), "c": ("A", "B")}
    for name, (x, y) in ends.items():
        kw = {}
        if name in sides:
            label, part, value = sides[name]
            kw = {"label": label, "part": part, "length": float(value)}
        f.segment(x, y, **kw)
    others = {"A": ("B", "C"), "B": ("C", "A"), "C": ("A", "B")}
    for v, (label, part, value) in angles.items():
        x, y = others[v]
        f.angle(x, v, y, label=label, part=part, degrees=float(value))
    return Diagram((f.scene(rotatable=True),), tuple(parts))


class _Trig(Generator):
    strand = STRAND
    topic = "Sine and cosine rules"
    has_diagram = True


@register
class SineRuleSide(_Trig):
    id = "geometry.sine_cosine.sine_rule_side"
    title = "Sine rule: finding a side"
    levels = {1: "Whole-number side and angles", 2: "Side given to 1 decimal place"}

    def build(self, level: int, rng: random.Random) -> Draft:
        A = rng.randint(30, 100)
        B = rng.randint(25, min(100, 155 - A))
        a = _side(rng, level == 2)
        exact = a * _sin(Decimal(B)) / _sin(Decimal(A))
        value = round_dp(exact, 1)
        text = "Work out the length of the side marked \\(x\\)." + DP1
        return Draft(instruction=text, prompt="", answer=unit_ans(value, "cm"), answer_value=value, data={"A": A, "B": B, "a": str(a)})

    def draw(self, q: Question) -> Diagram:
        A, B, a = q.data["A"], q.data["B"], float(q.data["a"])
        C = 180 - A - B
        k = a / math.sin(math.radians(A))
        b, c = k * math.sin(math.radians(B)), k * math.sin(math.radians(C))
        parts = [Part("x", "x", L.length(q.answer_value), q.answer, b)]
        return _draw_triangle(
            q, A, b, c,
            {"a": (L.length(q.data["a"]), "", a), "b": ("", "x", b)},
            {"A": (L.degrees(A), "", A), "B": (L.degrees(B), "", B)},
            parts,
        )


@register
class SineRuleAngle(_Trig):
    id = "geometry.sine_cosine.sine_rule_angle"
    title = "Sine rule: finding an angle"
    levels = {1: "Whole-number sides and angle", 2: "Sides given to 1 decimal place"}

    def build(self, level: int, rng: random.Random) -> Draft:
        A = rng.randint(40, 120)
        a = _side(rng, level == 2, 8, 20)
        # b is shorter than a, so the angle B is smaller than A: one answer, acute.
        b = (a * Decimal(rng.randint(45, 85)) / 100).quantize(Decimal(1) if level == 1 else Decimal("0.1"))
        exact = _inverse(_sin, b * _sin(Decimal(A)) / a)
        value = round_dp(exact, 1)
        text = "Work out the size of the angle marked \\(x\\)." + DP1
        return Draft(instruction=text, prompt="", answer=deg(value), answer_value=value, data={"A": A, "a": str(a), "b": str(b)})

    def draw(self, q: Question) -> Diagram:
        A, a, b = q.data["A"], float(q.data["a"]), float(q.data["b"])
        B = math.degrees(math.asin(b * math.sin(math.radians(A)) / a))
        C = 180 - A - B
        c = a * math.sin(math.radians(C)) / math.sin(math.radians(A))
        parts = [Part("x", "x", L.degrees(q.answer_value), q.answer, B)]
        return _draw_triangle(
            q, A, b, c,
            {"a": (L.length(q.data["a"]), "", a), "b": (L.length(q.data["b"]), "", b)},
            {"A": (L.degrees(A), "", A), "B": ("", "x", B)},
            parts,
        )


@register
class CosineRuleSide(_Trig):
    id = "geometry.sine_cosine.cosine_rule_side"
    title = "Cosine rule: finding a side"
    levels = {1: "Acute angle, whole-number sides", 2: "Obtuse angle", 3: "Sides given to 1 decimal place"}

    def build(self, level: int, rng: random.Random) -> Draft:
        A = rng.randint(30, 85) if level != 2 else rng.randint(95, 150)
        b, c = _side(rng, level == 3, 4, 15), _side(rng, level == 3, 4, 15)
        sq = b * b + c * c - 2 * b * c * _cos(Decimal(A))
        value = round_dp(sq.sqrt(), 1)
        text = "Work out the length of the side marked \\(x\\)." + DP1
        return Draft(instruction=text, prompt="", answer=unit_ans(value, "cm"), answer_value=value, data={"A": A, "b": str(b), "c": str(c)})

    def draw(self, q: Question) -> Diagram:
        A, b, c = q.data["A"], float(q.data["b"]), float(q.data["c"])
        a = math.sqrt(b * b + c * c - 2 * b * c * math.cos(math.radians(A)))
        parts = [Part("x", "x", L.length(q.answer_value), q.answer, a)]
        return _draw_triangle(
            q, A, b, c,
            {"a": ("", "x", a), "b": (L.length(q.data["b"]), "", b), "c": (L.length(q.data["c"]), "", c)},
            {"A": (L.degrees(A), "", A)},
            parts,
        )


@register
class CosineRuleAngle(_Trig):
    id = "geometry.sine_cosine.cosine_rule_angle"
    title = "Cosine rule: finding an angle"
    levels = {1: "Acute angle", 2: "Obtuse angle"}

    def build(self, level: int, rng: random.Random) -> Draft:
        b, c = rng.randint(4, 15), rng.randint(4, 15)
        if level == 1:
            a = rng.randint(abs(b - c) + 1, math.isqrt(b * b + c * c - 1))
        else:
            a = rng.randint(math.isqrt(b * b + c * c) + 1, b + c - 1)
        cos_a = Fraction(b * b + c * c - a * a, 2 * b * c)
        exact = _acos(Decimal(cos_a.numerator) / Decimal(cos_a.denominator))
        value = round_dp(exact, 1)
        text = "Work out the size of the angle marked \\(x\\)." + DP1
        return Draft(instruction=text, prompt="", answer=deg(value), answer_value=value, data={"a": a, "b": b, "c": c})

    def draw(self, q: Question) -> Diagram:
        a, b, c = q.data["a"], q.data["b"], q.data["c"]
        A = math.degrees(math.acos((b * b + c * c - a * a) / (2 * b * c)))
        parts = [Part("x", "x", L.degrees(q.answer_value), q.answer, A)]
        return _draw_triangle(
            q, A, b, c,
            {"a": (L.length(a), "", a), "b": (L.length(b), "", b), "c": (L.length(c), "", c)},
            {"A": ("", "x", A)},
            parts,
        )


@register
class AreaHalfAbSinC(_Trig):
    id = "geometry.sine_cosine.area_sine"
    title = "Area of a triangle: ½ab sin C"
    levels = {1: "Whole-number sides and angle", 2: "Sides given to 1 decimal place"}

    def build(self, level: int, rng: random.Random) -> Draft:
        C = rng.choice([n for n in range(25, 156) if n != 90])
        a, b = _side(rng, level == 2, 4, 15), _side(rng, level == 2, 4, 15)
        value = round_dp(a * b * _sin(Decimal(C)) / 2, 1)
        text = "Work out the area of the triangle." + DP1
        return Draft(instruction=text, prompt="", answer=unit_ans(value, "cm²").replace("cm²", "cm}^2\\text{"), answer_value=value, data={"C": C, "a": str(a), "b": str(b)})

    def draw(self, q: Question) -> Diagram:
        C, a, b = q.data["C"], float(q.data["a"]), float(q.data["b"])
        # Draw with the given angle at vertex C: reuse the A-based layout with
        # renamed roles, so the angle sits between the two given sides.
        f_angle, f_b, f_c = C, b, a
        parts = [Part("area", "", f"{L.number(q.answer_value)} cm²", q.answer, None)]
        return _draw_triangle(
            q, f_angle, f_b, f_c,
            {"b": (L.length(q.data["b"]), "", b), "c": (L.length(q.data["a"]), "", a)},
            {"A": (L.degrees(C), "", C)},
            parts,
        )


# --------------------------------------------------------------------------
# Similar triangles
# --------------------------------------------------------------------------


@register
class SimilarTriangles(Generator):
    id = "geometry.similarity.missing_sides"
    title = "Similar triangles: missing sides"
    strand = STRAND
    topic = "Congruence and similarity"
    has_diagram = True
    levels = {
        1: "Whole-number scale factor",
        2: "Decimal scale factor (1.5, 2.5...)",
        3: "Second triangle is reflected: match sides by their angles",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        p = rng.randint(3, 9)
        q_ = rng.randint(3, 9)
        r = rng.randint(abs(p - q_) + 1, p + q_ - 1)
        k = Fraction(rng.choice([2, 3])) if level == 1 else Fraction(rng.choice([3, 5, 7]), 2) if level == 2 else Fraction(rng.choice([3, 4, 5]), 2)
        x = k * q_  # missing side on the larger triangle
        y = Fraction(r)  # missing side on the smaller triangle (big side k r is given)
        text = (
            "Triangles \\(ABC\\) and \\(DEF\\) are similar. Equal angles are marked the same. "
            "Work out the lengths of the sides marked \\(x\\) and \\(y\\)."
        )
        xs, ys = _cm(x), _cm(y)
        answer = rf"x = {xs},\quad y = {ys}"
        return Draft(instruction=text, prompt="", answer=answer, answer_value=(x, y), data={"p": p, "q": q_, "r": r, "k": str(k)})

    def draw(self, q: Question) -> Diagram:
        p, q_, r, k = q.data["p"], q.data["q"], q.data["r"], Fraction(q.data["k"])
        kf = float(k)
        # Small triangle: AB = r (base), BC = p, CA = q.
        A = math.degrees(math.acos((q_ * q_ + r * r - p * p) / (2 * q_ * r)))
        (ax, ay), (bx, by), (cx, cy) = triangle_from(A, q_, r)
        def triangle(names, scale, mirror, sides, size):
            f = FigureBuilder(mirror=mirror)
            for n, (x, y) in zip(names, ((ax, ay), (bx, by), (cx, cy))):
                f.point(n, x * scale, y * scale, label=n)
            n1, n2, n3 = names
            for (u, w), kw in zip(((n2, n3), (n3, n1), (n1, n2)), sides):
                f.segment(u, w, **kw)
            f.angle(n2, n1, n3, label="•")
            f.angle(n1, n2, n3, label="••")
            return f.scene(rotatable=True, size=size)

        def side(value, part=""):
            return {"part": part, "length": float(value)} if part else {"label": L.length(value), "length": float(value)}

        small = triangle("ABC", 1.0, False, (side(p), side(q_), side(r, "y")), 0.55 + 0.45 / kf)
        large = triangle("DEF", kf, q.level == 3, (side(k * p), side(k * q_, "x"), side(k * r)), 1.0)
        parts = (
            Part("x", "x", L.length(k * q_), "x = " + _cm(k * q_), float(k * q_)),
            Part("y", "y", L.length(r), "y = " + _cm(Fraction(r)), float(r)),
        )
        return Diagram((small, large), parts)


def _cm(v: Fraction) -> str:
    from ...fmt import dec

    return rf"{num(dec(v))}\ \text{{cm}}"
