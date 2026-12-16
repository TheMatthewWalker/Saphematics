"""Sequences, straight-line graphs and functions (Years 7 to 11).

Arithmetic and geometric sequences are separate generators, as are linear
and quadratic nth terms. Straight-line questions use coordinates only, so no
diagram is needed.
"""

from __future__ import annotations

import random
from fractions import Fraction

from ...core import Draft, Generator
from ...fmt import frac, join_list, mx, num, poly, terms
from ...registry import register
from .expressions import _nz, lin

STRAND = "Algebra"
SEQ = "Sequences"
GRAPHS = "Straight-line graphs"
FUNC = "Functions"


def _seq(values) -> str:
    return join_list(frac(Fraction(v)) for v in values) + r",\quad \ldots"


@register
class ArithmeticNextTerms(Generator):
    id = "algebra.sequences.arithmetic_next_terms"
    title = "Continuing arithmetic (linear) sequences"
    strand = STRAND
    topic = SEQ
    levels = {1: "Going up in whole numbers", 2: "Going down, into negative numbers", 3: "Going up or down in decimals"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            start, d = rng.randint(1, 30), rng.randint(2, 12)
        elif level == 2:
            d = -rng.randint(2, 9)
            start = rng.randint(1, 3 * -d)
        else:
            den = rng.choice([2, 4, 10])
            d = Fraction(rng.choice([k for k in range(1, 10) if k % den]) * rng.choice([1, -1]), den)
            start = Fraction(rng.randint(1, 40), 2)
        shown = [start + i * d for i in range(4)]
        nxt = [start + i * d for i in (4, 5)]
        show = (lambda v: num(_dec(v))) if level == 3 else (lambda v: str(v))
        return Draft(
            instruction="Write down the next two terms.",
            prompt=join_list(show(v) for v in shown) + r",\quad \ldots",
            answer=join_list(show(v) for v in nxt),
            answer_value=tuple(Fraction(v) for v in nxt),
            data={"start": str(start), "d": str(d)},
        )


def _dec(v: Fraction):
    from ...fmt import dec

    return dec(Fraction(v))


@register
class GeometricNextTerms(Generator):
    id = "algebra.sequences.geometric_next_terms"
    title = "Continuing geometric sequences"
    strand = STRAND
    topic = SEQ
    levels = {1: "Multiplying by a whole number", 2: "Dividing (halving, and so on)", 3: "Multiplying by a negative number"}

    def build(self, level: int, rng: random.Random) -> Draft:
        r = rng.randint(2, 4)
        if level == 1:
            start, ratio = rng.randint(1, 5), Fraction(r)
        elif level == 2:
            ratio = Fraction(1, r)
            start = r**5 * rng.randint(1, 3)  # stays whole for six terms
        else:
            start, ratio = rng.randint(1, 5), Fraction(-r)
        terms_ = [start * ratio**i for i in range(6)]
        return Draft(
            instruction="Write down the next two terms.",
            prompt=join_list(num(int(t)) for t in terms_[:4]) + r",\quad \ldots",
            answer=join_list(num(int(t)) for t in terms_[4:]),
            answer_value=tuple(terms_[4:]),
            data={"start": start, "ratio": str(ratio)},
        )


@register
class LinearNthTerm(Generator):
    id = "algebra.sequences.linear_nth_term"
    title = "Finding the nth term of a linear sequence"
    strand = STRAND
    topic = SEQ
    levels = {1: "Increasing sequences", 2: "Decreasing sequences", 3: "Sequences starting below zero"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.randint(2, 10)
        if level == 2:
            d = -d
        c = rng.randint(-5, 15) if level < 3 else -rng.randint(d + 1 if d > 0 else 1, 20)
        if level == 2:
            c = rng.randint(10, 40)
        values = [d * n + c for n in range(1, 6)]
        return Draft(
            instruction=r"Find an expression for the \(n\)th term.",
            prompt=join_list(str(v) for v in values) + r",\quad \ldots",
            answer=lin(d, c, "n"),
            answer_value=(d, c),
            data={},
        )


@register
class TermFromNthTerm(Generator):
    id = "algebra.sequences.term_from_rule"
    title = "Using the nth term to find a term"
    strand = STRAND
    topic = SEQ
    levels = {1: "Linear rule, e.g. 3n + 2", 2: "Quadratic rule, e.g. n² + 3n - 1"}

    def build(self, level: int, rng: random.Random) -> Draft:
        n = rng.randint(5, 50)
        if level == 1:
            coeffs = [_nz(rng, 1, 9), rng.randint(-10, 10)]
        else:
            coeffs = [rng.randint(1, 3), rng.randint(-6, 6), rng.randint(-10, 10)]
        value = sum(c * n ** (len(coeffs) - 1 - i) for i, c in enumerate(coeffs))
        return Draft(
            instruction=rf"The \(n\)th term of a sequence is \({poly(coeffs, 'n')}\). Find term number {n}.",
            prompt="",
            answer=num(value),
            answer_value=value,
            data={"n": n, "coeffs": tuple(coeffs)},
        )


@register
class QuadraticNthTerm(Generator):
    id = "algebra.sequences.quadratic_nth_term"
    title = "Finding the nth term of a quadratic sequence"
    strand = STRAND
    topic = SEQ
    levels = {1: "n² + bn + c", 2: "an² + bn + c"}

    def build(self, level: int, rng: random.Random) -> Draft:
        a = 1 if level == 1 else rng.choice([2, 3, -1, -2])
        b, c = rng.randint(-6, 6), rng.randint(-8, 8)
        values = [a * n * n + b * n + c for n in range(1, 6)]
        return Draft(
            instruction=r"Find an expression for the \(n\)th term.",
            prompt=join_list(str(v) for v in values) + r",\quad \ldots",
            answer=poly([a, b, c], "n"),
            answer_value=(a, b, c),
            data={},
        )


def _pt(x, y) -> str:
    return f"({frac(Fraction(x))}, {frac(Fraction(y))})"


def _line(m: Fraction, c: Fraction) -> str:
    rhs = terms([(m, "x"), (c, "")])
    return f"y = {rhs}"


@register
class GradientFromTwoPoints(Generator):
    id = "algebra.graphs.gradient_two_points"
    title = "Gradient of a line through two points"
    strand = STRAND
    topic = GRAPHS
    levels = {1: "Positive whole-number gradients", 2: "Negative gradients", 3: "Fraction gradients"}

    def build(self, level: int, rng: random.Random) -> Draft:
        x1, y1 = rng.randint(-6, 6), rng.randint(-6, 6)
        dx = rng.randint(1, 5)
        if level == 3:
            dx = rng.randint(2, 6)
            dy = rng.choice([k for k in range(-9, 10) if k and k % dx])
        else:
            m = rng.randint(1, 5) * (1 if level == 1 else -1)
            dy = m * dx
        m = Fraction(dy, dx)
        return Draft(
            instruction=rf"Find the gradient of the straight line through \({_pt(x1, y1)}\) and \({_pt(x1 + dx, y1 + dy)}\).",
            prompt="",
            answer=frac(m),
            answer_value=m,
            data={"p1": (x1, y1), "p2": (x1 + dx, y1 + dy)},
        )


@register
class GradientInterceptFromEquation(Generator):
    id = "algebra.graphs.gradient_intercept"
    title = "Gradient and y-intercept from an equation"
    strand = STRAND
    topic = GRAPHS
    levels = {1: "y = mx + c", 2: "Rearrange first, e.g. 2y + 4x = 6"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            m, c = Fraction(_nz(rng, 1, 9)), Fraction(rng.randint(-10, 10))
            prompt = _line(m, c)
        else:
            a, b = _nz(rng, 1, 6), rng.randint(2, 5)
            k = rng.randint(-12, 12)
            # b y + a x = k  ->  y = -a/b x + k/b
            m, c = Fraction(-a, b), Fraction(k, b)
            prompt = f"{terms([(b, 'y'), (a, 'x')])} = {k}"
        return Draft(
            instruction="Write down the gradient and the y-intercept of the line.",
            prompt=prompt,
            answer=rf"\text{{gradient}} = {frac(m)},\quad \text{{y-intercept}} = {frac(c)}",
            answer_value=(m, c),
            data={},
        )


@register
class EquationOfLine(Generator):
    id = "algebra.graphs.equation_of_line"
    title = "Finding the equation of a straight line"
    strand = STRAND
    topic = GRAPHS
    levels = {
        1: "Given the gradient and one point",
        2: "Given two points (whole-number gradient)",
        3: "Given two points (fraction gradient)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 3:
            dx = rng.choice([2, 3, 4])
            dy = rng.choice([k for k in range(-7, 8) if k and k % dx])
            m = Fraction(dy, dx)
            x1 = dx * rng.randint(-2, 2)
        else:
            m = Fraction(_nz(rng, 1, 6))
            x1 = rng.randint(-5, 5)
            dx = rng.randint(1, 4)
        c = Fraction(rng.randint(-9, 9))
        y1 = m * x1 + c
        if level == 1:
            text = rf"A straight line has gradient \({frac(m)}\) and passes through \({_pt(x1, y1)}\). Find its equation."
        else:
            x2 = x1 + dx
            text = rf"A straight line passes through \({_pt(x1, y1)}\) and \({_pt(x2, m * x2 + c)}\). Find its equation."
        return Draft(instruction=text, prompt="", answer=_line(m, c), answer_value=(m, c), data={})


@register
class ParallelPerpendicular(Generator):
    id = "algebra.graphs.parallel_perpendicular"
    title = "Parallel and perpendicular lines"
    strand = STRAND
    topic = GRAPHS
    levels = {1: "Parallel line through a point", 2: "Perpendicular line through a point"}

    def build(self, level: int, rng: random.Random) -> Draft:
        m0 = Fraction(_nz(rng, 1, 5), rng.choice([1, 1, 2, 3]))
        c0 = Fraction(rng.randint(-8, 8))
        m = m0 if level == 1 else -1 / m0
        x1 = rng.randint(-4, 4) * m.denominator
        c = Fraction(rng.randint(-9, 9))
        if c == c0 and level == 1:
            c += 1
        y1 = m * x1 + c
        word = "parallel" if level == 1 else "perpendicular"
        text = rf"Find the equation of the line that is {word} to \({_line(m0, c0)}\) and passes through \({_pt(x1, y1)}\)."
        return Draft(instruction=text, prompt="", answer=_line(m, c), answer_value=(m, c), data={})


@register
class Midpoint(Generator):
    id = "algebra.graphs.midpoint"
    title = "Midpoint of a line segment"
    strand = STRAND
    topic = GRAPHS
    levels = {1: "Positive coordinates", 2: "Negative coordinates", 3: "Half-number answers"}

    def build(self, level: int, rng: random.Random) -> Draft:
        lo = 0 if level == 1 else -10
        mx_, my_ = rng.randint(lo, 10), rng.randint(lo, 10)
        dx, dy = rng.randint(1, 6), rng.randint(1, 6)
        if level == 3:
            a = (mx_, my_)
            b = (mx_ + 2 * dx + 1, my_ + 2 * dy + rng.choice([0, 1]))
        else:
            a = (mx_ - dx if level == 2 else mx_, my_ - dy if level == 2 else my_)
            b = (a[0] + 2 * dx, a[1] + 2 * dy)
        mid = (Fraction(a[0] + b[0], 2), Fraction(a[1] + b[1], 2))
        return Draft(
            instruction=rf"Find the midpoint of \(A{_pt(*a)}\) and \(B{_pt(*b)}\).",
            prompt="",
            answer=_pt(*mid),
            answer_value=mid,
            data={"a": a, "b": b},
        )


@register
class EvaluateFunction(Generator):
    id = "algebra.functions.evaluate"
    title = "Evaluating functions, e.g. f(3)"
    strand = STRAND
    topic = FUNC
    levels = {1: "Linear functions", 2: "Quadratic functions"}

    def build(self, level: int, rng: random.Random) -> Draft:
        coeffs = [_nz(rng, 1, 9), rng.randint(-10, 10)] if level == 1 else [rng.randint(1, 3), rng.randint(-6, 6), rng.randint(-9, 9)]
        a = rng.randint(-5, 8)
        value = sum(c * a ** (len(coeffs) - 1 - i) for i, c in enumerate(coeffs))
        return Draft(
            instruction=rf"\(f(x) = {poly(coeffs)}\). Find \(f({a})\).",
            prompt="",
            answer=num(value),
            answer_value=value,
            data={"coeffs": tuple(coeffs), "a": a},
        )


@register
class CompositeFunction(Generator):
    id = "algebra.functions.composite"
    title = "Composite functions"
    strand = STRAND
    topic = FUNC
    levels = {1: "A number, e.g. fg(2)", 2: "An expression, e.g. fg(x)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        a, b = _nz(rng, 1, 6), rng.randint(-9, 9)
        c, d = _nz(rng, 1, 6), rng.randint(-9, 9)
        f, g = (a, b), (c, d)
        defs = rf"\(f(x) = {lin(*f)}\) and \(g(x) = {lin(*g)}\)."
        if level == 1:
            x = rng.randint(-4, 6)
            value = a * (c * x + d) + b
            return Draft(
                instruction=defs + rf" Find \(fg({x})\).",
                prompt="",
                answer=num(value),
                answer_value=value,
                data={"f": f, "g": g, "x": x},
            )
        coeffs = (a * c, a * d + b)
        return Draft(
            instruction=defs + r" Find \(fg(x)\). Simplify your answer.",
            prompt="",
            answer=f"fg(x) = {lin(*coeffs)}",
            answer_value=coeffs,
            data={"f": f, "g": g},
        )


@register
class InverseFunction(Generator):
    id = "algebra.functions.inverse"
    title = "Inverse functions"
    strand = STRAND
    topic = FUNC
    levels = {1: "f(x) = ax + b", 2: "f(x) = (ax + b) / c"}

    def build(self, level: int, rng: random.Random) -> Draft:
        a, b = rng.randint(2, 9), _nz(rng, 1, 12)
        top = f"x {'-' if b > 0 else '+'} {abs(b)}"
        if level == 1:
            fx = lin(a, b)
            inv = rf"\frac{{{top}}}{{{a}}}"
            value = (Fraction(1, a), Fraction(-b, a))
        else:
            c = rng.randint(2, 9)
            fx = rf"\frac{{{lin(a, b)}}}{{{c}}}"
            inv = rf"\frac{{{c}x {'-' if b > 0 else '+'} {abs(b)}}}{{{a}}}"
            value = (Fraction(c, a), Fraction(-b, a))
        return Draft(
            instruction=rf"\(f(x) = {fx}\). Find \(f^{{-1}}(x)\).",
            prompt="",
            answer=rf"f^{{-1}}(x) = {inv}",
            answer_value=value,
            data={"a": a, "b": b},
        )
