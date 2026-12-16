"""Whole-number addition and subtraction, with and without carrying/borrowing.

Ported from the original ``library/lib_integers.py``. Two problems in the
original are fixed here:

1. "No carry" only checked the units column, so a level-3 question such as
   150 + 160 could still carry in the tens. Here *every* column is checked.
2. "Subtraction with borrow" at the 1-9 level could never succeed (two single
   digits with a >= b never borrow), so the retry loop ran forever. Level 1 is
   now a two-digit number minus a one-digit number, the usual first step.

Numbers are built one digit (column) at a time, so there are no retry loops.
"""

from __future__ import annotations

import random

from ...core import Draft, Generator
from ...registry import register

# Level -> number of digits in each number.
DIGITS = {1: 1, 2: 2, 3: 3, 4: 4}
DIGIT_LEVELS = {
    1: "1-digit numbers",
    2: "2-digit numbers",
    3: "3-digit numbers",
    4: "4-digit numbers",
}


def from_digits(digits: list[int]) -> int:
    """[3, 4, 7] -> 347 (most significant digit first)."""
    value = 0
    for d in digits:
        value = value * 10 + d
    return value


def _add_draft(a: int, b: int) -> Draft:
    return Draft(prompt=f"{a} + {b}", answer=str(a + b), answer_value=a + b, data={"a": a, "b": b})


def _sub_draft(a: int, b: int) -> Draft:
    return Draft(prompt=f"{a} - {b}", answer=str(a - b), answer_value=a - b, data={"a": a, "b": b})


@register
class AddNoCarry(Generator):
    id = "number.integers.add_no_carry"
    title = "Addition without carrying"
    strand = "Number"
    topic = "Addition and subtraction"
    levels = DIGIT_LEVELS

    def build(self, level: int, rng: random.Random) -> Draft:
        n = DIGITS[level]
        a_digits, b_digits = [], []
        for col in range(n):  # col 0 is the leading (left-most) column
            if col == 0:
                a_d = rng.randint(1, 8)
                b_d = rng.randint(1, 9 - a_d)
            else:
                a_d = rng.randint(0, 9)
                b_d = rng.randint(0, 9 - a_d)
            a_digits.append(a_d)
            b_digits.append(b_d)
        return _add_draft(from_digits(a_digits), from_digits(b_digits))


@register
class AddWithCarry(Generator):
    id = "number.integers.add_with_carry"
    title = "Addition with carrying"
    strand = "Number"
    topic = "Addition and subtraction"
    levels = DIGIT_LEVELS

    def build(self, level: int, rng: random.Random) -> Draft:
        n = DIGITS[level]
        carry_col = rng.randrange(n)  # this column is guaranteed to carry
        a_digits, b_digits = [], []
        for col in range(n):
            low = 1 if col == 0 else 0
            if col == carry_col:
                a_d = rng.randint(max(low, 1), 9)
                b_d = rng.randint(max(low, 10 - a_d), 9)
            else:
                a_d = rng.randint(low, 9)
                b_d = rng.randint(low, 9)
            a_digits.append(a_d)
            b_digits.append(b_d)
        return _add_draft(from_digits(a_digits), from_digits(b_digits))


@register
class SubtractNoBorrow(Generator):
    id = "number.integers.subtract_no_borrow"
    title = "Subtraction without borrowing"
    strand = "Number"
    topic = "Addition and subtraction"
    levels = DIGIT_LEVELS

    def build(self, level: int, rng: random.Random) -> Draft:
        n = DIGITS[level]
        a_digits, b_digits = [], []
        for col in range(n):
            if col == 0:
                a_d = rng.randint(1, 9)
                b_d = rng.randint(1, a_d)
            else:
                a_d = rng.randint(0, 9)
                b_d = rng.randint(0, a_d)
            a_digits.append(a_d)
            b_digits.append(b_d)
        return _sub_draft(from_digits(a_digits), from_digits(b_digits))


@register
class SubtractWithBorrow(Generator):
    id = "number.integers.subtract_with_borrow"
    title = "Subtraction with borrowing (exchanging)"
    strand = "Number"
    topic = "Addition and subtraction"
    levels = {
        1: "2-digit minus 1-digit",
        2: "2-digit numbers",
        3: "3-digit numbers",
        4: "4-digit numbers",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            tens = rng.randint(1, 9)
            units = rng.randint(0, 8)
            b = rng.randint(units + 1, 9)
            return _sub_draft(tens * 10 + units, b)

        n = DIGITS[level]
        borrow_col = rng.randint(1, n - 1)  # any column except the leading one
        a_digits, b_digits = [], []
        for col in range(n):
            if col == 0:
                # a's leading digit is strictly bigger, so a > b whatever follows,
                # and it can always lend 1 to the column on its right.
                a_d = rng.randint(2, 9)
                b_d = rng.randint(1, a_d - 1)
            elif col == borrow_col:
                a_d = rng.randint(0, 8)
                b_d = rng.randint(a_d + 1, 9)
            else:
                a_d = rng.randint(0, 9)
                b_d = rng.randint(0, 9)
            a_digits.append(a_d)
            b_digits.append(b_d)
        return _sub_draft(from_digits(a_digits), from_digits(b_digits))
