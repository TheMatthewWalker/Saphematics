"""Independent checks for the diagram question types.

On these questions much of the information is in the picture, so each check
reads the *diagram* (labels, plotted points, chart values) as a pupil would,
measures it where it is drawn to scale, and works the answer out a different
way: SymPy for algebra and trigonometry, brute-force counting for
probability, Python's ``statistics`` module and NumPy for statistics, matrix
transformations for coordinates. It also checks the figure obeys the theorem
it illustrates (points on the circle, tangent at right angles to the radius,
lines really parallel, and so on).
"""

from __future__ import annotations

import itertools
import math
import re
import statistics
from decimal import Decimal
from fractions import Fraction

import numpy as np
import sympy as sp

from check_registry import check, maths
from latex_check import parse_number, school_round, to_sympy
from saphematics_engine import get_generator
from saphematics_engine.diagrams.scene import Angle, Circle, Curve, Point, Polygon, Segment, Table, Text, measure_angle

X = sp.Symbol("x")
TOL = 1e-6


def diagram(q):
    return get_generator(q.generator_id).draw(q)


def figure(q, i=0):
    return diagram(q).scenes[i]


def plain_number(text: str) -> Fraction:
    """'12.5 cm', '64°', '−3', '5/8' -> Fraction."""
    t = text.replace("−", "-").replace("°", "").replace("cm", "").strip()
    if "/" in t:
        a, b = t.split("/")
        return Fraction(int(a), int(b))
    return Fraction(Decimal(t))


def expr(label: str) -> sp.Expr:
    """'(3x − 12)°' -> 3*x - 12."""
    t = label.replace("−", "-").replace("°", "").strip()
    return sp.sympify(re.sub(r"(\d)x", r"\1*x", t))


def deg_answer(q) -> Fraction:
    return Fraction(Decimal(re.match(r"-?[\d.]+", q.answer).group()))


def angles(scene):
    pts = scene.points()
    return [(a, measure_angle(pts[a.a], pts[a.vertex], pts[a.c])) for a in scene.by_type(Angle)]


def x_answer(q) -> int:
    m = re.fullmatch(r"x = (-?\d+)", q.answer)
    assert m, q.answer
    return int(m.group(1))


# --------------------------------------------------------------------------
# Angles in parallel lines
# --------------------------------------------------------------------------


def _bisector(scene, a):
    pts = scene.points()
    v = pts[a.vertex]
    t = math.atan2(pts[a.a].y - v.y, pts[a.a].x - v.x) + math.radians(measure_angle(pts[a.a], v, pts[a.c])) / 2
    return np.array([math.cos(t), math.sin(t)])


def _parallel(q):
    s = figure(q)
    pts = s.points()
    lines = [e for e in s.by_type(Segment) if e.arrows]
    assert len(lines) == 2
    d1 = np.array([pts[lines[0].b].x - pts[lines[0].a].x, pts[lines[0].b].y - pts[lines[0].a].y])
    d2 = np.array([pts[lines[1].b].x - pts[lines[1].a].x, pts[lines[1].b].y - pts[lines[1].a].y])
    assert abs(d1[0] * d2[1] - d1[1] * d2[0]) < TOL, "lines marked parallel are parallel"
    (known, k_deg), (unknown, u_deg) = sorted(angles(s), key=lambda t: bool(t[0].part))
    fact = q.generator_id.rsplit(".", 1)[1]
    bk, bu = _bisector(s, known), _bisector(s, unknown)
    vk, vu = pts[known.vertex], pts[unknown.vertex]
    across = np.array([vu.x - vk.x, vu.y - vk.y])
    if fact == "corresponding":
        assert abs(bk @ bu - 1) < TOL and abs(k_deg - u_deg) < TOL
    elif fact == "alternate":
        assert abs(bk @ bu + 1) < TOL and bk @ across > 0 and abs(k_deg - u_deg) < TOL
    else:
        assert bk @ across > 0 and bu @ -across > 0 and abs(k_deg + u_deg - 180) < TOL
        cross = lambda b: across[0] * b[1] - across[1] * b[0]  # noqa: E731
        assert cross(bk) * cross(bu) > 0, "same side of the transversal"
    if q.level == 1:
        assert Fraction(round(u_deg)) == deg_answer(q)
        assert Fraction(known.label.rstrip("°")) == round(k_deg)
        return
    k_expr = expr(known.label)
    u_expr = expr(unknown.label)
    eq = sp.Eq(k_expr + u_expr, 180) if fact == "co_interior" else sp.Eq(k_expr, u_expr)
    sol = sp.solve(eq, X)
    assert sol == [x_answer(q)]
    assert abs(float(u_expr.subs(X, sol[0])) - u_deg) < TOL, "the drawn angle matches its expression"


for _f in ("corresponding", "alternate", "co_interior"):
    check(f"geometry.parallel_lines.{_f}")(_parallel)


# --------------------------------------------------------------------------
# Bearings
# --------------------------------------------------------------------------


def _bearing(p, q_):
    return math.degrees(math.atan2(q_.x - p.x, q_.y - p.y)) % 360


def _three_figures(q) -> int:
    m = re.fullmatch(r"(\d{3})\^\{\\circ\}", q.answer)
    assert m, "bearings are written with three figures"
    return int(m.group(1))


@check("geometry.bearings.back_bearing")
def _(q):
    pts = figure(q).points()
    given = int(re.search(r"(\d{3})\^", q.instruction).group(1))
    assert abs(_bearing(pts["A"], pts["B"]) - given) < TOL
    assert abs(_bearing(pts["B"], pts["A"]) - _three_figures(q)) < TOL
    assert (given < 180) == (q.level == 1)


@check("geometry.bearings.from_angle")
def _(q):
    s = figure(q)
    pts = s.points()
    (mark, measured), = angles(s)
    assert abs(measured - int(mark.label.rstrip("°"))) < TOL
    assert abs(pts["NA"].x - pts["A"].x) < TOL and pts["NA"].y > pts["A"].y, "north points straight up"
    clockwise_from_north = mark.a == "B"  # the arc turns from AB anticlockwise to north
    assert clockwise_from_north == (q.level < 3)
    assert abs(_bearing(pts["A"], pts["B"]) - _three_figures(q)) < TOL


# --------------------------------------------------------------------------
# Circle theorems: the figure obeys the theorem; the answer is measured
# --------------------------------------------------------------------------


def _on_circle(s):
    pts = s.points()
    c = s.by_type(Circle)[0]
    o = pts[c.centre]
    for p in pts.values():
        if p.label and p.label not in ("O", "P"):
            assert abs(math.hypot(p.x - o.x, p.y - o.y) - c.radius) < TOL, p
    return pts, o


def _circle_check(q):
    s = figure(q)
    pts, o = _on_circle(s)
    marked = angles(s)
    for a, measured in marked:
        if a.label and "x" not in a.label:
            assert abs(measured - float(plain_number(a.label))) < TOL
    gid = q.generator_id.rsplit(".", 1)[1]
    if gid == "semicircle":
        assert abs((pts["A"].x + pts["B"].x) / 2 - o.x) < TOL and abs((pts["A"].y + pts["B"].y) / 2 - o.y) < TOL
    if gid == "tangent_radius":
        t, p = pts["T"], pts["P"]
        assert abs((t.x - o.x) * (p.x - t.x) + (t.y - o.y) * (p.y - t.y)) < TOL, "tangent at right angles to the radius"
    if gid == "alternate_segment":
        a, tr = pts["A"], pts["TR"]
        assert abs((a.x - o.x) * (tr.x - a.x) + (a.y - o.y) * (tr.y - a.y)) < TOL
    if q.level == 3 and gid == "cyclic_quadrilateral":
        e1, e2 = (expr(a.label) for a, _ in marked)
        sol = sp.solve(sp.Eq(e1 + e2, 180), X)
        assert sol == [x_answer(q)]
        for a, measured in marked:
            assert abs(float(expr(a.label).subs(X, sol[0])) - measured) < TOL
        return
    unknown = [m for a, m in marked if a.part]
    answers = [int(v) for v in re.findall(r"(\d+)\^\{\\circ\}", q.answer)]
    assert [round(m) for m in unknown] == answers
    assert all(abs(m - round(m)) < TOL for m in unknown), "angles are whole numbers"


for _t in ("angle_at_centre", "same_segment", "semicircle", "cyclic_quadrilateral", "tangent_radius", "alternate_segment"):
    check(f"geometry.circle_theorems.{_t}")(_circle_check)


# --------------------------------------------------------------------------
# Sine and cosine rules: SymPy from the labels, then 1 d.p.
# --------------------------------------------------------------------------


def _triangle(q):
    s = figure(q)
    sides = {}
    for e in s.by_type(Segment):
        key = "".join(sorted(e.a + e.b))
        sides[{"BC": "a", "AC": "b", "AB": "c"}[key]] = e.label or ("?" if e.part else None)
    angs = {a.vertex: (a.label or ("?" if a.part else None)) for a in s.by_type(Angle)}
    return sides, angs


def _sym(label):
    v = plain_number(label)
    return sp.Rational(v.numerator, v.denominator)


def _deg(v):
    return v * sp.pi / 180


@check("geometry.sine_cosine.sine_rule_side")
def _(q):
    sides, angs = _triangle(q)
    assert sides["b"] == "?"
    b = _sym(sides["a"]) * sp.sin(_deg(_sym(angs["B"]))) / sp.sin(_deg(_sym(angs["A"])))
    assert parse_number(q.answer.split("\\")[0]) == school_round(b, 1)


@check("geometry.sine_cosine.sine_rule_angle")
def _(q):
    sides, angs = _triangle(q)
    a, b = _sym(sides["a"]), _sym(sides["b"])
    assert b < a, "the angle found is opposite the shorter side, so there is one answer"
    B = sp.asin(b * sp.sin(_deg(_sym(angs["A"]))) / a) * 180 / sp.pi
    assert parse_number(q.answer.split("^")[0]) == school_round(B, 1)


@check("geometry.sine_cosine.cosine_rule_side")
def _(q):
    sides, angs = _triangle(q)
    b, c, A = _sym(sides["b"]), _sym(sides["c"]), _sym(angs["A"])
    assert (A > 90) == (q.level == 2)
    a = sp.sqrt(b**2 + c**2 - 2 * b * c * sp.cos(_deg(A)))
    assert parse_number(q.answer.split("\\")[0]) == school_round(a, 1)


@check("geometry.sine_cosine.cosine_rule_angle")
def _(q):
    sides, _ = _triangle(q)
    a, b, c = (_sym(sides[k]) for k in "abc")
    A = sp.acos((b**2 + c**2 - a**2) / (2 * b * c)) * 180 / sp.pi
    assert (sp.N(A) > 90) == (q.level == 2)
    assert parse_number(q.answer.split("^")[0]) == school_round(A, 1)


@check("geometry.sine_cosine.area_sine")
def _(q):
    s = figure(q)
    lengths = [_sym(e.label) for e in s.by_type(Segment) if e.label]
    (mark, measured), = angles(s)
    area = lengths[0] * lengths[1] * sp.sin(_deg(_sym(mark.label))) / 2
    assert parse_number(q.answer.split("\\")[0]) == school_round(area, 1)


@check("geometry.similarity.missing_sides")
def _(q):
    d = diagram(q)
    small, large = d.scenes

    def by_angles(scene):
        """Each side keyed by the angle marks at its two ends."""
        marks = {a.vertex: a.label for a in scene.by_type(Angle)}
        out = {}
        for e in scene.by_type(Segment):
            key = tuple(sorted((marks.get(e.a, ""), marks.get(e.b, ""))))
            out[key] = e.label or e.part
        return out

    s, l_ = by_angles(small), by_angles(large)
    pairs = [(s[k], l_[k]) for k in s]
    known = [(plain_number(a), plain_number(b)) for a, b in pairs if "cm" in a and "cm" in b]
    k = known[0][1] / known[0][0]
    want = {}
    for a, b in pairs:
        if b == "x":
            want["x"] = k * plain_number(a)
        if a == "y":
            want["y"] = plain_number(b) / k
    got = dict(re.findall(r"([xy]) = ([\d.]+)", q.answer))
    assert {n: Fraction(Decimal(v)) for n, v in got.items()} == want
    if q.level < 3:
        assert (k.denominator == 1) == (q.level == 1)


# --------------------------------------------------------------------------
# Transformations: matrices on the object's drawn vertices
# --------------------------------------------------------------------------


def _object(q):
    s = figure(q)
    pts = s.points()
    poly = next(p for p in s.by_type(Polygon) if p.id == "object")
    return [sp.Matrix([sp.nsimplify(pts[i].x), sp.nsimplify(pts[i].y)]) for i in poly.points]


def _image_answer(q):
    pairs = re.findall(r"([PQRS])'\((-?[\d\\{}a-z-]+), (-?[\d\\{}a-z-]+)\)", q.answer)
    return [sp.Matrix([to_sympy(x), to_sympy(y)]) for _, x, y in pairs]


def _vector(text):
    m = re.search(r"\\begin\{pmatrix\} (-?\d+) \\\\ (-?\d+) \\end\{pmatrix\}", text)
    return sp.Matrix([int(m.group(1)), int(m.group(2))])


def _on_grid(points, g):
    for p in points:
        assert all(v == int(v) and -g <= v <= g for v in p), p


@check("geometry.transformations.translation")
def _(q):
    obj = _object(q)
    if q.level == 3:
        s = figure(q)
        pts = s.points()
        img = next(p for p in s.by_type(Polygon) if p.id == "image")
        shift = sp.Matrix([pts[img.points[0]].x, pts[img.points[0]].y]) - obj[0]
        assert _vector(q.answer) == sp.Matrix([sp.nsimplify(v) for v in shift])
        return
    v = _vector(q.instruction)
    assert (min(v) > 0) == (q.level == 1)
    assert _image_answer(q) == [p + v for p in obj]
    _on_grid(_image_answer(q), 6)


@check("geometry.transformations.reflection")
def _(q):
    obj = _object(q)
    text = q.instruction
    if "x-axis" in text:
        M, shift = sp.Matrix([[1, 0], [0, -1]]), sp.zeros(2, 1)
    elif "y-axis" in text:
        M, shift = sp.Matrix([[-1, 0], [0, 1]]), sp.zeros(2, 1)
    elif "y = x" in text:
        M, shift = sp.Matrix([[0, 1], [1, 0]]), sp.zeros(2, 1)
    elif "y = -x" in text:
        M, shift = sp.Matrix([[0, -1], [-1, 0]]), sp.zeros(2, 1)
    else:
        var, k = re.search(r"([xy]) = (-?\d+)", text).groups()
        k = int(k)
        M = sp.Matrix([[-1, 0], [0, 1]]) if var == "x" else sp.Matrix([[1, 0], [0, -1]])
        shift = sp.Matrix([2 * k, 0]) if var == "x" else sp.Matrix([0, 2 * k])
    assert _image_answer(q) == [M * p + shift for p in obj]
    _on_grid(_image_answer(q), 6)


@check("geometry.transformations.rotation")
def _(q):
    obj = _object(q)
    m = re.search(r"\\\(\((-?\d+), (-?\d+)\)\\\)", q.instruction)
    c = sp.Matrix([int(m.group(1)), int(m.group(2))]) if m else sp.zeros(2, 1)
    assert (c == sp.zeros(2, 1)) == (q.level < 3)
    turn = 180 if "180" in q.instruction else 90 if "anticlockwise" in q.instruction else -90
    t = sp.rad(turn)
    R = sp.Matrix([[sp.cos(t), -sp.sin(t)], [sp.sin(t), sp.cos(t)]])
    assert _image_answer(q) == [c + R * (p - c) for p in obj]
    _on_grid(_image_answer(q), 6)


@check("geometry.transformations.enlargement")
def _(q):
    obj = _object(q)
    k = to_sympy(re.search(r"scale factor \\\((.*?)\\\)", q.instruction).group(1))
    cx, cy = (int(v) for v in re.search(r"centre \\\(\((-?\d+), (-?\d+)\)\\\)", q.instruction).groups())
    c = sp.Matrix([cx, cy])
    assert {1: k.is_integer and k > 1, 2: k == sp.Rational(1, 2), 3: k < 0}[q.level]
    assert _image_answer(q) == [c + k * (p - c) for p in obj]
    _on_grid(_image_answer(q), 8)


# --------------------------------------------------------------------------
# Probability: brute force
# --------------------------------------------------------------------------


def _probs_in(text):
    return [Fraction(str(to_sympy(m))) for m in maths(text)]


@check("probability.tree.independent_one_path")
def _tree_one(q):
    p, r = _probs_in(q.instruction)
    d = diagram(q)
    for part in d.parts[:-1]:
        assert plain_number(part.answer) in (1 - p, 1 - r)
    from saphematics_engine.topics.probability.diagrams import INDEPENDENT

    ctx = next(c for c in INDEPENDENT if c[3][0] in q.instruction or c[3][1] in q.instruction)
    i = next(k for k in (0, 1) if f"that {ctx[3][k]} and" in q.instruction)
    j = next(k for k in (0, 1) if q.instruction.rstrip(".").endswith(ctx[4][k]))
    # Brute force over 10 x 10 (or LCM-sized) equally likely outcomes.
    n = math.lcm(p.denominator, r.denominator)
    first = [k < p * n for k in range(n)]
    second = [k < r * n for k in range(n)]
    hits = sum(1 for a in first for b in second if a == (i == 0) and b == (j == 0))
    assert parse_number(q.answer) == Fraction(hits, n * n)


@check("probability.tree.independent_two_paths")
def _(q):
    p, r = _probs_in(q.instruction)
    n = math.lcm(p.denominator, r.denominator)
    hits = sum(1 for a in range(n) for b in range(n) if (a < p * n) != (b < r * n))
    assert parse_number(q.answer) == Fraction(hits, n * n)


@check("probability.tree.without_replacement")
def _(q):
    r, b = (int(v) for v in re.findall(r"(\d+) (?:red|blue)", q.instruction))
    bag = ["red"] * r + ["blue"] * b
    draws = list(itertools.permutations(range(len(bag)), 2))
    if q.level == 1:
        colour = re.search(r"both counters are (\w+)", q.instruction).group(1)
        hits = sum(bag[i] == bag[j] == colour for i, j in draws)
    else:
        hits = sum(bag[i] != bag[j] for i, j in draws)
    assert parse_number(q.answer) == Fraction(hits, len(draws))
    d = diagram(q)
    tops = [plain_number(p.answer) for p in d.parts[:4]]
    assert sum(tops[:2]) == 1 and sum(tops[2:]) == 1, "each pair of branches adds to 1"


def _venn_counts(q):
    texts = {t.id: t for t in figure(q).by_type(Text)}
    return [int(texts[f"r_{k}"].text) for k in ("a", "ab", "b", "n")]


def _people(regions):
    a, ab, b, n = regions
    return [(True, False)] * a + [(True, True)] * ab + [(False, True)] * b + [(False, False)] * n


@check("probability.venn.complete")
def _(q):
    total, in_a, in_b, last = (int(v) for v in re.findall(r"(\d+) ", q.instruction)[:4])
    if "do both" in q.instruction:
        both = last
        neither = total - (in_a + in_b - both)
    else:
        neither = last
        both = in_a + in_b - (total - neither)
    expected = [in_a - both, both, in_b - both, neither]
    got = [int(v) for v in re.findall(r"= (\d+)", q.answer)]
    assert got == expected and min(expected) >= 0
    assert sum(1 for x, y in _people(expected) if x) == in_a


@check("probability.venn.probability")
def _(q):
    from saphematics_engine.topics.probability.diagrams import VENN

    people = _people(_venn_counts(q))
    ctx = next(c for c in VENN if f"{len(people)} {c[0]}." in q.instruction)
    ask = q.instruction.split("probability that they ")[1].rstrip(".")
    tests = {
        f"{ctx[1]} and {ctx[2]}": lambda a, b: a and b,
        f"{ctx[1]} but not {ctx[5]}": lambda a, b: a and not b,
        "do neither": lambda a, b: not a and not b,
        ctx[1]: lambda a, b: a,
        ctx[2]: lambda a, b: b,
        f"do not {ctx[1]}": lambda a, b: not a,
        f"{ctx[1]} or {ctx[2]} (or both)": lambda a, b: a or b,
    }
    hits = sum(tests[ask](a, b) for a, b in people)
    assert parse_number(q.answer) == Fraction(hits, len(people))
    assert str(len(people)) in q.instruction


@check("probability.venn.conditional")
def _(q):
    from saphematics_engine.topics.probability.diagrams import VENN

    people = _people(_venn_counts(q))
    ctx = next(c for c in VENN if f"{len(people)} {c[0]}." in q.instruction)
    given_first = f"who {ctx[1]}" in q.instruction
    pool = [(a, b) for a, b in people if (a if given_first else b)]
    hits = sum(a and b for a, b in pool)
    assert parse_number(q.answer) == Fraction(hits, len(pool))


@check("probability.sample_space.two_events")
def _(q):
    if "dice" in q.instruction:
        outcomes = [a + b for a in range(1, 7) for b in range(1, 7)]
    else:
        n1, n2 = (int(v) for v in re.findall(r"1 to (\d+)", q.instruction))
        outcomes = [a * b for a in range(1, n1 + 1) for b in range(1, n2 + 1)]
    grid = figure(q).by_type(Table)[0].rows
    assert sorted(int(c) for row in grid[1:] for c in row[1:]) == sorted(outcomes), "the grid shows every outcome"
    if "is even" in q.instruction:
        hits = sum(o % 2 == 0 for o in outcomes)
    else:
        k = int(re.findall(r"\d+", q.instruction)[-1])
        hits = sum(o > k for o in outcomes) if "greater" in q.instruction else outcomes.count(k)
    assert parse_number(q.answer) == Fraction(hits, len(outcomes))


# --------------------------------------------------------------------------
# Statistics charts: read the chart's own values
# --------------------------------------------------------------------------


def _chart(q, i=0):
    return diagram(q).scenes[i].chart


@check("statistics.charts.bar_chart")
def _(q):
    c = _chart(q)
    values = dict(zip(c["categories"], c["values"]))
    a, b = re.search(r"chose (\w+) than (\w+)", q.instruction).groups()
    assert int(q.answer) == values[a] - values[b] > 0
    assert all(v % c["minor"] == 0 and 0 < v <= c["ymax"] for v in values.values()), "every bar ends on a grid line"
    assert c["minor"] == {1: 1, 2: 2, 3: 5}[q.level]


@check("statistics.charts.pie_chart_read")
def _(q):
    c = _chart(q)
    assert sum(c["angles"]) == 360
    shown = [int(t.rstrip("°")) for t in c["angle_labels"]]
    assert shown == c["angles"]
    name = re.search(r"chose (\w+)", q.instruction).group(1)
    angle = c["angles"][c["labels"].index(name)]
    if q.level < 3:
        total = int(re.search(r"of (\d+) pupils", q.instruction).group(1))
        assert Fraction(int(q.answer)) == Fraction(angle, 360) * total
    else:
        count = int(re.search(r"(\d+) pupils chose", q.instruction).group(1))
        assert Fraction(int(q.answer)) == count / Fraction(angle, 360)


@check("statistics.charts.pie_chart_angles")
def _(q):
    d = diagram(q)
    rows = d.scenes[0].by_type(Table)[0].rows[1:]
    freqs = [int(r[1]) for r in rows]
    total = int(re.search(r"of (\d+) pupils", q.instruction).group(1))
    assert sum(freqs) == total
    got = [int(v) for v in re.findall(r"(\d+)\^\{\\circ\}", q.answer)]
    assert got == [f * 360 // total for f in freqs] and sum(got) == 360
    assert all(f * 360 % total == 0 for f in freqs), "every angle is a whole number"
    assert d.scenes[1].answer_only


@check("statistics.charts.box_plot")
def _(q):
    lo, q1, med, q3, hi = _chart(q)["five"]
    assert lo < q1 < med < q3 < hi
    got = [int(v) for v in re.findall(r"= (\d+)", q.answer)]
    assert got == [med, q3 - q1, hi - lo]
    assert all(v % q.level == 0 for v in (lo, q1, med, q3, hi))


@check("statistics.charts.histogram")
def _(q):
    c = _chart(q)
    b = c["bounds"]
    freqs = [Fraction(str(round(d, 6))) * (hi - lo) for d, lo, hi in zip(c["densities"], b, b[1:])]
    assert all(f.denominator == 1 for f in freqs), "frequencies are whole numbers"
    assert all(abs(d / c["yminor"] - round(d / c["yminor"])) < TOL for d in c["densities"]), "bars end on grid lines"
    if q.level == 1:
        lo, hi = (int(v) for v in re.search(r"more than (\d+) and up to (\d+)", q.instruction).groups())
        assert int(q.answer) == freqs[b.index(lo)] and b[b.index(lo) + 1] == hi
    else:
        assert int(q.answer) == sum(freqs)


@check("statistics.charts.scatter_correlation")
def _(q):
    pts = np.array(_chart(q)["points"])
    r = statistics.correlation(list(pts[:, 0]), list(pts[:, 1]))
    word = q.answer
    if "No correlation" in word:
        assert abs(r) < 0.05
    else:
        assert (r > 0) == ("ositive" in word)
        if q.level == 1:
            assert abs(r) > 0.85, r
        else:
            assert 0.35 < abs(r) < 0.8, r


# --------------------------------------------------------------------------
# Graphs
# --------------------------------------------------------------------------


def _marked(q):
    s = figure(q)
    pts = s.points()
    dots = [(Fraction(p.x).limit_denominator(1), Fraction(p.y).limit_denominator(1)) for p in pts.values() if p.dot]
    line = s.by_type(Segment)[0]
    a, b = pts[line.a], pts[line.b]
    for x, y in dots:  # every marked point is on the drawn line
        assert abs((b.x - a.x) * (float(y) - a.y) - (b.y - a.y) * (float(x) - a.x)) < TOL
    return dots


@check("algebra.graphs.gradient_from_graph")
def _(q):
    (x1, y1), (x2, y2) = _marked(q)
    m = sp.Rational(y2 - y1) / sp.Rational(x2 - x1)
    assert to_sympy(q.answer) == m
    assert {1: m.is_integer and m > 0, 2: m.is_integer and m < 0, 3: not m.is_integer}[q.level]


@check("algebra.graphs.equation_from_graph")
def _(q):
    (x1, y1), (x2, y2) = _marked(q)
    xs, ys = sp.symbols("m c")
    sol = sp.solve([sp.Eq(ys + xs * x1, y1), sp.Eq(ys + xs * x2, y2)], [xs, ys])
    lhs, rhs = q.answer.split(" = ")
    assert sp.simplify(to_sympy(rhs) - (sol[xs] * X + sol[ys])) == 0


def _table_check(q):
    d = diagram(q)
    expression = to_sympy(maths(q.instruction)[0].split("= ", 1)[1])
    xs = [int(v.replace("−", "-")) for v in d.scenes[0].by_type(Table)[0].rows[0][1:]]
    expected = [expression.subs(X, x) for x in xs]
    got = [to_sympy(v) for v in q.answer.split(",\\quad")]
    assert got == expected
    graph = d.scenes[1]
    plotted = [(p.x, p.y) for p in graph.by_type(Point)]
    assert plotted == [(x, float(y)) for x, y in zip(xs, expected)]
    for x, y in graph.by_type(Curve)[0].points:
        assert abs(float(expression.subs(X, sp.nsimplify(x))) - y) < 1e-6


check("algebra.graphs.table_linear")(_table_check)
check("algebra.graphs.table_quadratic")(_table_check)
