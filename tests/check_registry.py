"""Independent answer checks, one per generator.

Each check receives a generated question and recomputes its answer from the
*printed* question (instruction and prompt), by a different route from the
generator: SymPy for algebra, plain integer arithmetic, or brute force. It also
checks the level's rule, which is how we prove a level never drifts into
another topic (for example "no carrying" really never carries).

``tests/test_independent.py`` runs every check over thousands of seeds and
fails if any registered generator has no check.
"""

from __future__ import annotations

import re
from decimal import Decimal
from fractions import Fraction
from typing import Callable

CHECKS: dict[str, Callable] = {}


def check(generator_id: str):
    def wrap(fn):
        assert generator_id not in CHECKS, generator_id
        CHECKS[generator_id] = fn
        return fn

    return wrap


def maths(text: str) -> list[str]:
    """Inline maths segments \\( ... \\) inside an instruction."""
    return re.findall(r"\\\((.*?)\\\)", text)


def ints(text: str) -> list[int]:
    """Every whole number in a string, with signs: '-3 < 2n' -> [-3, 2]."""
    text = text.replace("{,}", "")
    return [int(m) for m in re.findall(r"(?<![\w.])-?\d+(?!\d|\.\d)", text)]


def numbers(text: str) -> list[Decimal]:
    """Every number (including decimals) in a string."""
    text = text.replace("{,}", "")
    return [Decimal(m) for m in re.findall(r"-?\d+(?:\.\d+)?", text)]


def items(text: str) -> list[str]:
    """Split a printed list answer."""
    return [t.strip() for t in text.split(r",\quad") if t.strip()]


def frac_of(text: str) -> Fraction:
    from latex_check import parse_number

    return parse_number(text)


def digits_count(n: int) -> int:
    return len(str(abs(n)))
