"""Surds (Higher tier, Years 10 and 11).

Simplifying, adding, multiplying and rationalising are separate generators.
Every surd is built as a whole number times the square root of a square-free
number, so the simplest form is known before the question is written.
"""

from __future__ import annotations

import math
import random

from ...core import Draft, Generator
from ...fmt import terms
from ...registry import register

STRAND = "Number"
TOPIC = "Surds"
SQUARE_FREE_SMALL = [2, 3, 5, 6, 7]
SQUARE_FREE = [2, 3, 5, 6, 7, 10, 11, 13, 14, 15]


def root(n: int) -> str:
    return rf"\sqrt{{{n}}}"


def simplify_root(n: int) -> tuple[int, int]:
    """sqrt(n) = a*sqrt(b) with b square-free."""
    a = 1
    for k in range(math.isqrt(n), 1, -1):
        if n % (k * k) == 0:
            a = k
            break
    return a, n // (a * a)


def surd_sum(whole: int, coef: int, b: int) -> str:
    """whole + coef*sqrt(b), e.g. '3 - 2\\sqrt{5}'."""
    if b == 1:
        return terms([(whole + coef, "")])
    return terms([(whole, ""), (coef, root(b))])


@register
class SimplifySurds(Generator):
    id = "number.surds.simplify"
    title = "Simplifying surds"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Small square factors (4, 9, 16, 25)",
        2: "Larger square factors (up to 100)",
        3: "With a number in front (e.g. 3√20)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        a = rng.randint(2, 5) if level != 2 else rng.randint(2, 10)
        b = rng.choice(SQUARE_FREE_SMALL if level == 1 else SQUARE_FREE)
        k = rng.randint(2, 5) if level == 3 else 1
        n = a * a * b
        prompt = (f"{k}" if k > 1 else "") + root(n)
        return Draft(
            instruction="Simplify fully.",
            prompt=prompt,
            answer=surd_sum(0, k * a, b),
            answer_value=(k * a, b),
            data={"k": k, "n": n},
        )


@register
class AddSubtractSurds(Generator):
    id = "number.surds.add_subtract"
    title = "Adding and subtracting surds"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Like surds (e.g. 3√2 + 5√2)",
        2: "One surd needs simplifying first",
        3: "Both surds need simplifying first",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        b = rng.choice(SQUARE_FREE_SMALL)
        p, q = rng.randint(1, 6), rng.randint(1, 6)
        sa = rng.randint(2, 5) if level >= 3 else 1  # square factor inside each root
        sb = rng.randint(2, 5) if level >= 2 else 1
        op = rng.choice("+-")
        total_p, total_q = p * sa, q * sb
        if op == "-" and total_p <= total_q:
            op = "+"
        ans = total_p + total_q if op == "+" else total_p - total_q

        def show(c: int, s: int) -> str:
            return (str(c) if c > 1 else "") + root(s * s * b)

        return Draft(
            instruction="Simplify fully.",
            prompt=f"{show(p, sa)} {op} {show(q, sb)}",
            answer=surd_sum(0, ans, b),
            answer_value=(ans, b),
            data={"b": b},
        )


@register
class MultiplySurds(Generator):
    id = "number.surds.multiply"
    title = "Multiplying surds and expanding brackets"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Multiplying two roots, then simplifying",
        2: "Expanding (a + √b)(c + √b)",
        3: "Expanding (a + √b)(c - √b)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            b = rng.choice(SQUARE_FREE_SMALL)
            # sqrt(b*x) * sqrt(b*y*y) = b*y*sqrt(x); b*x is never a square
            x = rng.choice([k for k in (1, 2, 3, 5) if k != b])
            y = rng.randint(1, 4)
            m, n = b * x, b * y * y
            if m == n:
                n = b * (y + 1) ** 2
            a, rest = simplify_root(m * n)
            return Draft(
                instruction="Simplify fully.",
                prompt=rf"{root(m)} \times {root(n)}",
                answer=surd_sum(0, a, rest),
                answer_value=(a, rest),
                data={"m": m, "n": n},
            )
        b = rng.choice(SQUARE_FREE)
        p, q = rng.randint(1, 9), rng.randint(1, 9)
        if level == 2:
            whole, coef = p * q + b, p + q
            prompt = rf"\left({p} + {root(b)}\right)\left({q} + {root(b)}\right)"
        else:
            whole, coef = p * q - b, q - p
            prompt = rf"\left({p} + {root(b)}\right)\left({q} - {root(b)}\right)"
        return Draft(
            instruction="Expand and simplify.",
            prompt=prompt,
            answer=surd_sum(whole, coef, b),
            answer_value=(whole, coef, b),
            data={"p": p, "q": q, "b": b},
        )


@register
class RationaliseDenominator(Generator):
    id = "number.surds.rationalise"
    title = "Rationalising the denominator"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "a / √b",
        2: "a / (c√b)",
        3: "a / (p + √b), using the conjugate",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        b = rng.choice(SQUARE_FREE)
        a = rng.randint(1, 12)
        if level == 1:
            whole, coef, den = 0, a, b
            prompt = rf"\frac{{{a}}}{{{root(b)}}}"
        elif level == 2:
            c = rng.randint(2, 5)
            whole, coef, den = 0, a, c * b
            prompt = rf"\frac{{{a}}}{{{c}{root(b)}}}"
        else:
            p = rng.choice([k for k in range(1, 8) if k * k != b])
            whole, coef, den = a * p, -a, p * p - b
            prompt = rf"\frac{{{a}}}{{{p} + {root(b)}}}"
        g = math.gcd(math.gcd(whole, coef), den)
        whole, coef, den = whole // g, coef // g, den // g
        if den < 0:
            whole, coef, den = -whole, -coef, -den
        top = surd_sum(whole, coef, b)
        answer = top if den == 1 else rf"\frac{{{top}}}{{{den}}}"
        return Draft(
            instruction="Rationalise the denominator. Simplify your answer.",
            prompt=prompt,
            answer=answer,
            answer_value=(whole, coef, b, den),
            data={"a": a, "b": b},
        )
