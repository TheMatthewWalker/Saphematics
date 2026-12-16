"""Ratio, proportion and compound measures (Years 7 to 11).

Sharing in a ratio, simplifying, proportion and each compound measure are
separate generators. Amounts are built from the answer, so every share and
every result is exact.
"""

from __future__ import annotations

import math
import random
from decimal import Decimal
from fractions import Fraction
from functools import reduce

from ...core import Draft, Generator
from ...fmt import dec, frac, join_list, mx, num, strip
from ...registry import register

STRAND = "Ratio, proportion and rates of change"
RATIO = "Ratio"
PROPORTION = "Proportion"
COMPOUND = "Compound measures"


def _parts(rng: random.Random, k: int, hi: int = 9) -> list[int]:
    """k parts with no common factor (so the ratio is already simplest)."""
    parts = [rng.randint(1, hi) for _ in range(k)]
    g = reduce(math.gcd, parts)
    parts = [p // g for p in parts]
    if len(set(parts)) == 1 and k > 1:
        parts[-1] += 1
        g = reduce(math.gcd, parts)
        parts = [p // g for p in parts]
    return parts


def ratio_tex(parts) -> str:
    return " : ".join(num(p) for p in parts)


@register
class SimplifyRatio(Generator):
    id = "ratio.ratio.simplify"
    title = "Simplifying ratios"
    strand = STRAND
    topic = RATIO
    levels = {1: "Two-part ratios", 2: "Three-part ratios", 3: "Ratios with decimals"}

    def build(self, level: int, rng: random.Random) -> Draft:
        parts = _parts(rng, 3 if level == 2 else 2)
        g = rng.randint(2, 12)
        if level == 3:
            shown = [strip(Decimal(p * g) / 10) for p in parts]
        else:
            shown = [p * g for p in parts]
        return Draft(
            instruction="Write in its simplest form.",
            prompt=ratio_tex(shown),
            answer=ratio_tex(parts),
            answer_value=tuple(parts),
            data={"shown": tuple(str(x) for x in shown)},
        )


@register
class RatioOneToN(Generator):
    id = "ratio.ratio.one_to_n"
    title = "Writing a ratio in the form 1 : n"
    strand = STRAND
    topic = RATIO
    levels = {1: "n is a whole number", 2: "n is a decimal"}

    def build(self, level: int, rng: random.Random) -> Draft:
        a = rng.randint(2, 12)
        if level == 1:
            n = Fraction(rng.randint(2, 12))
        else:
            a = rng.choice([2, 4, 5, 8, 10, 20, 25])
            n = Fraction(rng.choice([k for k in range(a + 1, 6 * a) if k % a]), a)
        b = n * a
        value = dec(n)
        return Draft(
            instruction=r"Write in the form \(1 : n\).",
            prompt=ratio_tex([a, int(b)]),
            answer=rf"1 : {num(value)}",
            answer_value=value,
            data={"a": a, "b": int(b)},
        )


@register
class ShareInRatio(Generator):
    id = "ratio.ratio.share"
    title = "Sharing an amount in a ratio"
    strand = STRAND
    topic = RATIO
    levels = {
        1: "Two people, total given",
        2: "Three people, total given",
        3: "Difference between two shares given",
        4: "One share given, find the total",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        names = rng.sample(["Amir", "Bea", "Chen", "Dev", "Ella", "Femi", "Grace", "Hugo"], 3)
        k = 3 if level == 2 else 2
        parts = _parts(rng, k)
        if level >= 3 and parts[0] == parts[1]:
            parts[1] += 1
        unit = rng.randint(2, 25) * (5 if rng.random() < 0.5 else 1)
        shares = [p * unit for p in parts]
        who = names[:k]
        r = ratio_tex(parts)
        joined = " and ".join(who) if k == 2 else f"{who[0]}, {who[1]} and {who[2]}"
        if level <= 2:
            total = sum(shares)
            text = rf"{joined} share \(\pounds{total}\) in the ratio \({r}\). How much does each person get?"
            answer = join_list(rf"\text{{{n}}}\ \pounds{s}" for n, s in zip(who, shares))
            value = tuple(shares)
        elif level == 3:
            diff = abs(shares[0] - shares[1])
            more = who[0] if shares[0] > shares[1] else who[1]
            text = rf"{joined} share some money in the ratio \({r}\). {more} gets \(\pounds{diff}\) more. How much money is shared?"
            answer, value = rf"\pounds{sum(shares)}", sum(shares)
        else:
            text = rf"{joined} share some money in the ratio \({r}\). {who[0]} gets \(\pounds{shares[0]}\). How much money is shared altogether?"
            answer, value = rf"\pounds{sum(shares)}", sum(shares)
        return Draft(instruction=text, prompt="", answer=answer, answer_value=value, data={"parts": tuple(parts), "unit": unit})


@register
class UnitaryProportion(Generator):
    id = "ratio.proportion.unitary"
    title = "Direct proportion (unitary method)"
    strand = STRAND
    topic = PROPORTION
    levels = {1: "Whole-number answers", 2: "Answers in pounds and pence"}
    ITEMS = ["pens", "notebooks", "apples", "tickets", "bottles of water", "pencils"]

    def build(self, level: int, rng: random.Random) -> Draft:
        item = rng.choice(self.ITEMS)
        n1, n2 = rng.sample(range(2, 13), 2)
        if level == 1:
            unit = Decimal(rng.randint(1, 15))
        else:
            unit = Decimal(rng.randint(11, 399)) / 100
        cost1, cost2 = unit * n1, unit * n2
        return Draft(
            instruction=rf"{n1} {item} cost \(\pounds{num(cost1.quantize(Decimal('0.01')))}\). How much do {n2} {item} cost?",
            prompt="",
            answer=rf"\pounds{num(cost2.quantize(Decimal('0.01')))}",
            answer_value=cost2.quantize(Decimal("0.01")),
            data={"n1": n1, "n2": n2, "unit": str(unit)},
        )


class _ProportionEquation(Generator):
    strand = STRAND
    topic = PROPORTION
    inverse = False
    # level -> (power of x as a Fraction, how it is said)
    FORMS: dict[int, tuple[Fraction, str]] = {}

    def build(self, level: int, rng: random.Random) -> Draft:
        power, words = self.FORMS[level]
        # x = r ** (root needed), so x ** power = r ** numerator is a whole number
        r1, r2 = rng.sample(range(2, 9 if power.denominator == 1 else 7), 2)
        x1, x2 = r1**power.denominator, r2**power.denominator
        xp1, xp2 = Fraction(r1**power.numerator), Fraction(r2**power.numerator)
        k = Fraction(rng.randint(1, 12), rng.choice([1, 1, 2]))
        y1 = k / xp1 if self.inverse else k * xp1
        y2 = k / xp2 if self.inverse else k * xp2
        rel = "inversely proportional" if self.inverse else "directly proportional"
        text = (
            rf"\(y\) is {rel} to {words}. When \(x = {x1}\), \(y = {frac(y1)}\). "
            rf"Find \(y\) when \(x = {x2}\)."
        )
        return Draft(instruction=text, prompt="", answer=frac(y2), answer_value=y2, data={"x1": x1, "x2": x2, "k": str(k)})


@register
class DirectProportionEquation(_ProportionEquation):
    id = "ratio.proportion.direct_equation"
    title = "Direct proportion equations (y ∝ x, x², x³, √x)"
    levels = {1: "y ∝ x", 2: "y ∝ x²", 3: "y ∝ x³", 4: "y ∝ √x"}
    FORMS = {
        1: (Fraction(1), r"\(x\)"),
        2: (Fraction(2), r"\(x^{2}\)"),
        3: (Fraction(3), r"\(x^{3}\)"),
        4: (Fraction(1, 2), r"\(\sqrt{x}\)"),
    }


@register
class InverseProportionEquation(_ProportionEquation):
    id = "ratio.proportion.inverse_equation"
    title = "Inverse proportion equations (y ∝ 1/x, 1/x², 1/√x)"
    inverse = True
    levels = {1: "y ∝ 1/x", 2: "y ∝ 1/x²", 3: "y ∝ 1/√x"}
    FORMS = {
        1: (Fraction(1), r"\(x\)"),
        2: (Fraction(2), r"the square of \(x\)"),
        3: (Fraction(1, 2), r"the square root of \(x\)"),
    }


class _CompoundMeasure(Generator):
    """quantity = top / bottom, e.g. speed = distance / time."""

    strand = STRAND
    topic = COMPOUND
    levels = {1: "Find the compound measure", 2: "Find one of the other two quantities", 3: "Decimal values"}
    names: tuple[str, str, str]  # (measure, top, bottom)
    units: tuple[str, str, str]

    def build(self, level: int, rng: random.Random) -> Draft:
        measure, top, bottom = self.names
        mu, tu, bu = self.units
        if level == 3:
            m = Decimal(rng.randint(11, 99)) / 10
            b = Decimal(rng.randint(2, 20)) / 2
        else:
            m = Decimal(rng.randint(2, 90))
            b = Decimal(rng.randint(2, 12))
        t = m * b
        m, b, t = strip(m), strip(b), strip(t)
        ask = "measure" if level == 1 else rng.choice(["top", "bottom"])
        if ask == "measure":
            text = rf"The {top} is \({num(t)}\) {tu} and the {bottom} is \({num(b)}\) {bu}. Work out the {measure}."
            value, unit = m, mu
        elif ask == "top":
            text = rf"The {measure} is \({num(m)}\) {mu} and the {bottom} is \({num(b)}\) {bu}. Work out the {top}."
            value, unit = t, tu
        else:
            text = rf"The {measure} is \({num(m)}\) {mu} and the {top} is \({num(t)}\) {tu}. Work out the {bottom}."
            value, unit = b, bu
        return Draft(
            instruction=text,
            prompt="",
            answer=rf"{num(value)}\ \text{{{unit}}}",
            answer_value=value,
            data={"m": str(m), "t": str(t), "b": str(b), "ask": ask},
        )


@register
class Speed(_CompoundMeasure):
    id = "ratio.compound.speed"
    title = "Speed, distance and time"
    names = ("speed", "distance", "time")
    units = ("km/h", "km", "hours")


@register
class Density(_CompoundMeasure):
    id = "ratio.compound.density"
    title = "Density, mass and volume"
    names = ("density", "mass", "volume")
    units = ("g/cm³", "g", "cm³")


@register
class Pressure(_CompoundMeasure):
    id = "ratio.compound.pressure"
    title = "Pressure, force and area"
    names = ("pressure", "force", "area")
    units = ("N/m²", "N", "m²")
