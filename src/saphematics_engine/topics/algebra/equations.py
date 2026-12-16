"""Equations, inequalities, simultaneous equations, quadratics and
rearranging formulae (Years 7 to 11).

Each solving method is its own generator. Equations are written backwards
from a chosen solution, so the answer is known exactly and is never a messy
decimal unless the level says so.
"""

from __future__ import annotations

import math
import random
from decimal import Decimal
from fractions import Fraction

from ...core import Draft, Generator
from ...fmt import PI, frac, join_list, num, poly, round_dp, terms
from ...registry import register
from .expressions import _nz, lin

STRAND = "Algebra"
LINEAR = "Linear equations"
INEQ = "Inequalities"
QUAD = "Quadratic equations"


def _var(rng: random.Random) -> str:
    return rng.choice("xyanmp")


def _eq_draft(lhs: str, rhs: str, v: str, x: Fraction, data: dict | None = None) -> Draft:
    return Draft(
        instruction="Solve",
        prompt=f"{lhs} = {rhs}",
        answer=f"{v} = {frac(x)}",
        answer_value=x,
        data=data or {"var": v},
    )


@register
class OneStepEquations(Generator):
    id = "algebra.equations.one_step"
    title = "Solving one-step equations"
    strand = STRAND
    topic = LINEAR
    levels = {1: "Adding or subtracting (x + 5 = 12)", 2: "Multiplying (4x = 28)", 3: "Dividing (x/3 = 7)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        v = _var(rng)
        x = rng.randint(1, 20)
        if level == 1:
            a = _nz(rng, 1, 20)
            if x + a <= 0:
                a = abs(a)
            return _eq_draft(lin(1, a, v), str(x + a), v, Fraction(x))
        a = rng.randint(2, 12)
        if level == 2:
            return _eq_draft(f"{a}{v}", str(a * x), v, Fraction(x))
        return _eq_draft(rf"\frac{{{v}}}{{{a}}}", str(x), v, Fraction(x * a))


@register
class TwoStepEquations(Generator):
    id = "algebra.equations.two_step"
    title = "Solving two-step equations"
    strand = STRAND
    topic = LINEAR
    levels = {
        1: "ax + b = c, positive whole-number answers",
        2: "Including subtraction and negative answers",
        3: "With a fraction, e.g. x/4 + 3 = 7",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        v = _var(rng)
        a = rng.randint(2, 9)
        if level == 1:
            x, b = rng.randint(1, 12), rng.randint(1, 20)
        else:
            x, b = _nz(rng, 1, 12), _nz(rng, 1, 20)
        if level < 3:
            return _eq_draft(lin(a, b, v), str(a * x + b), v, Fraction(x))
        lhs = rf"\frac{{{v}}}{{{a}}}" + (f" + {b}" if b > 0 else f" - {-b}")
        return _eq_draft(lhs, str(x + b), v, Fraction(a * x))


@register
class UnknownBothSides(Generator):
    id = "algebra.equations.unknown_both_sides"
    title = "Solving equations with the unknown on both sides"
    strand = STRAND
    topic = LINEAR
    levels = {1: "Positive whole-number answers", 2: "Negative answers", 3: "Fraction answers"}

    def build(self, level: int, rng: random.Random) -> Draft:
        v = _var(rng)
        # a x + b = c x + d  has solution  x = (d - b) / (a - c)
        if level == 3:
            a, c = rng.sample(range(1, 13), 2)
            if abs(a - c) < 2:
                a = c + 2 if c <= 10 else c - 2
            diff = a - c
            k = rng.choice([j for j in range(1, 12) if j % abs(diff)])
            x = Fraction(k * rng.choice([1, -1]), diff)
        else:
            a, c = rng.sample(range(1, 10), 2)
            x = Fraction(rng.randint(1, 12) * (1 if level == 1 else -1))
        b = rng.randint(-15, 15)
        d = (a - c) * x + b  # a whole number by construction
        return _eq_draft(lin(a, b, v), lin(c, int(d), v), v, x)


@register
class EquationsWithBrackets(Generator):
    id = "algebra.equations.brackets"
    title = "Solving equations with brackets"
    strand = STRAND
    topic = LINEAR
    levels = {1: "A bracket on one side, e.g. 3(x + 2) = 21", 2: "Brackets on both sides"}

    def build(self, level: int, rng: random.Random) -> Draft:
        v = _var(rng)
        x = _nz(rng, 1, 10)
        k, b = rng.randint(2, 9), _nz(rng, 1, 9)
        if x + b == 0:
            b = -b
        left = f"{k}({lin(1, b, v)})"
        if level == 1:
            return _eq_draft(left, str(k * (x + b)), v, Fraction(x))
        m = rng.choice([j for j in range(2, 10) if j != k])
        # k(x + b) = m(x + e). Choosing b = m j - x makes e = k j - x, both whole:
        # k(x + m j - x) = k m j = m(x + k j - x).
        js = [j for j in range(-4, 5) if m * j - x != 0 and k * j - x != 0]
        j = rng.choice(js)
        b, e = m * j - x, k * j - x
        left = f"{k}({lin(1, b, v)})"
        right = f"{m}({lin(1, e, v)})"
        return _eq_draft(left, right, v, Fraction(x))


def _ineq_answer(v: str, sym: str, bound: Fraction) -> str:
    return f"{v} {sym} {frac(bound)}"


FLIP = {"<": ">", ">": "<", r"\leq": r"\geq", r"\geq": r"\leq"}


@register
class SolveInequalities(Generator):
    id = "algebra.inequalities.solve"
    title = "Solving linear inequalities"
    strand = STRAND
    topic = INEQ
    levels = {
        1: "One step, e.g. x + 4 > 9",
        2: "Two steps, e.g. 3x - 2 ≤ 13",
        3: "Unknown on both sides",
        4: "Dividing by a negative number (the sign flips)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        v = _var(rng)
        sym = rng.choice(["<", ">", r"\leq", r"\geq"])
        bound = Fraction(_nz(rng, 1, 12))
        if level == 1:
            b = rng.randint(1, 15)
            lhs, rhs = lin(1, b, v), frac(bound + b)
        elif level == 2:
            a, b = rng.randint(2, 9), _nz(rng, 1, 15)
            lhs, rhs = lin(a, b, v), frac(a * bound + b)
        elif level == 3:
            c = rng.randint(1, 6)
            a = c + rng.randint(1, 5)
            b = _nz(rng, 1, 15)
            d = (a - c) * bound + b
            lhs, rhs = lin(a, b, v), lin(c, int(d), v)
        else:
            a, b = -rng.randint(2, 9), _nz(rng, 1, 15)
            lhs, rhs = lin(a, b, v), frac(a * bound + b)
            answer_sym = FLIP[sym]
            return Draft(
                instruction="Solve",
                prompt=f"{lhs} {sym} {rhs}",
                answer=_ineq_answer(v, answer_sym, bound),
                answer_value=(answer_sym, bound),
                data={"var": v},
            )
        return Draft(
            instruction="Solve",
            prompt=f"{lhs} {sym} {rhs}",
            answer=_ineq_answer(v, sym, bound),
            answer_value=(sym, bound),
            data={"var": v},
        )


@register
class DoubleInequalities(Generator):
    id = "algebra.inequalities.double"
    title = "Solving double inequalities"
    strand = STRAND
    topic = INEQ
    levels = {1: "e.g. 3 < x + 5 ≤ 9", 2: "e.g. -1 ≤ 2x + 3 < 11"}

    def build(self, level: int, rng: random.Random) -> Draft:
        v = _var(rng)
        lo = _nz(rng, 1, 8)
        hi = lo + rng.randint(2, 9)
        s1, s2 = rng.choice(["<", r"\leq"]), rng.choice(["<", r"\leq"])
        a = 1 if level == 1 else rng.randint(2, 6)
        b = _nz(rng, 1, 9)
        prompt = f"{a * lo + b} {s1} {lin(a, b, v)} {s2} {a * hi + b}"
        return Draft(
            instruction="Solve",
            prompt=prompt,
            answer=f"{lo} {s1} {v} {s2} {hi}",
            answer_value=(lo, s1, s2, hi),
            data={"var": v},
        )


@register
class IntegerSolutions(Generator):
    id = "algebra.inequalities.integer_solutions"
    title = "Listing integers that satisfy an inequality"
    strand = STRAND
    topic = INEQ
    levels = {1: "e.g. -3 < n ≤ 2", 2: "e.g. -5 ≤ 2n < 7"}

    def build(self, level: int, rng: random.Random) -> Draft:
        lo = rng.randint(-6, 2)
        hi = lo + rng.randint(2, 6)
        s1, s2 = rng.choice(["<", r"\leq"]), rng.choice(["<", r"\leq"])
        a = 1 if level == 1 else rng.randint(2, 3)
        if level == 1:
            left, right = lo, hi
        else:
            left, right = a * lo + rng.randint(0, a - 1), a * hi - rng.randint(0, a - 1)
        values = [
            n
            for n in range(lo - 2, hi + 3)
            if (left < a * n if s1 == "<" else left <= a * n) and (a * n < right if s2 == "<" else a * n <= right)
        ]
        middle = "n" if a == 1 else f"{a}n"
        return Draft(
            instruction=rf"\(n\) is an integer. List all the possible values of \(n\).",
            prompt=f"{left} {s1} {middle} {s2} {right}",
            answer=join_list(str(n) for n in values),
            answer_value=tuple(values),
            data={},
        )


@register
class SimultaneousEquations(Generator):
    id = "algebra.simultaneous.linear"
    title = "Solving linear simultaneous equations"
    strand = STRAND
    topic = "Simultaneous equations"
    levels = {
        1: "Add or subtract straight away (a coefficient already matches)",
        2: "Multiply one equation first",
        3: "Multiply both equations first",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        x, y = _nz(rng, 1, 9), _nz(rng, 1, 9)
        if level == 1:
            b = rng.randint(1, 6)
            a1, a2 = rng.sample(range(1, 8), 2)
            b1, b2 = b, b * rng.choice([1, -1])
        elif level == 2:
            # b2 is a multiple of b1, so multiplying one equation matches the y terms
            a1, b1 = rng.randint(1, 6), rng.randint(1, 6)
            k = rng.randint(2, 4)
            b2 = b1 * k * rng.choice([1, -1])
            a2 = rng.choice([j for j in range(1, 8) if j != a1 and j != a1 * k])
        else:
            # coefficients from 2, 3, 5, 7: no pair is a multiple of the other
            a1, a2 = rng.sample([2, 3, 5, 7], 2)
            b1, b2 = rng.sample([2, 3, 5, 7], 2)
            if a1 * b2 == a2 * b1:
                b1, b2 = b2, b1
            b2 *= rng.choice([1, -1])
        c1, c2 = a1 * x + b1 * y, a2 * x + b2 * y
        e1 = f"{terms([(a1, 'x'), (b1, 'y')])} = {c1}"
        e2 = f"{terms([(a2, 'x'), (b2, 'y')])} = {c2}"
        return Draft(
            instruction="Solve the simultaneous equations",
            prompt=rf"\begin{{aligned}} {e1} \\ {e2} \end{{aligned}}",
            answer=f"x = {x},\\quad y = {y}",
            answer_value=(x, y),
            data={"eq": ((a1, b1, c1), (a2, b2, c2))},
        )


@register
class QuadraticByFactorising(Generator):
    id = "algebra.quadratics.solve_factorising"
    title = "Solving quadratic equations by factorising"
    strand = STRAND
    topic = QUAD
    levels = {
        1: "x² + bx + c = 0",
        2: "x² + bx = 0 (a common factor)",
        3: "ax² + bx + c = 0",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        v = _var(rng)
        if level == 1:
            r1, r2 = rng.sample([k for k in range(-10, 11) if k], 2)
            coeffs, roots = [1, -(r1 + r2), r1 * r2], [Fraction(r1), Fraction(r2)]
        elif level == 2:
            r = _nz(rng, 1, 12)
            coeffs, roots = [1, -r, 0], [Fraction(0), Fraction(r)]
        else:
            p = rng.choice([2, 3, 5])
            q = rng.choice([k for k in range(-7, 8) if k and math.gcd(k, p) == 1])
            r = _nz(rng, 1, 8)
            # (p x - q)(x - r) = 0
            coeffs, roots = [p, -(q + p * r), q * r], [Fraction(q, p), Fraction(r)]
        roots = sorted(set(roots))
        return Draft(
            instruction="Solve",
            prompt=f"{poly(coeffs, v)} = 0",
            answer=join_list(f"{v} = {frac(r)}" for r in roots),
            answer_value=tuple(roots),
            data={"var": v},
        )


def _qf_roots(a: int, b: int, c: int) -> tuple[Decimal, Decimal]:
    disc = Decimal(b * b - 4 * a * c)
    s = disc.sqrt()
    return ((-b - s) / (2 * a), (-b + s) / (2 * a))


def _non_square_disc(rng: random.Random, a_choices) -> tuple[int, int, int]:
    a = rng.choice(a_choices)
    for b in rng.sample(range(-9, 10), 19):
        cs = [c for c in range(-9, 10) if c and b * b - 4 * a * c > 0 and math.isqrt(b * b - 4 * a * c) ** 2 != b * b - 4 * a * c]
        if cs:
            return a, b, rng.choice(cs)
    return a, 1, -1  # 1 + 4a is never a square for a in 1..5 except 2 (9): handled by caller


@register
class QuadraticFormula(Generator):
    id = "algebra.quadratics.formula"
    title = "Solving quadratics with the formula"
    strand = STRAND
    topic = QUAD
    levels = {
        1: "a = 1, answers to 2 decimal places",
        2: "a is not 1, answers to 2 decimal places",
        3: "Exact answers in surd form",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        v = _var(rng)
        a, b, c = _non_square_disc(rng, [1] if level == 1 else [2, 3, 4, 5] if level == 2 else [1, 2])
        disc = b * b - 4 * a * c
        if level < 3:
            r1, r2 = (round_dp(r, 2) for r in _qf_roots(a, b, c))
            answer = f"{v} = {num(r1)},\\quad {v} = {num(r2)}"
            value = (r1, r2)
        else:
            # (-b ± sqrt(disc)) / 2a, simplified: sqrt(disc) = k sqrt(m)
            k = max(j for j in range(1, math.isqrt(disc) + 1) if disc % (j * j) == 0)
            m = disc // (k * k)
            g = math.gcd(math.gcd(abs(b), k), 2 * a)
            top_b, top_k, den = -b // g, k // g, 2 * a // g
            surd = (f"{top_k}" if top_k != 1 else "") + rf"\sqrt{{{m}}}"
            top = (f"{top_b} \\pm {surd}" if top_b else rf"\pm {surd}")
            answer = f"{v} = " + (top if den == 1 else rf"\frac{{{top}}}{{{den}}}")
            value = (top_b, top_k, m, den)
        return Draft(
            instruction="Solve" + (". Give your answers to 2 decimal places." if level < 3 else ". Give your answers in surd form."),
            prompt=f"{poly([a, b, c], v)} = 0",
            answer=answer,
            answer_value=value,
            data={"a": a, "b": b, "c": c, "var": v},
        )


@register
class CompletingTheSquare(Generator):
    id = "algebra.quadratics.complete_square"
    title = "Completing the square"
    strand = STRAND
    topic = QUAD
    levels = {
        1: "x² + bx + c with b even",
        2: "x² + bx + c with b odd (fractions)",
        3: "ax² + bx + c, taking out a factor first",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        v = "x"
        a = 1 if level < 3 else rng.randint(2, 4)
        if level == 2:
            p = Fraction(_nz(rng, 1, 5) * 2 - (1 if rng.random() < 0.5 else -1), 2)
        else:
            p = Fraction(_nz(rng, 1, 7))
        q = Fraction(_nz(rng, 1, 15)) if level != 2 else Fraction(_nz(rng, 1, 30), 4)
        # a(x + p)^2 + q = a x^2 + 2ap x + (a p^2 + q)
        b, c = 2 * a * p, a * p * p + q
        if level == 2:
            c = Fraction(math.floor(c)) if c.denominator != 1 else c
            q = c - p * p
        sign = "+" if p > 0 else "-"
        sq = rf"\left({v} {sign} {frac(abs(p))}\right)^{{2}}"
        answer = (str(a) if a > 1 else "") + sq + (f" + {frac(q)}" if q > 0 else f" - {frac(-q)}" if q < 0 else "")
        return Draft(
            instruction=r"Write in the form \(a(x + p)^{2} + q\)" if a > 1 else r"Write in the form \((x + p)^{2} + q\)",
            prompt=poly([a, b, c], v),
            answer=answer,
            answer_value=(a, p, q),
            data={},
        )


@register
class RearrangeFormulae(Generator):
    id = "algebra.formulae.rearrange"
    title = "Changing the subject of a formula"
    strand = STRAND
    topic = "Formulae"
    levels = {
        1: "One step, e.g. y = x + 5",
        2: "Two steps, e.g. y = 3x - 4",
        3: "With a power or root, e.g. A = 3r²",
        4: "Subject appears twice, e.g. y = (x + 2)/(x - 3)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        subj, other = rng.choice([("x", "y"), ("r", "A"), ("t", "s"), ("m", "k"), ("a", "b")])
        a, b = rng.randint(2, 9), rng.randint(1, 12)
        if level == 1:
            if rng.random() < 0.5:
                formula, answer = f"{other} = {subj} + {b}", f"{subj} = {other} - {b}"
            else:
                formula, answer = f"{other} = {a}{subj}", rf"{subj} = \frac{{{other}}}{{{a}}}"
        elif level == 2:
            sign = rng.choice([1, -1])
            formula = f"{other} = {terms([(a, subj), (sign * b, '')])}"
            top = f"{other} {'-' if sign > 0 else '+'} {b}"
            answer = rf"{subj} = \frac{{{top}}}{{{a}}}"
        elif level == 3:
            if rng.random() < 0.5:
                formula = f"{other} = {a}{subj}^{{2}}"
                answer = rf"{subj} = \sqrt{{\frac{{{other}}}{{{a}}}}}"
            else:
                formula = rf"{other} = \sqrt{{{subj} + {b}}}"
                answer = rf"{subj} = {other}^{{2}} - {b}"
        else:
            c = rng.randint(1, 9)
            formula = rf"{other} = \frac{{{subj} + {b}}}{{{subj} - {c}}}"
            # y(x - c) = x + b -> x(y - 1) = cy + b
            answer = rf"{subj} = \frac{{{c}{other} + {b}}}{{{other} - 1}}"
        return Draft(
            instruction=rf"Make \({subj}\) the subject of the formula.",
            prompt=formula,
            answer=answer,
            answer_value=answer,
            data={"subject": subj, "other": other},
        )
