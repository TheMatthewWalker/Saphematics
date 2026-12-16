"""Straight-line and quadratic graphs on a grid (Years 8 to 11). Diagram
questions: read a gradient or an equation from a drawn line, and complete a
table of values then plot the graph (revealed point by point in lesson mode).
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from ...core import Draft, Generator, Question
from ...diagrams import labels as L
from ...diagrams.scene import Curve, Diagram, FigureBuilder, Grid, Part, Scene, Table
from ...fmt import LIST_SEP, frac, linear, num, poly
from ...registry import register

STRAND = "Algebra"
TOPIC = "Graphs"
G = 6


def _clip_line(m: Fraction, c: Fraction, g: int) -> tuple[tuple[float, float], tuple[float, float]]:
    """Where y = mx + c enters and leaves the square -g..g."""
    pts = []
    for x in (-g, g):
        y = m * x + c
        if -g <= y <= g:
            pts.append((x, y))
    if m != 0:
        for y in (-g, g):
            x = (y - c) / m
            if -g <= x <= g:
                pts.append((x, y))
    pts = sorted(set(pts))
    return (float(pts[0][0]), float(pts[0][1])), (float(pts[-1][0]), float(pts[-1][1]))


def _gradient(rng: random.Random, level: int) -> tuple[int, int]:
    """(rise, run) with run > 0, in lowest terms."""
    if level == 1:
        return rng.randint(1, 3), 1
    if level == 2:
        return -rng.randint(1, 3), 1
    run = rng.randint(2, 4)
    rise = rng.choice([r for r in range(-3, 4) if r and math.gcd(r, run) == 1])
    return rise, run


def _line_figure(m: Fraction, c: Fraction, marks: list[tuple[int, int]]) -> Scene:
    f = FigureBuilder()
    (x0, y0), (x1, y1) = _clip_line(m, c, G)
    f.point("e0", x0, y0)
    f.point("e1", x1, y1)
    f.segment("e0", "e1")
    for i, (x, y) in enumerate(marks):
        f.point(f"m{i}", x, y, dot=True)
    return f.scene(grid=Grid(-G, G, -G, G))


@register
class GradientFromGraph(Generator):
    id = "algebra.graphs.gradient_from_graph"
    title = "Gradient of a line from its graph"
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    levels = {1: "Positive whole-number gradient", 2: "Negative whole-number gradient", 3: "Fractional gradient"}

    def build(self, level: int, rng: random.Random) -> Draft:
        rise, run = _gradient(rng, level)
        k = 2 if run == 1 and abs(rise) == 1 else 1
        dx, dy = run * k, rise * k
        x1 = rng.randint(-G + 1, G - 1 - dx)
        lo, hi = max(-G + 1, -G + 1 - dy), min(G - 1, G - 1 - dy)
        y1 = rng.randint(lo, hi)
        m = Fraction(rise, run)
        text = "Work out the gradient of the straight line."
        return Draft(instruction=text, prompt="", answer=frac(m), answer_value=m, data={"p1": (x1, y1), "p2": (x1 + dx, y1 + dy)})

    def draw(self, q: Question) -> Diagram:
        (x1, y1), (x2, y2) = q.data["p1"], q.data["p2"]
        m = Fraction(y2 - y1, x2 - x1)
        c = y1 - m * x1
        scene = _line_figure(m, c, [(x1, y1), (x2, y2)])
        part = Part("answer", "", f"{L.number(y2 - y1)} ÷ {x2 - x1} = {L.number(m)}", q.answer, None)
        return Diagram((scene,), (part,))


@register
class EquationFromGraph(Generator):
    id = "algebra.graphs.equation_from_graph"
    title = "Equation of a line from its graph"
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    levels = {1: "Positive gradient and intercept", 2: "Negative gradient or intercept", 3: "Fractional gradient"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            rise, run = rng.randint(1, 3), 1
            c = rng.randint(0, 3)
        elif level == 2:
            rise, run = rng.choice([-3, -2, -1, 1, 2, 3]), 1
            c = rng.randint(-4, -1) if rise > 0 else rng.randint(-3, 3)
        else:
            rise, run = _gradient(rng, 3)
            c = rng.randint(-3, 3)
        m = Fraction(rise, run)
        text = "Work out the equation of the straight line. Give your answer in the form \\(y = mx + c\\)."
        return Draft(instruction=text, prompt="", answer=f"y = {linear(m, c)}", answer_value=(m, Fraction(c)), data={"rise": rise, "run": run, "c": c})

    def draw(self, q: Question) -> Diagram:
        rise, run, c = q.data["rise"], q.data["run"], q.data["c"]
        m = Fraction(rise, run)
        step = 1 if abs(c + rise) < G else -1
        marks = [(0, c), (step * run, c + step * rise)]
        scene = _line_figure(m, Fraction(c), marks)
        parts = (
            Part("m", "", f"gradient = {L.number(m)}", f"m = {frac(m)}", None),
            Part("c", "", f"crosses the y-axis at {L.number(c)}", f"c = {c}", None),
            Part("answer", "", f"y = {_plain_linear(m, c)}", q.answer, None),
        )
        return Diagram((scene,), parts)


def _plain_linear(m: Fraction, c: int) -> str:
    """y = mx + c as plain text: 2x + 3, −x − 1, 1/2x + 2 written (1/2)x + 2."""
    if m == 1:
        head = "x"
    elif m == -1:
        head = "−x"
    elif m.denominator == 1:
        head = f"{L.number(m)}x"
    else:
        head = f"({L.number(m)})x"
    if c == 0:
        return head
    return f"{head} {'+' if c > 0 else '−'} {abs(c)}"


class _Table(Generator):
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    xs: tuple[int, ...]

    def _f(self, coeffs, x):
        raise NotImplementedError

    def _diagram(self, q: Question, curve_pts) -> Diagram:
        coeffs = q.data["coeffs"]
        ys = [self._f(coeffs, x) for x in self.xs]
        rows = (("x",) + tuple(L.number(x) for x in self.xs), ("y",) + tuple(f"@y{i}" for i in range(len(self.xs))))
        table = Scene("table", (Table("values", rows, header_column=True),))
        parts = tuple(Part(f"y{i}", "", L.number(y), num(y), None) for i, y in enumerate(ys))
        f = FigureBuilder()
        for i, (x, y) in enumerate(zip(self.xs, ys)):
            f.point(f"p{i}", x, y, part=f"y{i}")
        f.add(Curve("graph", tuple(curve_pts), part=parts[-1].id))
        lo = min(min(ys), 0) - 1
        hi = max(max(ys), 0) + 1
        graph = f.scene(grid=Grid(self.xs[0] - 1, self.xs[-1] + 1, lo, hi, step=1 if hi - lo <= 14 else 2), answer_only=True)
        return Diagram((table, graph), parts)


@register
class TableLinear(_Table):
    id = "algebra.graphs.table_linear"
    title = "Table of values and graph: straight line"
    levels = {1: "Positive gradient and intercept", 2: "Negative gradient or intercept"}
    xs = (-2, -1, 0, 1, 2, 3)

    def _f(self, coeffs, x):
        m, c = coeffs
        return m * x + c

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            m, c = rng.randint(1, 3), rng.randint(0, 4)
        else:
            m = rng.choice([-3, -2, -1, 1, 2, 3])
            c = rng.randint(-4, -1) if m > 0 else rng.randint(-3, 4)
        ys = [m * x + c for x in self.xs]
        text = f"Complete the table of values for \\(y = {linear(m, c)}\\), then draw the graph."
        return Draft(instruction=text, prompt="", answer=LIST_SEP.join(num(y) for y in ys), answer_value=tuple(ys), data={"coeffs": (m, c)})

    def draw(self, q: Question) -> Diagram:
        m, c = q.data["coeffs"]
        return self._diagram(q, [(self.xs[0], m * self.xs[0] + c), (self.xs[-1], m * self.xs[-1] + c)])


@register
class TableQuadratic(_Table):
    id = "algebra.graphs.table_quadratic"
    title = "Table of values and graph: quadratic"
    levels = {1: "y = x² + c", 2: "y = x² + bx + c"}
    xs = (-3, -2, -1, 0, 1, 2, 3)

    def _f(self, coeffs, x):
        b, c = coeffs
        return x * x + b * x + c

    def build(self, level: int, rng: random.Random) -> Draft:
        b = 0 if level == 1 else rng.choice([-3, -2, -1, 1, 2, 3])
        c = rng.randint(-5, 3)
        ys = [x * x + b * x + c for x in self.xs]
        text = f"Complete the table of values for \\(y = {poly([1, b, c])}\\), then draw the graph."
        return Draft(instruction=text, prompt="", answer=LIST_SEP.join(num(y) for y in ys), answer_value=tuple(ys), data={"coeffs": (b, c)})

    def draw(self, q: Question) -> Diagram:
        b, c = q.data["coeffs"]
        steps = 60
        x0, x1 = self.xs[0], self.xs[-1]
        pts = [(x0 + (x1 - x0) * i / steps, 0.0) for i in range(steps + 1)]
        pts = [(x, x * x + b * x + c) for x, _ in pts]
        return self._diagram(q, pts)
