"""Whole-number multiplication, division and order of operations (Year 7).

Each written method is its own generator (short multiplication, long
multiplication, exact division, division with remainders), so a level never
switches method. Levels only make the numbers longer. Every number and every
step of working stays positive, so no question needs negative numbers.
"""

from __future__ import annotations

import random

from ...core import Draft, Generator
from ...fmt import num
from ...registry import register

STRAND = "Number"
TOPIC = "Multiplication and division"


def _n_digit(rng: random.Random, n: int) -> int:
    return rng.randint(10 ** (n - 1), 10**n - 1)


def _mul(a: int, b: int, **data) -> Draft:
    return Draft(prompt=rf"{num(a)} \times {num(b)}", answer=num(a * b), answer_value=a * b, data={"a": a, "b": b, **data})


@register
class TimesTables(Generator):
    id = "number.integers.times_tables"
    title = "Times tables"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "2, 5 and 10 times tables",
        2: "3 and 4 times tables",
        3: "6, 7, 8 and 9 times tables",
        4: "11 and 12 times tables",
        5: "Missing number (e.g. ? × 7 = 56)",
    }
    TABLES = {1: [2, 5, 10], 2: [3, 4], 3: [6, 7, 8, 9], 4: [11, 12], 5: list(range(2, 13))}

    def build(self, level: int, rng: random.Random) -> Draft:
        table = rng.choice(self.TABLES[level])
        other = rng.randint(2, 12)
        if level < 5:
            a, b = (table, other) if rng.random() < 0.5 else (other, table)
            return _mul(a, b)
        return Draft(
            instruction="Find the missing number.",
            prompt=rf"\square \times {table} = {table * other}",
            answer=str(other),
            answer_value=other,
            data={"table": table, "product": table * other},
        )


@register
class ShortMultiplication(Generator):
    id = "number.integers.short_multiplication"
    title = "Short multiplication (by a 1-digit number)"
    strand = STRAND
    topic = TOPIC
    levels = {1: "2-digit × 1-digit", 2: "3-digit × 1-digit", 3: "4-digit × 1-digit"}

    def build(self, level: int, rng: random.Random) -> Draft:
        return _mul(_n_digit(rng, level + 1), rng.randint(2, 9))


@register
class LongMultiplication(Generator):
    id = "number.integers.long_multiplication"
    title = "Long multiplication"
    strand = STRAND
    topic = TOPIC
    levels = {1: "2-digit × 2-digit", 2: "3-digit × 2-digit", 3: "4-digit × 2-digit", 4: "3-digit × 3-digit"}
    SIZES = {1: (2, 2), 2: (3, 2), 3: (4, 2), 4: (3, 3)}

    def build(self, level: int, rng: random.Random) -> Draft:
        m, n = self.SIZES[level]
        return _mul(_n_digit(rng, m), _n_digit(rng, n))


@register
class ShortDivision(Generator):
    id = "number.integers.short_division"
    title = "Short division (exact answers)"
    strand = STRAND
    topic = TOPIC
    levels = {1: "2-digit ÷ 1-digit", 2: "3-digit ÷ 1-digit", 3: "4-digit ÷ 1-digit"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.randint(2, 9)
        n = level + 1  # digits in the dividend
        q = rng.randint(-(-10 ** (n - 1) // d), (10**n - 1) // d)  # dividend has n digits
        a = q * d
        return Draft(prompt=rf"{num(a)} \div {d}", answer=num(q), answer_value=q, data={"a": a, "d": d})


@register
class DivisionWithRemainders(Generator):
    id = "number.integers.division_remainders"
    title = "Division with remainders"
    strand = STRAND
    topic = TOPIC
    levels = {1: "2-digit ÷ 1-digit", 2: "3-digit ÷ 1-digit", 3: "4-digit ÷ 1-digit"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.randint(2, 9)
        n = level + 1
        q = rng.randint(-(-10 ** (n - 1) // d), (10**n - 1 - (d - 1)) // d)
        r = rng.randint(1, d - 1)
        a = q * d + r
        return Draft(
            prompt=rf"{num(a)} \div {d}",
            answer=rf"{num(q)} \text{{ r }} {r}",
            answer_value=(q, r),
            data={"a": a, "d": d},
        )


@register
class LongDivision(Generator):
    id = "number.integers.long_division"
    title = "Long division (exact answers)"
    strand = STRAND
    topic = TOPIC
    levels = {1: "3-digit ÷ 2-digit (11 to 25)", 2: "4-digit ÷ 2-digit", 3: "5-digit ÷ 2-digit"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.randint(11, 25) if level == 1 else rng.randint(11, 99)
        n = level + 2
        q = rng.randint(-(-10 ** (n - 1) // d), (10**n - 1) // d)
        a = q * d
        return Draft(prompt=rf"{num(a)} \div {d}", answer=num(q), answer_value=q, data={"a": a, "d": d})


@register
class OrderOfOperations(Generator):
    id = "number.integers.order_of_operations"
    title = "Order of operations (BIDMAS)"
    strand = STRAND
    topic = "Order of operations"
    levels = {
        1: "Two operations, no brackets",
        2: "Two or three operations with brackets",
        3: "Including squares",
        4: "Including division",
        5: "Brackets inside brackets",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        r = rng.randint
        t = rng.randrange(2)
        if level == 1:
            a, b, c = r(2, 20), r(2, 9), r(2, 9)
            if t:
                prompt, ans = rf"{a} + {b} \times {c}", a + b * c
            else:
                a = r(1, b * c - 1)
                prompt, ans = rf"{b} \times {c} - {a}", b * c - a
        elif level == 2:
            a, b, c = r(2, 12), r(2, 12), r(2, 9)
            if t:
                prompt, ans = rf"({a} + {b}) \times {c}", (a + b) * c
            else:
                b = r(1, a - 1) if a > 2 else 1
                a = max(a, 3)
                d = r(2, 20)
                prompt, ans = rf"{c} \times ({a} - {b}) + {d}", c * (a - b) + d
        elif level == 3:
            a, b, c = r(2, 9), r(2, 9), r(2, 20)
            if t:
                prompt, ans = rf"{c} + {a}^{{2}} \times {b}", c + a * a * b
            else:
                prompt, ans = rf"({a} + {b})^{{2}} - {c}", (a + b) ** 2 - c
                if ans < 0:
                    prompt, ans = rf"({a} + {b})^{{2}} + {c}", (a + b) ** 2 + c
        elif level == 4:
            d, q, b, c = r(2, 9), r(2, 12), r(2, 9), r(2, 9)
            if t:
                prompt, ans = rf"{d * q} \div {d} + {b} \times {c}", q + b * c
            else:
                e = r(1, q * b - 1) if q * b > 1 else 0
                prompt, ans = rf"{b} \times {d * q} \div {d} - {e}", b * q - e
        else:
            a, b, c, d = r(2, 9), r(2, 9), r(2, 6), r(2, 12)
            inner = a + b
            if t:
                prompt, ans = rf"{c} \times [{d} + ({a} + {b}) \times 2]", c * (d + inner * 2)
            else:
                e = r(1, inner * c - 1)
                prompt, ans = rf"[({a} + {b}) \times {c} - {e}] \times {d}", (inner * c - e) * d
        return Draft(instruction="Work out", prompt=prompt, answer=num(ans), answer_value=ans, data={})
