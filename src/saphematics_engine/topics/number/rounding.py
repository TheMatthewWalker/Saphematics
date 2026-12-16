"""Rounding, estimation and error intervals (Years 7 to 11).

Every rounding is "round half up", the rule taught in UK schools. Numbers are
built digit by digit so that each level's feature (for example, a 9 that rolls
over into the next column) is always present.
"""

from __future__ import annotations

import random
from decimal import Decimal
from fractions import Fraction

from ...core import Draft, Generator
from ...fmt import dec, mx, num, round_dp, round_sf
from ...registry import register

STRAND = "Number"
TOPIC = "Rounding and estimation"


def _from_digits(digits: list[int]) -> int:
    return int("".join(map(str, digits)))


@register
class RoundToPowerOfTen(Generator):
    id = "number.rounding.nearest_10_100_1000"
    title = "Rounding to the nearest 10, 100 or 1000"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Nearest 10",
        2: "Nearest 100",
        3: "Nearest 1000",
        4: "Rounding that changes several digits (e.g. 3996 to the nearest 10)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level <= 3:
            unit = 10**level
            n = rng.randint(unit + 1, unit * 100 - 1)
            if n % unit == 0:
                n += rng.randint(1, unit - 1)
        else:
            k = rng.randint(1, 3)
            unit = 10**k
            m = k + rng.randint(1, 2)
            lead = rng.randint(1, 8)
            # lead, then nines down to the rounding column, then a "round up" tail
            n = lead * 10**m + (10**m - unit) + rng.randint(unit // 2, unit - 1)
        answer = (n + unit // 2) // unit * unit
        return Draft(
            instruction=f"Round to the nearest {num(unit)}.",
            prompt=num(n),
            answer=num(answer),
            answer_value=answer,
            data={"n": n, "unit": unit},
        )


@register
class RoundDecimalPlaces(Generator):
    id = "number.rounding.decimal_places"
    title = "Rounding to decimal places"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "To the nearest whole number",
        2: "To 1 decimal place",
        3: "To 2 decimal places",
        4: "Rounding that rolls over a 9 (e.g. 3.96 to 1 d.p. is 4.0)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        places = {1: 0, 2: 1, 3: 2, 4: rng.choice([1, 2])}[level]
        extra = rng.randint(1, 2)
        whole = rng.randint(0, 99)
        digits = [rng.randint(0, 9) for _ in range(places + extra)]
        if level == 4:
            digits[: places] = [9] * places
            digits[places] = rng.randint(5, 9)
            whole = rng.randint(0, 98)
        digits[-1] = digits[-1] or rng.randint(1, 9)
        x = Decimal(f"{whole}." + "".join(map(str, digits)))
        answer = round_dp(x, places)
        what = "the nearest whole number" if places == 0 else f"{places} decimal place{'s' if places > 1 else ''}"
        return Draft(
            instruction=f"Round to {what}.",
            prompt=num(x),
            answer=num(answer),
            answer_value=answer,
            data={"x": str(x), "places": places},
        )


@register
class RoundSignificantFigures(Generator):
    id = "number.rounding.significant_figures"
    title = "Rounding to significant figures"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Whole numbers to 1 significant figure",
        2: "Whole numbers to 2 or 3 significant figures",
        3: "Decimals greater than 1",
        4: "Decimals less than 1 (leading zeros)",
        5: "Rounding that rolls over a 9 and keeps zeros (e.g. 0.0998 to 2 s.f.)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        sf = 1 if level == 1 else rng.choice([2, 3]) if level in (2, 5) else rng.choice([1, 2, 3])
        length = sf + rng.randint(1, 3)
        digits = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(length - 1)]
        if level == 5:
            digits[0] = rng.randint(1, 8)
            digits[1:sf] = [9] * (sf - 1)
            digits[sf] = rng.randint(5, 9)
        digits[-1] = digits[-1] or rng.randint(1, 9)
        mantissa = _from_digits(digits)
        if level <= 2:
            shift = 0  # a whole number
        elif level == 3:
            shift = -rng.randint(1, length - 1)  # between 1 and 10**(length-1)
        elif level == 4:
            shift = -(length + rng.randint(0, 2))  # below 1, with leading zeros
        else:
            shift = rng.choice([0, -(length - 1), -(length + rng.randint(0, 2))])
        x = Decimal(mantissa).scaleb(shift)
        answer = round_sf(x, sf)
        return Draft(
            instruction=f"Round to {sf} significant figure{'s' if sf > 1 else ''}.",
            prompt=num(x),
            answer=num(answer),
            answer_value=answer,
            data={"x": str(x), "sf": sf},
        )


def _near(rng: random.Random, lead: int, k: int, g: int, allow_decimal: bool) -> tuple[Decimal, Decimal]:
    """A number that rounds to lead*10^k at 1 s.f. but is not equal to it."""
    r = Decimal(lead).scaleb(k)
    half = 5 * 10 ** (g - 1)
    low = 1 if lead == 1 else -half  # below 1*10^k the leading place changes
    o = rng.randint(low, half - 1)
    if o == 0:
        o = rng.randint(1, half - 1)
    a = r + Decimal(o).scaleb(k - g)
    return (a.normalize() if a != a.to_integral_value() else a.quantize(Decimal(1))), r


@register
class Estimate(Generator):
    id = "number.rounding.estimate"
    title = "Estimating by rounding to 1 significant figure"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Multiply two whole numbers",
        2: "Multiply numbers including decimals",
        3: "A multiplication divided by a third number",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        def pick(decimals: bool, lead: int | None = None):
            k = rng.choice([-1, 0, 1]) if decimals else rng.choice([1, 2])
            g = 2 if decimals else min(k, 2)
            return _near(rng, lead or rng.randint(1, 9), k, g, decimals)

        a, ra = pick(level == 2)
        b, rb = pick(level == 2)
        if level < 3:
            answer = ra * rb
            prompt = rf"{num(a)} \times {num(b)}"
            data = {"a": str(a), "b": str(b)}
        else:
            da, db = ra.as_tuple().digits[0], rb.as_tuple().digits[0]
            divisors = [d for d in range(2, 10) if (da * db) % d == 0] or [1]
            dc = rng.choice(divisors)
            if dc == 1:
                dc = rng.choice([2, 4, 5])  # still terminates: 1/2, 1/4, 1/5
            c, rc = pick(False, lead=dc)
            answer = ra * rb / rc
            prompt = rf"\frac{{{num(a)} \times {num(b)}}}{{{num(c)}}}"
            data = {"a": str(a), "b": str(b), "c": str(c)}
        answer = dec(Fraction(answer))
        return Draft(
            instruction="Estimate the answer by rounding each number to 1 significant figure.",
            prompt=prompt,
            answer=num(answer),
            answer_value=answer,
            data=data,
        )


@register
class ErrorIntervals(Generator):
    id = "number.rounding.error_intervals"
    title = "Error intervals"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Rounded to the nearest 10 or 100",
        2: "Rounded to the nearest whole number or 1 decimal place",
        3: "Rounded to significant figures",
        4: "Truncated (cut off, not rounded)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        var = rng.choice("xymt")
        truncated = level == 4
        if level == 1:
            unit = Decimal(rng.choice([10, 100]))
            r = unit * rng.randint(2, 99)
            how = f"rounded to the nearest {num(unit)}"
        elif level in (2, 4):
            places = rng.choice([0, 1])
            unit = Decimal(1).scaleb(-places)
            r = (unit * rng.randint(11, 999)).quantize(unit)
            if places == 0:
                how = "truncated to a whole number" if truncated else "rounded to the nearest whole number"
            else:
                how = "truncated to 1 decimal place" if truncated else "rounded to 1 decimal place"
        else:
            sf = rng.choice([1, 2, 3])
            lead = rng.randint(1, 9)
            rest = [rng.randint(0, 9) for _ in range(sf - 1)]
            if lead == 1 and not any(rest):
                # 1, 10, 100... to s.f. has a lower bound in a smaller place
                # value (950 rounds to 1000), which is a different question.
                lead = rng.randint(2, 9)
            k = rng.randint(-2, 3)
            mant = _from_digits([lead] + rest)
            r = Decimal(mant).scaleb(k)
            unit = Decimal(1).scaleb(k)
            how = f"rounded to {sf} significant figure{'s' if sf > 1 else ''}"
            r = r if k < 0 else r.quantize(Decimal(1))
        if truncated:
            lower, upper = r, r + unit
        else:
            lower, upper = r - unit / 2, r + unit / 2
        lower, upper = dec(lower), dec(upper)
        return Draft(
            instruction=f"{mx(var)} is {how}. The result is {mx(num(r))}. Write the error interval for {mx(var)}.",
            prompt="",
            answer=rf"{num(lower)} \leq {var} < {num(upper)}",
            answer_value=(lower, upper),
            data={"rounded": str(r), "unit": str(unit), "truncated": truncated, "var": var},
        )
