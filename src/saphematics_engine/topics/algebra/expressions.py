"""Algebraic expressions: simplifying, substituting, expanding, factorising,
index laws and algebraic fractions (Years 7 to 11).

Expanding and factorising are separate generators for single brackets, double
brackets and the difference of two squares, so a level never switches to a
new method. Expressions are built from their factorised form, so the answer
is known exactly.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction
from functools import reduce

from ...core import Draft, Generator
from ...fmt import coef_term, frac, monomial, mx, poly, signed, terms
from ...registry import register

STRAND = "Algebra"
EXPR = "Expressions"
EXPAND = "Expanding brackets"
FACT = "Factorising"


def _nz(rng: random.Random, lo: int, hi: int) -> int:
    return rng.randint(lo, hi) * rng.choice([-1, 1])


def _letter(rng: random.Random) -> str:
    return rng.choice("xyabmnpt")


def lin(a: int, b: int, v: str = "x") -> str:
    """'ax + b' for use inside brackets."""
    return poly([a, b], v)


@register
class CollectLikeTerms(Generator):
    id = "algebra.expressions.collect_like_terms"
    title = "Simplifying by collecting like terms"
    strand = STRAND
    topic = EXPR
    levels = {
        1: "One letter, adding only",
        2: "One letter, adding and subtracting",
        3: "Two letters",
        4: "Including squared terms (x² and x)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level <= 2:
            v = _letter(rng)
            bodies = [v]
        elif level == 3:
            bodies = sorted(rng.sample("abcxyz", 2))
        else:
            v = rng.choice("xyab")
            bodies = [f"{v}^{{2}}", v]
        pieces = []  # (coef, body)
        totals = {}
        for body in bodies:
            n = 3 if len(bodies) == 1 else 2
            coefs = [rng.randint(1, 9) for _ in range(n)]
            if level >= 2:
                for i in range(1, n):
                    if rng.random() < 0.5:
                        coefs[i] = -coefs[i]
                if sum(coefs) == 0:
                    coefs[0] += 1
            totals[body] = sum(coefs)
            pieces += [(c, body) for c in coefs]
        rng.shuffle(pieces)
        # the first printed term is positive, as in textbooks
        first = next(i for i, (c, _) in enumerate(pieces) if c > 0)
        pieces.insert(0, pieces.pop(first))
        answer = terms((totals[b], b) for b in bodies)
        return Draft(
            instruction="Simplify",
            prompt=terms(pieces),
            answer=answer,
            answer_value=tuple(sorted(totals.items())),
            data={},
        )


@register
class SimplifyProducts(Generator):
    id = "algebra.expressions.simplify_products"
    title = "Simplifying products (e.g. 3a × 4b)"
    strand = STRAND
    topic = EXPR
    levels = {1: "Different letters", 2: "The same letter (gives a power)", 3: "Three terms"}

    def build(self, level: int, rng: random.Random) -> Draft:
        k = 3 if level == 3 else 2
        coefs = [rng.randint(2, 9) for _ in range(k)]
        if level == 1:
            letters = sorted(rng.sample("abcmnpxy", 2))
        elif level == 2:
            letters = [rng.choice("abmnpxy")] * 2
        else:
            pair = sorted(rng.sample("abmnxy", 2))
            letters = [pair[0], pair[1], rng.choice(pair)]
        prompt = r" \times ".join(f"{c}{v}" for c, v in zip(coefs, letters))
        powers: dict[str, int] = {}
        for v in sorted(letters):
            powers[v] = powers.get(v, 0) + 1
        total = math.prod(coefs)
        answer = f"{total}{monomial(powers)}"
        return Draft(instruction="Simplify", prompt=prompt, answer=answer, answer_value=(total, tuple(powers.items())), data={})


@register
class Substitution(Generator):
    id = "algebra.expressions.substitution"
    title = "Substituting into expressions"
    strand = STRAND
    topic = EXPR
    levels = {
        1: "One letter, positive whole numbers",
        2: "Two letters",
        3: "Expressions with a squared term",
        4: "Negative values",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level in (1, 2, 3):
            vals = {"x": rng.randint(1, 10), "y": rng.randint(1, 10)}
        else:
            vals = {"x": _nz(rng, 1, 6), "y": _nz(rng, 1, 6)}
            vals["x"] = -abs(vals["x"])
        a, b, c = rng.randint(2, 9), rng.randint(1, 20), rng.randint(2, 9)
        if level == 1:
            expr, value = terms([(a, "x"), (b, "")]), a * vals["x"] + b
            used = ["x"]
        elif level == 2:
            sign = rng.choice([-1, 1])
            expr, value = terms([(a, "x"), (sign * c, "y")]), a * vals["x"] + sign * c * vals["y"]
            used = ["x", "y"]
        else:
            form = rng.randrange(3)
            x, y = vals["x"], vals["y"]
            if form == 0:
                expr, value = terms([(1, "x^{2}"), (a, "x")]), x * x + a * x
                used = ["x"]
            elif form == 1:
                expr, value = terms([(a, "x^{2}"), (-b, "")]), a * x * x - b
                used = ["x"]
            else:
                expr, value = terms([(c, "xy"), (1, "y^{2}")]), c * x * y + y * y
                used = ["x", "y"]
        given = ", ".join(f"{v} = {vals[v]}" for v in used)
        return Draft(
            instruction=rf"Work out the value when \({given}\).",
            prompt=expr,
            answer=str(value),
            answer_value=value,
            data={v: vals[v] for v in used},
        )


@register
class ExpandSingleBracket(Generator):
    id = "algebra.expand.single_bracket"
    title = "Expanding a single bracket"
    strand = STRAND
    topic = EXPAND
    levels = {
        1: "A number outside, e.g. 3(x + 4)",
        2: "Negative numbers, e.g. -2(x - 5)",
        3: "A letter outside, e.g. x(x + 3)",
        4: "Expand two brackets and simplify, e.g. 3(x + 2) + 2(x - 1)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        v = rng.choice("xyamnp")
        if level == 1:
            k, a, b = rng.randint(2, 9), rng.randint(1, 5), rng.randint(1, 12)
            prompt, coeffs = f"{k}({lin(a, b, v)})", [k * a, k * b]
        elif level == 2:
            k, a, b = _nz(rng, 2, 9), rng.randint(1, 5), _nz(rng, 1, 12)
            if k > 0 and b > 0:
                b = -b
            prompt, coeffs = f"{k}({lin(a, b, v)})", [k * a, k * b]
        elif level == 3:
            k, a, b = rng.randint(1, 5), rng.randint(1, 5), _nz(rng, 1, 12)
            outside = f"{k if k > 1 else ''}{v}"
            prompt, coeffs = f"{outside}({lin(a, b, v)})", [k * a, k * b, 0]
        else:
            k1, k2 = rng.randint(2, 6), _nz(rng, 2, 6)
            a1, b1, a2, b2 = rng.randint(1, 3), _nz(rng, 1, 9), rng.randint(1, 3), _nz(rng, 1, 9)
            if k1 * a1 + k2 * a2 == 0:
                a2 += 1
            sign = "+" if k2 > 0 else "-"
            prompt = f"{k1}({lin(a1, b1, v)}) {sign} {abs(k2)}({lin(a2, b2, v)})"
            coeffs = [k1 * a1 + k2 * a2, k1 * b1 + k2 * b2]
        return Draft(
            instruction="Expand and simplify" if level == 4 else "Expand",
            prompt=prompt,
            answer=poly(coeffs, v),
            answer_value=tuple(coeffs),
            data={"var": v},
        )


@register
class FactoriseSingleBracket(Generator):
    id = "algebra.factorise.common_factor"
    title = "Factorising into a single bracket"
    strand = STRAND
    topic = FACT
    levels = {
        1: "A number common factor, e.g. 6x + 9",
        2: "A letter common factor, e.g. x² + 5x",
        3: "A number and a letter, e.g. 6x² + 9x",
        4: "Two letters, e.g. 6xy + 9x",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        v = rng.choice("xyamnp")
        a = rng.randint(1, 9)
        b = rng.choice([k for k in range(1, 13) if math.gcd(k, a) == 1])
        if rng.random() < 0.4:
            b = -b
        k = rng.randint(2, 9) if level in (1, 3, 4) else 1
        if level == 1:
            if a == 1 and k == 1:
                a = 2
            outside, inside = str(k), lin(a, b, v)
            expanded = terms([(k * a, v), (k * b, "")])
        elif level == 2:
            outside, inside = v, lin(a, b, v)
            expanded = terms([(a, f"{v}^{{2}}"), (b, v)])
        elif level == 3:
            outside, inside = f"{k}{v}", lin(a, b, v)
            expanded = terms([(k * a, f"{v}^{{2}}"), (k * b, v)])
        else:
            w = rng.choice([c for c in "xyab" if c != v])
            first, second = sorted([v, w])
            outside = f"{k}{first}"
            inside = terms([(a, second), (b, "")])
            expanded = terms([(k * a, first + second), (k * b, first)])
        return Draft(
            instruction="Factorise fully",
            prompt=expanded,
            answer=f"{outside}({inside})",
            answer_value=(outside, inside),
            data={"var": v},
        )


@register
class ExpandDoubleBrackets(Generator):
    id = "algebra.expand.double_brackets"
    title = "Expanding double brackets"
    strand = STRAND
    topic = EXPAND
    levels = {
        1: "(x + a)(x + b) with positive numbers",
        2: "(x + a)(x - b) with negative numbers",
        3: "Squaring a bracket, e.g. (x - 3)²",
        4: "(ax + b)(cx + d)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        v = rng.choice("xyamnp")
        if level == 1:
            p, q, m, n = 1, rng.randint(1, 12), 1, rng.randint(1, 12)
        elif level == 2:
            p, q, m, n = 1, _nz(rng, 1, 12), 1, _nz(rng, 1, 12)
            if q > 0 and n > 0:
                n = -n
        elif level == 3:
            p, q = 1, _nz(rng, 1, 12)
            m, n = p, q
        else:
            p, m = rng.randint(2, 5), rng.randint(1, 5)
            q, n = _nz(rng, 1, 9), _nz(rng, 1, 9)
        coeffs = [p * m, p * n + q * m, q * n]
        if level == 3:
            prompt = f"({lin(p, q, v)})^{{2}}"
        else:
            prompt = f"({lin(p, q, v)})({lin(m, n, v)})"
        return Draft(
            instruction="Expand and simplify",
            prompt=prompt,
            answer=poly(coeffs, v),
            answer_value=tuple(coeffs),
            data={"var": v, "p": p, "q": q, "m": m, "n": n},
        )


@register
class ExpandTripleBrackets(Generator):
    id = "algebra.expand.triple_brackets"
    title = "Expanding triple brackets"
    strand = STRAND
    topic = EXPAND
    levels = {1: "Positive numbers", 2: "Including negative numbers", 3: "Including a bracket like (2x + 1)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        roots = [rng.randint(1, 6) for _ in range(3)] if level == 1 else [_nz(rng, 1, 6) for _ in range(3)]
        leads = [1, 1, rng.randint(2, 3) if level == 3 else 1]
        coeffs = [1]
        for a, b in zip(leads, roots):
            # multiply the polynomial so far by (a x + b)
            new = [0] * (len(coeffs) + 1)
            for i, c in enumerate(coeffs):
                new[i] += c * a
                new[i + 1] += c * b
            coeffs = new
        prompt = "".join(f"({lin(a, b)})" for a, b in zip(leads, roots))
        return Draft(
            instruction="Expand and simplify",
            prompt=prompt,
            answer=poly(coeffs),
            answer_value=tuple(coeffs),
            data={"roots": tuple(roots), "leads": tuple(leads)},
        )


def _bracket_pair(p: int, q: int, m: int, n: int, v: str) -> str:
    """(px + q)(mx + n), with the brackets in a fixed order so answers match."""
    first, second = sorted([(p, q), (m, n)], key=lambda t: (t[0], t[1]))
    return f"({lin(first[0], first[1], v)})({lin(second[0], second[1], v)})"


@register
class FactoriseQuadratic(Generator):
    id = "algebra.factorise.quadratic"
    title = "Factorising quadratics into double brackets"
    strand = STRAND
    topic = FACT
    levels = {
        1: "x² + bx + c with positive numbers",
        2: "x² + bx + c with negative numbers",
        3: "ax² + bx + c where a is not 1",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        v = rng.choice("xyamnp")
        if level == 1:
            p, q, m, n = 1, rng.randint(1, 10), 1, rng.randint(1, 10)
        elif level == 2:
            p, q, m, n = 1, _nz(rng, 1, 10), 1, _nz(rng, 1, 10)
            if q > 0 and n > 0:
                n = -n
        else:
            p, m = rng.choice([(2, 1), (3, 1), (2, 3), (5, 1), (3, 2), (4, 1)])
            q = rng.choice([k for k in range(-7, 8) if k and math.gcd(k, p) == 1])
            n = rng.choice([k for k in range(-7, 8) if k and math.gcd(k, m) == 1])
        coeffs = [p * m, p * n + q * m, q * n]
        return Draft(
            instruction="Factorise",
            prompt=poly(coeffs, v),
            answer=_bracket_pair(p, q, m, n, v),
            answer_value=tuple(sorted([(p, q), (m, n)])),
            data={"var": v},
        )


@register
class DifferenceOfTwoSquares(Generator):
    id = "algebra.factorise.difference_of_two_squares"
    title = "Factorising the difference of two squares"
    strand = STRAND
    topic = FACT
    levels = {1: "x² - a²", 2: "a²x² - b²", 3: "Take out a common factor first, e.g. 2x² - 18"}

    def build(self, level: int, rng: random.Random) -> Draft:
        v = rng.choice("xyamnp")
        a = rng.randint(1, 12)
        p = 1 if level != 2 else rng.randint(2, 6)
        if level == 2 and math.gcd(p, a) > 1:
            a = next(k for k in range(a, a + 7) if math.gcd(p, k) == 1)
        k = rng.randint(2, 5) if level == 3 else 1
        expr = terms([(k * p * p, f"{v}^{{2}}"), (-k * a * a, "")])
        brackets = f"({lin(p, -a, v)})({lin(p, a, v)})"
        answer = (str(k) if k > 1 else "") + brackets
        return Draft(instruction="Factorise fully", prompt=expr, answer=answer, answer_value=(k, p, a), data={"var": v})


class _AlgebraIndex(Generator):
    strand = STRAND
    topic = "Index laws"


@register
class AlgebraIndexMultiply(_AlgebraIndex):
    id = "algebra.indices.multiply"
    title = "Index laws in algebra: multiplying"
    levels = {1: "One letter, e.g. x³ × x⁴", 2: "With numbers in front, e.g. 3x³ × 4x²", 3: "Two letters, e.g. 2x²y × 5xy³"}

    def build(self, level: int, rng: random.Random) -> Draft:
        v = rng.choice("xyabmn")
        a, b = rng.randint(2, 9), rng.randint(2, 9)
        c1, c2 = (1, 1) if level == 1 else (rng.randint(2, 9), rng.randint(2, 9))
        if level < 3:
            left, right = monomial({v: a}), monomial({v: b})
            powers = {v: a + b}
        else:
            w = rng.choice([c for c in "xyab" if c != v])
            v, w = sorted([v, w])
            e, f = rng.randint(1, 5), rng.randint(1, 5)
            left, right = monomial({v: a, w: e}), monomial({v: b, w: f})
            powers = {v: a + b, w: e + f}
        show = lambda c: "" if c == 1 else str(c)  # noqa: E731
        return Draft(
            instruction="Simplify",
            prompt=rf"{show(c1)}{left} \times {show(c2)}{right}",
            answer=f"{show(c1 * c2)}{monomial(powers)}",
            answer_value=(c1 * c2, tuple(powers.items())),
            data={},
        )


@register
class AlgebraIndexDivide(_AlgebraIndex):
    id = "algebra.indices.divide"
    title = "Index laws in algebra: dividing"
    levels = {1: "One letter, e.g. x⁷ ÷ x³", 2: "With numbers in front, e.g. 12x⁷ ÷ 3x²", 3: "Two letters"}

    def build(self, level: int, rng: random.Random) -> Draft:
        v = rng.choice("xyabmn")
        b, ans = rng.randint(1, 8), rng.randint(1, 8)
        a = b + ans
        c2, q = (1, 1) if level == 1 else (rng.randint(2, 9), rng.randint(2, 9))
        c1 = c2 * q
        if level < 3:
            top, bottom, powers = monomial({v: a}), monomial({v: b}), {v: ans}
        else:
            w = rng.choice([c for c in "xyab" if c != v])
            v, w = sorted([v, w])
            f, g = rng.randint(1, 4), rng.randint(1, 4)
            top, bottom = monomial({v: a, w: f + g}), monomial({v: b, w: f})
            powers = {v: ans, w: g}
        show = lambda c: "" if c == 1 else str(c)  # noqa: E731
        return Draft(
            instruction="Simplify",
            prompt=rf"{show(c1)}{top} \div {show(c2)}{bottom}",
            answer=f"{show(q)}{monomial(powers)}",
            answer_value=(q, tuple(powers.items())),
            data={},
        )


@register
class AlgebraIndexPower(_AlgebraIndex):
    id = "algebra.indices.power_of_power"
    title = "Index laws in algebra: raising to a power"
    levels = {1: "e.g. (x³)⁴", 2: "With a number in front, e.g. (2x³)⁴"}

    def build(self, level: int, rng: random.Random) -> Draft:
        v = rng.choice("xyabmn")
        a, n = rng.randint(2, 6), rng.randint(2, 4)
        c = 1 if level == 1 else rng.randint(2, 5)
        inner = ("" if c == 1 else str(c)) + monomial({v: a})
        coef = c**n
        return Draft(
            instruction="Simplify",
            prompt=f"({inner})^{{{n}}}",
            answer=("" if coef == 1 else str(coef)) + monomial({v: a * n}),
            answer_value=(coef, a * n),
            data={},
        )


@register
class SimplifyAlgebraicFractions(Generator):
    id = "algebra.fractions.simplify"
    title = "Simplifying algebraic fractions"
    strand = STRAND
    topic = "Algebraic fractions"
    levels = {
        1: "Quadratic over linear, e.g. (x² + 5x + 6)/(x + 2)",
        2: "Quadratic over quadratic",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        shared, a, b = rng.sample([k for k in range(-7, 8) if k], 3)
        top = [1, shared + a, shared * a]
        if level == 1:
            bottom = [1, shared]
            answer = lin(1, a)
        else:
            bottom = [1, shared + b, shared * b]
            answer = rf"\frac{{{lin(1, a)}}}{{{lin(1, b)}}}"
        return Draft(
            instruction="Simplify fully",
            prompt=rf"\frac{{{poly(top)}}}{{{poly(bottom)}}}",
            answer=answer,
            answer_value=(a, b if level == 2 else None),
            data={"shared": shared},
        )


def _over(top: list[int], bottom: str) -> str:
    """A single fraction, with a leading minus taken outside: -\frac{4x + 11}{9}."""
    if top[0] < 0 or (top[0] == 0 and top[1] < 0):
        return rf"-\frac{{{poly([-t for t in top])}}}{{{bottom}}}"
    return rf"\frac{{{poly(top)}}}{{{bottom}}}"


@register
class AddAlgebraicFractions(Generator):
    id = "algebra.fractions.add_subtract"
    title = "Adding and subtracting algebraic fractions"
    strand = STRAND
    topic = "Algebraic fractions"
    levels = {1: "Number denominators, e.g. x/3 + x/4", 2: "Letter denominators, e.g. 2/(x + 1) + 3/(x - 2)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        op = rng.choice("+-")
        s = 1 if op == "+" else -1
        if level == 1:
            d1, d2 = rng.sample(range(2, 10), 2)
            a1, a2 = rng.randint(1, 5), rng.randint(1, 5)
            b1, b2 = _nz(rng, 1, 5), _nz(rng, 1, 5)
            l = math.lcm(d1, d2)
            top = [a1 * (l // d1) + s * a2 * (l // d2), b1 * (l // d1) + s * b2 * (l // d2)]
            g = reduce(math.gcd, [abs(t) for t in top] + [l])
            top, l = [t // g for t in top], l // g
            prompt = rf"\frac{{{lin(a1, b1)}}}{{{d1}}} {op} \frac{{{lin(a2, b2)}}}{{{d2}}}"
            answer = poly(top) if l == 1 else _over(top, str(l))
            value = (tuple(top), (l,))
        else:
            p, q = rng.sample([k for k in range(-6, 7) if k], 2)
            m, n = rng.randint(1, 6), rng.randint(1, 6)
            # m/(x+p) +- n/(x+q) = (m(x+q) +- n(x+p)) / ((x+p)(x+q))
            top = [m + s * n, m * q + s * n * p]
            prompt = rf"\frac{{{m}}}{{{lin(1, p)}}} {op} \frac{{{n}}}{{{lin(1, q)}}}"
            answer = _over(top, f"({lin(1, p)})({lin(1, q)})")
            value = (tuple(top), (p, q))
        return Draft(instruction="Write as a single fraction in its simplest form", prompt=prompt, answer=answer, answer_value=value, data={})


# keep the helpers importable for other algebra modules
__all__ = ["lin", "_nz", "coef_term", "frac", "mx", "signed", "Fraction"]
