"""Independent checks for Geometry and measures.

pi, square roots and trig values are recomputed with SymPy at 80 digits, a
different route from the engine's Decimal code.
"""

from __future__ import annotations

import math
import re
from decimal import Decimal
from fractions import Fraction

import sympy as sp

from check_registry import check, ints, maths, numbers
from latex_check import school_round, to_sympy


def _val(text: str) -> Fraction:
    """First number in an answer like '42.5\\ \\text{cm²}'."""
    return Fraction(numbers(text)[0])


def _angles(text: str) -> list[int]:
    return [int(a) for a in re.findall(r"(\d+)\^\{\\circ\}", text)]


TOTALS = {
    "geometry.angles.straight_line": 180,
    "geometry.angles.around_point": 360,
    "geometry.angles.triangle": 180,
    "geometry.angles.quadrilateral": 360,
}


def _angle_fact(q):
    total = TOTALS[q.generator_id]
    if q.level == 3:
        x = sp.Symbol("x")
        exprs = re.findall(r"\(\(([^()]+)\)\^\{\\circ\}\\\)", q.instruction)
        others = [int(a) for seg in maths(q.instruction) if "x" not in seg for a in re.findall(r"(\d+)\^", seg)]
        sol = sp.solve(sp.Eq(sum(to_sympy(e) for e in exprs) + sum(others), total), x)
        assert sol == [int(q.answer.split(" = ")[1])]
        assert all(to_sympy(e).subs(x, sol[0]) > 0 for e in exprs), "every angle is positive"
        return
    if q.generator_id == "geometry.angles.triangle" and q.level == 2:
        given = _angles(q.instruction)[0]
        if "between its two equal sides" in q.instruction:
            assert 2 * _angles(q.answer)[0] + given == 180
        else:
            assert 2 * given + _angles(q.answer)[0] == 180
        return
    known = _angles(q.instruction)
    missing = _angles(q.answer)[0]
    assert sum(known) + missing == total and missing > 0


for _id in TOTALS:
    check(_id)(_angle_fact)


@check("geometry.polygons.interior_sum")
def _(q):
    if q.level < 3:
        n = ints(q.instruction)[0]
        assert _angles(q.answer)[0] == (n - 2) * 180
    else:
        total = _angles(q.instruction)[0]
        assert (int(q.answer) - 2) * 180 == total


@check("geometry.polygons.regular_angles")
def _(q):
    if q.level < 3:
        sides = ints(q.instruction)[0]
        ext = Fraction(360, sides)
        expected = ext if "exterior" in q.instruction else 180 - ext
        assert _angles(q.answer)[0] == expected
    else:
        angle = _angles(q.instruction)[0]
        ext = angle if "exterior" in q.instruction else 180 - angle
        assert Fraction(360, ext) == int(q.answer)


def _dims(text: str) -> dict[str, Fraction]:
    return {name.strip(): Fraction(Decimal(v)) for name, v in re.findall(r"([a-z ]+) \\\(([\d.]+)\\\) (?:cm|mm|m)\b", text)}


FORMULAS = {
    "geometry.area.rectangle": (("length", "width"), lambda d: d[0] * d[1]),
    "geometry.perimeter.rectangle": (("length", "width"), lambda d: 2 * (d[0] + d[1])),
    "geometry.area.triangle": (("base", "perpendicular height"), lambda d: d[0] * d[1] / 2),
    "geometry.area.parallelogram": (("base", "perpendicular height"), lambda d: d[0] * d[1]),
    "geometry.volume.cuboid": (("length", "width", "height"), lambda d: d[0] * d[1] * d[2]),
    "geometry.surface_area.cuboid": (("length", "width", "height"), lambda d: 2 * (d[0] * d[1] + d[1] * d[2] + d[0] * d[2])),
}


def _shape(q):
    names, f = FORMULAS[q.generator_id]
    found = {}
    for nm in names:
        m = re.search(rf"(?<!perpendicular ){nm} \\\(([\d.]+)\\\)", q.instruction)
        if m:
            found[nm] = Fraction(Decimal(m.group(1)))
    answer = _val(q.answer)
    if q.level < 3:
        assert f([found[nm] for nm in names]) == answer
    else:
        total = Fraction(Decimal(maths(q.instruction)[0]))
        hidden = [nm for nm in names if nm not in found]
        assert len(hidden) == 1
        found[hidden[0]] = answer
        assert f([found[nm] for nm in names]) == total


for _id in FORMULAS:
    check(_id)(_shape)


@check("geometry.area.trapezium")
def _(q):
    vals = [Fraction(Decimal(m)) for m in maths(q.instruction)]
    if q.level < 3:
        a, b, h = vals
        assert (a + b) * h / 2 == _val(q.answer)
    else:
        a, b, area = vals
        assert (a + b) * _val(q.answer) / 2 == area


@check("geometry.volume.prism")
def _(q):
    vals = [Fraction(Decimal(m)) for m in maths(q.instruction)]
    if q.level == 1:
        area, length = vals
    else:
        length, b, h = vals
        area = b * h / 2
    assert area * length == _val(q.answer)


def _pi_value(answer: str) -> sp.Expr:
    """'16\\pi\\ \\text{cm}' -> 16*pi; '50.3\\ \\text{cm}' -> 50.3 (as Rational)."""
    body = answer.split(r"\ ")[0]
    return to_sympy(body)


def _check_pi(q, exact_value: sp.Expr, exact: bool):
    got = _pi_value(q.answer)
    if exact:
        assert sp.simplify(got - exact_value) == 0
    else:
        assert got == sp.Rational(school_round(exact_value, 1).numerator, school_round(exact_value, 1).denominator)


@check("geometry.circles.circumference")
def _(q):
    r = Fraction(ints(maths(q.instruction)[0])[0], 2 if "diameter" in q.instruction else 1)
    _check_pi(q, 2 * sp.pi * sp.Rational(r.numerator, r.denominator), q.level == 1)


@check("geometry.circles.area")
def _(q):
    if q.level == 3:
        area = to_sympy(maths(q.instruction)[0])
        r = _val(q.answer)
        assert sp.pi * sp.Rational(r.numerator, r.denominator) ** 2 == area
        return
    r = Fraction(ints(maths(q.instruction)[0])[0], 2 if "diameter" in q.instruction else 1)
    _check_pi(q, sp.pi * sp.Rational(r.numerator, r.denominator) ** 2, q.level == 1)


@check("geometry.circles.arc_sector")
def _(q):
    r = ints(maths(q.instruction)[0])[0]
    angle = _angles(q.instruction)[0]
    full = 2 * sp.pi * r if "arc length" in q.instruction else sp.pi * r * r
    _check_pi(q, full * sp.Rational(angle, 360), "terms of" in q.instruction)


@check("geometry.volume.cylinder")
def _(q):
    r, h = (ints(m)[0] for m in maths(q.instruction)[:2])
    _check_pi(q, sp.pi * r * r * h, q.level == 1)


@check("geometry.volume.sphere_cone")
def _(q):
    vals = [ints(m)[0] for m in maths(q.instruction) if re.fullmatch(r"\d+", m)]
    if q.level == 1:
        side, h = vals
        assert sp.Rational(side * side * h, 3) == to_sympy(q.answer.split(r"\ ")[0])
    elif q.level == 2:
        r, h = vals
        _check_pi(q, sp.pi * r * r * h / 3, True)
    else:
        (r,) = vals
        _check_pi(q, sp.Rational(4, 3) * sp.pi * r**3, True)


def _sides(q) -> list[int]:
    return [ints(m)[0] for m in maths(q.instruction) if re.fullmatch(r"-?\d+", m)]


@check("geometry.pythagoras.hypotenuse")
def _(q):
    a, b = _sides(q)
    exact = sp.sqrt(a * a + b * b)
    if q.level == 1:
        assert exact.is_integer and exact == _val(q.answer)
    elif q.level == 2:
        assert not exact.is_integer
        r = school_round(exact, 1)
        assert _val(q.answer) == r
    else:
        assert sp.simplify(to_sympy(q.answer.split(r"\ ")[0]) - exact) == 0


@check("geometry.pythagoras.shorter_side")
def _(q):
    c, b = _sides(q)
    exact = sp.sqrt(c * c - b * b)
    if q.level == 1:
        assert exact.is_integer and exact == _val(q.answer)
    else:
        assert not exact.is_integer and _val(q.answer) == school_round(exact, 1)


@check("geometry.pythagoras.distance_between_points")
def _(q):
    x1, y1, x2, y2 = (v for m in maths(q.instruction) for v in ints(m))
    exact = sp.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    if q.level == 1:
        assert exact.is_integer and exact == int(q.answer)
    else:
        assert _val(q.answer) == school_round(exact, 1)


TRIG_FN = {"sin": sp.sin, "cos": sp.cos, "tan": sp.tan}


@check("geometry.trigonometry.find_side")
def _(q):
    angle = sp.rad(_angles(q.instruction)[0])
    known = Fraction(numbers(maths(q.instruction)[1])[0])
    ratio = q.data["ratio"]
    value = TRIG_FN[ratio](angle)
    exact = known * value if q.level == 1 else known / value
    assert _val(q.answer) == school_round(exact, 1)
    # the wording names the right sides for this ratio
    pair = {"sin": ("opposite", "hypotenuse"), "cos": ("adjacent", "hypotenuse"), "tan": ("opposite", "adjacent")}[ratio]
    assert all(word in q.instruction for word in pair)


@check("geometry.trigonometry.find_angle")
def _(q):
    a, b = _sides(q)
    inverse = {"sin": sp.asin, "cos": sp.acos, "tan": sp.atan}[q.data["ratio"]]
    exact = inverse(sp.Rational(a, b)) * 180 / sp.pi
    assert _val(q.answer) == school_round(exact, 1)


@check("geometry.trigonometry.exact_values")
def _(q):
    fn, angle = re.fullmatch(r"\\(\w+) (\d+)\^\{\\circ\}", q.prompt).groups()
    assert sp.simplify(TRIG_FN[fn](sp.rad(int(angle))) - to_sympy(q.answer)) == 0


UNITS = {"mm": 1, "cm": 10, "m": 1000, "km": 1_000_000, "mg": 1, "g": 1000, "kg": 1_000_000, "ml": 1, "l": 1000}


@check("geometry.units.metric_conversion")
def _(q):
    m = re.search(r"\\\(([\d.{},]+)\\\) ([a-z]+)(²|³)? into ([a-z]+)(²|³)?", q.instruction)
    value, frm, power, to = Fraction(Decimal(m.group(1).replace("{,}", ""))), m.group(2), m.group(3), m.group(4)
    k = {None: 1, "²": 2, "³": 3}[power]
    factor = Fraction(UNITS[frm], UNITS[to]) ** k
    assert _val(q.answer) == value * factor
    assert (k > 1) == (q.level == 3)


@check("geometry.vectors.column_vectors")
def _(q):
    def vec(m):
        return sp.Matrix([int(m[0]), int(m[1])])

    text = q.prompt
    pieces = re.findall(r"(-?\d*)\\begin\{pmatrix\} (-?\d+) \\\\ (-?\d+) \\end\{pmatrix\}", text)
    ops = re.findall(r"\\end\{pmatrix\} ([+-]) ", text)
    total = sp.Matrix([0, 0])
    for i, (k, a, b) in enumerate(pieces):
        scale = int(k) if k not in ("", "-") else (-1 if k == "-" else 1)
        sign = 1 if i == 0 or ops[i - 1] == "+" else -1
        total += sign * scale * vec((a, b))
    ans = re.search(r"\\begin\{pmatrix\} (-?\d+) \\\\ (-?\d+)", q.answer).groups()
    assert total == vec(ans)


__all__ = ["math"]
