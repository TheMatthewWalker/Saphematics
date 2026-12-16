"""Percentages (Years 7 to 11).

Finding a percentage, increasing/decreasing, percentage change, reverse
percentages and interest are separate generators. Amounts are chosen so the
exact answer has at most two decimal places, except compound interest, which
is rounded to the nearest penny as on GCSE papers.
"""

from __future__ import annotations

import random
from decimal import Decimal
from fractions import Fraction

from ...core import Draft, Generator
from ...fmt import dec, num, round_dp, strip
from ...registry import register

STRAND = "Ratio, proportion and rates of change"
TOPIC = "Percentages"


def money(x: Decimal) -> str:
    return rf"\pounds{num(x.quantize(Decimal('0.01')))}"


def pct(p: Decimal | int) -> str:
    return rf"{num(strip(Decimal(p)))}\%"


@register
class PercentageOfAmount(Generator):
    id = "ratio.percentages.of_amount"
    title = "Finding a percentage of an amount"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "10%, 25%, 50% and 75%",
        2: "Multiples of 5%",
        3: "Any whole-number percentage",
        4: "Decimal percentages (e.g. 17.5%)",
        5: "Percentages over 100%",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            p = Decimal(rng.choice([10, 25, 50, 75]))
            amount = Decimal(rng.randint(2, 40) * 20)
        elif level == 2:
            p = Decimal(5 * rng.randint(1, 19))
            amount = Decimal(rng.randint(2, 50) * 20)
        elif level == 3:
            p = Decimal(rng.randint(1, 99))
            amount = Decimal(rng.randint(2, 99) * 10)
        elif level == 4:
            p = Decimal(rng.randint(1, 99)) + Decimal(rng.choice([1, 5])) / 10
            amount = Decimal(rng.randint(2, 99) * 10)
        else:
            p = Decimal(rng.randint(101, 300))
            amount = Decimal(rng.randint(2, 99) * 10)
        value = strip(p * amount / 100)
        return Draft(
            instruction=rf"Work out \({pct(p)}\) of \({num(amount)}\).",
            prompt="",
            answer=num(value),
            answer_value=value,
            data={"p": str(p), "amount": str(amount)},
        )


@register
class PercentageIncreaseDecrease(Generator):
    id = "ratio.percentages.increase_decrease"
    title = "Increasing and decreasing by a percentage"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Multiples of 10%", 2: "Any whole-number percentage", 3: "Decimal percentages"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            p = Decimal(10 * rng.randint(1, 9))
        elif level == 2:
            p = Decimal(rng.randint(1, 60))
        else:
            p = Decimal(rng.randint(1, 30)) + Decimal(rng.choice([1, 5])) / 10
        amount = Decimal(rng.randint(2, 99) * 10)
        up = rng.random() < 0.5
        if not up and p >= 100:
            up = True
        value = strip(amount * (100 + p if up else 100 - p) / 100)
        word = "Increase" if up else "Decrease"
        return Draft(
            instruction=rf"{word} \({money(amount)}\) by \({pct(p)}\).",
            prompt="",
            answer=money(value),
            answer_value=value,
            data={"p": str(p), "amount": str(amount), "up": up},
        )


def _out_of(rng: random.Random, level: int) -> tuple[int, int]:
    """part, whole with part/whole*100 exact (to at most 2 d.p.)."""
    if level == 1:
        whole = rng.choice([10, 20, 25, 50, 100, 200])
    else:
        whole = rng.choice([8, 16, 40, 80, 125, 250, 400, 500, 160])
    part = rng.randint(1, whole - 1)
    return part, whole


@register
class ExpressAsPercentage(Generator):
    id = "ratio.percentages.express_as_percentage"
    title = "Writing one number as a percentage of another"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Out of 10, 20, 25, 50, 100 or 200", 2: "Out of other amounts (answers may be decimals)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        part, whole = _out_of(rng, level)
        value = dec(Fraction(100 * part, whole))
        return Draft(
            instruction=rf"Write \({part}\) as a percentage of \({whole}\).",
            prompt="",
            answer=pct(value),
            answer_value=value,
            data={"part": part, "whole": whole},
        )


@register
class PercentageChange(Generator):
    id = "ratio.percentages.percentage_change"
    title = "Percentage change"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Whole-number answers", 2: "Decimal answers"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            original = rng.choice([20, 40, 60, 80, 100, 120, 200, 240, 300, 400, 500])
            change = original * rng.randint(1, 19) // 20  # a multiple of 5%
        else:
            original = rng.choice([8, 16, 40, 80, 160, 125, 250])
            change = rng.randint(1, original - 1)
        up = rng.random() < 0.5
        new = original + change if up else original - change
        value = dec(Fraction(100 * (new - original), original))
        word = "increase" if up else "decrease"
        return Draft(
            instruction=rf"A price changes from \(\pounds{original}\) to \(\pounds{new}\). Find the percentage {word}.",
            prompt="",
            answer=pct(abs(value)),
            answer_value=abs(value),
            data={"original": original, "new": new},
        )


@register
class ReversePercentage(Generator):
    id = "ratio.percentages.reverse"
    title = "Reverse percentages (finding the original amount)"
    strand = STRAND
    topic = TOPIC
    levels = {1: "After a percentage increase", 2: "After a percentage decrease", 3: "Decimal percentages"}

    def build(self, level: int, rng: random.Random) -> Draft:
        original = Decimal(rng.randint(2, 99) * 20)
        if level == 3:
            p = Decimal(rng.randint(1, 30)) + Decimal("0.5")
            up = rng.random() < 0.5
            original = Decimal(rng.randint(1, 50) * 400)
        else:
            p = Decimal(5 * rng.randint(1, 9))
            up = level == 1
        new = strip(original * (100 + p if up else 100 - p) / 100)
        noun = "increase" if up else "decrease"
        return Draft(
            instruction=rf"After a \({pct(p)}\) {noun}, a price is \({money(new)}\). What was the price before the {noun}?",
            prompt="",
            answer=money(original),
            answer_value=original,
            data={"p": str(p), "new": str(new), "up": up},
        )


@register
class SimpleInterest(Generator):
    id = "ratio.percentages.simple_interest"
    title = "Simple interest"
    strand = STRAND
    topic = "Interest and depreciation"
    levels = {1: "Whole-number rates", 2: "Decimal rates"}

    def build(self, level: int, rng: random.Random) -> Draft:
        principal = Decimal(rng.randint(1, 50) * 100)
        rate = Decimal(rng.randint(1, 8)) + (Decimal(rng.choice([1, 5])) / 10 if level == 2 else 0)
        years = rng.randint(2, 10)
        total = principal + principal * rate * years / 100
        return Draft(
            instruction=rf"\({money(principal)}\) is invested for {years} years at \({pct(rate)}\) simple interest per year. Work out the total value of the investment after {years} years.",
            prompt="",
            answer=money(total),
            answer_value=total.quantize(Decimal("0.01")),
            data={"principal": str(principal), "rate": str(rate), "years": years},
        )


@register
class CompoundInterest(Generator):
    id = "ratio.percentages.compound_interest"
    title = "Compound interest and depreciation"
    strand = STRAND
    topic = "Interest and depreciation"
    levels = {
        1: "Compound interest for 2 or 3 years",
        2: "Compound interest for up to 10 years",
        3: "Depreciation (a value going down each year)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        principal = Decimal(rng.randint(1, 100) * 100)
        rate = Decimal(rng.randint(1, 9)) if level != 3 else Decimal(rng.randint(5, 25))
        years = rng.randint(2, 3) if level == 1 else rng.randint(2, 10)
        factor = Fraction(100 + int(rate), 100) if level != 3 else Fraction(100 - int(rate), 100)
        exact = Fraction(int(principal)) * factor**years
        value = round_dp(exact, 2)
        if level == 3:
            text = rf"A car is worth \({money(principal)}\). Its value goes down by \({pct(rate)}\) each year. Work out its value after {years} years."
        else:
            text = rf"\({money(principal)}\) is invested at \({pct(rate)}\) compound interest per year. Work out the value of the investment after {years} years."
        return Draft(
            instruction=text + " Give your answer to the nearest penny.",
            prompt="",
            answer=money(value),
            answer_value=value,
            data={"principal": str(principal), "rate": str(rate), "years": years, "down": level == 3},
        )
