"""Decimals; converting between fractions, decimals and percentages; recurring
decimals (Years 7 to 11).

Calculating and converting are separate generators. Every value is a
``Decimal`` or ``Fraction``, so there are no floating-point errors.
"""

from __future__ import annotations

import math
import random
from decimal import Decimal
from fractions import Fraction

from ...core import Draft, Generator
from ...fmt import dec, frac, num, raw_frac, strip
from ...registry import register

STRAND = "Number"
TOPIC = "Decimals"
FDP = "Fractions, decimals and percentages"


def _d(rng: random.Random, places: int, lo: int = 1, hi: int = 99) -> Decimal:
    """A decimal with exactly ``places`` places (last digit not zero)."""
    whole = rng.randint(lo, hi)
    tail = rng.randint(0, 10**places - 1)
    if tail % 10 == 0:
        tail += rng.randint(1, 9)
    return Decimal(whole) + Decimal(tail).scaleb(-places)


def _draft(prompt: str, value: Decimal | Fraction, data: dict, instruction: str = "") -> Draft:
    value = dec(value) if isinstance(value, Fraction) else strip(value)
    return Draft(instruction=instruction, prompt=prompt, answer=num(value), answer_value=value, data=data)


@register
class AddSubtractDecimals(Generator):
    id = "number.decimals.add_subtract"
    title = "Adding and subtracting decimals"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "1 decimal place",
        2: "2 decimal places",
        3: "Different numbers of decimal places",
        4: "A whole number take away a decimal (e.g. 5 - 2.37)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 4:
            a = Decimal(rng.randint(2, 20))
            b = _d(rng, rng.choice([1, 2]), 0, int(a) - 1)
            op = "-"
        else:
            pa = pb = level if level < 3 else 1
            if level == 3:
                pa, pb = rng.sample([1, 2, 3], 2)
            a, b = _d(rng, pa), _d(rng, pb)
            op = rng.choice("+-")
            if op == "-" and a < b:
                a, b = b, a
        value = a + b if op == "+" else a - b
        return _draft(f"{num(a)} {op} {num(b)}", value, {"a": str(a), "b": str(b), "op": op})


@register
class MultiplyDecimals(Generator):
    id = "number.decimals.multiply"
    title = "Multiplying decimals"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "A decimal times a 1-digit whole number",
        2: "Two numbers with 1 decimal place",
        3: "Numbers with 1 and 2 decimal places",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            a, b = _d(rng, rng.choice([1, 2]), 0, 20), Decimal(rng.randint(2, 9))
        elif level == 2:
            a, b = _d(rng, 1, 0, 12), _d(rng, 1, 0, 9)
        else:
            a, b = _d(rng, 2, 0, 9), _d(rng, 1, 0, 9)
        return _draft(rf"{num(a)} \times {num(b)}", a * b, {"a": str(a), "b": str(b)})


@register
class DivideDecimals(Generator):
    id = "number.decimals.divide"
    title = "Dividing decimals"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "A decimal divided by a whole number",
        2: "A whole number divided by a decimal",
        3: "A decimal divided by a decimal",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            q, d = _d(rng, rng.choice([1, 2]), 0, 20), Decimal(rng.randint(2, 9))
        elif level == 2:
            d = Decimal(rng.choice(["0.1", "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.75", "0.8"]))
            # the answer is a multiple of d's denominator, so the dividend is whole
            q = Decimal(Fraction(str(d)).denominator * rng.randint(1, 12))
            return _draft(rf"{num(strip(q * d))} \div {num(d)}", q, {"d": str(d)})
        else:
            q, d = _d(rng, 1, 0, 20), _d(rng, 1, 0, 2)
        a = strip(q * d)
        return _draft(rf"{num(a)} \div {num(d)}", q, {"a": str(a), "d": str(d)})


@register
class MultiplyDividePowersOfTen(Generator):
    id = "number.decimals.powers_of_ten"
    title = "Multiplying and dividing by 10, 100 and 1000"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Multiplying", 2: "Dividing", 3: "Multiplying and dividing by 0.1 and 0.01"}

    def build(self, level: int, rng: random.Random) -> Draft:
        x = _d(rng, rng.choice([1, 2]), 0, 999) if rng.random() < 0.6 else Decimal(rng.randint(1, 9999))
        if level == 3:
            p = Decimal(rng.choice(["0.1", "0.01"]))
            op = rng.choice(["times", "div"])
        else:
            p = Decimal(rng.choice([10, 100, 1000]))
            op = "times" if level == 1 else "div"
        value = x * p if op == "times" else x / p
        return _draft(rf"{num(x)} \{op} {num(p)}", value, {"x": str(x), "p": str(p), "op": op})


@register
class FractionToDecimal(Generator):
    id = "number.fdp.fraction_to_decimal"
    title = "Fractions to decimals"
    strand = STRAND
    topic = FDP
    levels = {
        1: "Denominators 2, 4, 5 and 10",
        2: "Denominators 8, 20, 25, 50 and 100",
        3: "Improper fractions and harder denominators (e.g. 40, 125)",
    }
    DENOMS = {1: [2, 4, 5, 10], 2: [8, 20, 25, 50, 100], 3: [16, 40, 80, 125, 200]}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.choice(self.DENOMS[level])
        n = rng.choice([k for k in range(1, d) if math.gcd(k, d) == 1])
        if level == 3 and rng.random() < 0.4:
            n += d * rng.randint(1, 3)
        return _draft(raw_frac(n, d), Fraction(n, d), {"n": n, "d": d}, "Write as a decimal.")


@register
class DecimalToFraction(Generator):
    id = "number.fdp.decimal_to_fraction"
    title = "Decimals to fractions"
    strand = STRAND
    topic = FDP
    levels = {1: "1 decimal place", 2: "2 decimal places", 3: "3 decimal places"}

    def build(self, level: int, rng: random.Random) -> Draft:
        x = _d(rng, level, 0, 0)
        value = Fraction(str(x))
        return Draft(
            instruction="Write as a fraction in its simplest form.",
            prompt=num(x),
            answer=frac(value),
            answer_value=value,
            data={"x": str(x)},
        )


@register
class PercentageDecimal(Generator):
    id = "number.fdp.percentage_decimal"
    title = "Converting between percentages and decimals"
    strand = STRAND
    topic = FDP
    levels = {
        1: "Percentage to decimal",
        2: "Decimal to percentage",
        3: "Including percentages over 100% or with decimals (e.g. 12.5%)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 3:
            pct = rng.choice([_d(rng, 1, 0, 99), Decimal(rng.randint(101, 350))])
        else:
            pct = Decimal(rng.randint(1, 99))
        to_decimal = level == 1 or (level == 3 and rng.random() < 0.5)
        if to_decimal:
            value = strip(pct / 100)
            return Draft(
                instruction="Write as a decimal.",
                prompt=rf"{num(pct)}\%",
                answer=num(value),
                answer_value=value,
                data={"pct": str(pct)},
            )
        x = strip(pct / 100)
        return Draft(
            instruction="Write as a percentage.",
            prompt=num(x),
            answer=rf"{num(pct)}\%",
            answer_value=pct,
            data={"x": str(x)},
        )


@register
class FractionToPercentage(Generator):
    id = "number.fdp.fraction_to_percentage"
    title = "Fractions to percentages"
    strand = STRAND
    topic = FDP
    levels = {1: "Denominators that go into 100", 2: "Other denominators (e.g. 8, 40)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.choice([2, 4, 5, 10, 20, 25, 50] if level == 1 else [8, 16, 40, 80, 200])
        n = rng.choice([k for k in range(1, d) if math.gcd(k, d) == 1])
        pct = dec(Fraction(100 * n, d))
        return Draft(
            instruction="Write as a percentage.",
            prompt=raw_frac(n, d),
            answer=rf"{num(pct)}\%",
            answer_value=pct,
            data={"n": n, "d": d},
        )


@register
class RecurringToFraction(Generator):
    id = "number.fdp.recurring_to_fraction"
    title = "Recurring decimals to fractions"
    strand = STRAND
    topic = FDP
    levels = {
        1: "One recurring digit (e.g. 0.4̇)",
        2: "Two recurring digits (e.g. 0.3̇6̇)",
        3: "One digit before the recurring digit (e.g. 0.16̇)",
        4: "Longer patterns (e.g. 0.21̇5̇)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            pre, rep = "", str(rng.randint(1, 8))
        elif level == 2:
            a, b = rng.randint(0, 9), rng.randint(0, 9)
            if a == b:
                b = (b + rng.randint(1, 9)) % 10
            pre, rep = "", f"{a}{b}"
        elif level == 3:
            pre, rep = str(rng.randint(0, 9)), str(rng.randint(1, 9))
            if pre == rep:
                pre = str((int(pre) + 1) % 10)
        else:
            pre = str(rng.randint(1, 9))
            a, b = rng.randint(0, 9), rng.randint(0, 9)
            if a == b:
                b = (b + rng.randint(1, 9)) % 10
            rep = f"{a}{b}"
        if rep == "9" * len(rep):
            rep = "8" * len(rep)
        # x = 0.pre(rep)(rep)... = (pre.rep - pre) / ((10^len(rep) - 1) * 10^len(pre))
        whole = int(pre + rep) - (int(pre) if pre else 0)
        value = Fraction(whole, (10 ** len(rep) - 1) * 10 ** len(pre))
        if len(rep) == 1:
            dotted = rf"\dot{{{rep}}}"
        else:
            dotted = rf"\dot{{{rep[0]}}}{rep[1:-1]}\dot{{{rep[-1]}}}"
        return Draft(
            instruction="Write as a fraction in its simplest form.",
            prompt=f"0.{pre}{dotted}",
            answer=frac(value),
            answer_value=value,
            data={"pre": pre, "rep": rep},
        )
