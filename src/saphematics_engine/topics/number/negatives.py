"""Negative numbers (Year 7).

Adding and subtracting is kept apart from multiplying and dividing. Levels add
one new kind of sign step at a time, using whole numbers only.
"""

from __future__ import annotations

import random

from ...core import Draft, Generator
from ...fmt import num, signed
from ...registry import register

STRAND = "Number"
TOPIC = "Negative numbers"


def _nz(rng: random.Random, lo: int, hi: int) -> int:
    """Non-zero integer with absolute value in [lo, hi], random sign."""
    return rng.randint(lo, hi) * rng.choice([-1, 1])


@register
class AddSubtractNegatives(Generator):
    id = "number.negatives.add_subtract"
    title = "Adding and subtracting negative numbers"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Subtracting past zero (e.g. 3 - 8)",
        2: "Starting from a negative number (e.g. -4 + 9, -3 - 5)",
        3: "Adding a negative number (e.g. 5 + (-8))",
        4: "Subtracting a negative number (e.g. -3 - (-7))",
        5: "Mixed, with numbers up to 50",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        hi = 50 if level == 5 else 12
        op = "+"
        if level == 1:
            a = rng.randint(1, 10)
            b = rng.randint(a + 1, 20)
            op = "-"
        elif level == 2:
            a, b, op = -rng.randint(1, 12), rng.randint(1, 12), rng.choice("+-")
        elif level == 3:
            a, b = _nz(rng, 1, hi), -rng.randint(1, hi)
        elif level == 4:
            a, b, op = _nz(rng, 1, hi), -rng.randint(1, hi), "-"
        else:
            a, b, op = _nz(rng, 1, hi), _nz(rng, 1, hi), rng.choice("+-")
            if a > 0 and b > 0:
                b = -b
        ans = a + b if op == "+" else a - b
        return Draft(
            prompt=f"{num(a)} {op} {signed(b)}",
            answer=num(ans),
            answer_value=ans,
            data={"a": a, "b": b, "op": op},
        )


@register
class MultiplyDivideNegatives(Generator):
    id = "number.negatives.multiply_divide"
    title = "Multiplying and dividing negative numbers"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Multiplying two numbers", 2: "Dividing", 3: "Three numbers multiplied"}

    def build(self, level: int, rng: random.Random) -> Draft:
        a, b = _nz(rng, 2, 12), _nz(rng, 2, 12)
        if a > 0 and b > 0:
            a = -a  # at least one negative
        if level == 1:
            ans, prompt = a * b, rf"{num(a)} \times {signed(b)}"
        elif level == 2:
            ans, prompt = a, rf"{num(a * b)} \div {signed(b)}"
        else:
            c = _nz(rng, 2, 6)
            ans, prompt = a * b * c, rf"{num(a)} \times {signed(b)} \times {signed(c)}"
        return Draft(prompt=prompt, answer=num(ans), answer_value=ans, data={"a": a, "b": b})
