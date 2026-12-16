"""Averages and spread from lists and frequency tables (Years 7 to 11).

Mean, median, mode and range are separate generators. Data is built from the
answer (for example, the total is fixed first for the mean), so answers are
exact. Charts and grouped-data diagrams come later with a drawing layer.
"""

from __future__ import annotations

import random
from decimal import Decimal
from fractions import Fraction

from ...core import Draft, Generator
from ...fmt import dec, join_list, num, strip
from ...registry import register

STRAND = "Statistics"
TOPIC = "Averages and range"


def _show(values) -> str:
    return join_list(num(v) for v in values)


@register
class Mean(Generator):
    id = "statistics.averages.mean"
    title = "Finding the mean"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Up to 6 whole numbers, whole-number mean",
        2: "Up to 10 numbers, mean may be a decimal",
        3: "Find a missing value from the mean",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        n = rng.randint(4, 6) if level != 2 else rng.choice([4, 5, 8, 10])
        if level == 1:
            mean = rng.randint(3, 30)
            values = [rng.randint(1, 2 * mean) for _ in range(n - 1)]
            last = mean * n - sum(values)
            if last < 0:
                values = [mean] * (n - 1)
                last = mean
            values.append(last)
            rng.shuffle(values)
            value = Fraction(mean)
        else:
            values = [rng.randint(1, 50) for _ in range(n)]
            value = Fraction(sum(values), n)
        if level == 3:
            mean = rng.randint(5, 30)
            values = [rng.randint(1, 2 * mean) for _ in range(n - 1)]
            missing = mean * n - sum(values)
            if missing <= 0:
                values = [rng.randint(1, mean) for _ in range(n - 1)]
                missing = mean * n - sum(values)
            text = rf"The mean of {n} numbers is \({mean}\). {n - 1} of the numbers are \({_show(values)}\). Find the missing number."
            return Draft(instruction=text, prompt="", answer=num(missing), answer_value=missing, data={"values": tuple(values), "mean": mean})
        answer = dec(value)
        return Draft(instruction="Work out the mean.", prompt=_show(values), answer=num(answer), answer_value=answer, data={"values": tuple(values)})


@register
class Median(Generator):
    id = "statistics.averages.median"
    title = "Finding the median"
    strand = STRAND
    topic = TOPIC
    levels = {1: "An odd number of values", 2: "An even number of values", 3: "Including decimals or negative numbers"}

    def build(self, level: int, rng: random.Random) -> Draft:
        n = rng.choice([5, 7, 9]) if level == 1 else rng.choice([4, 6, 8]) if level == 2 else rng.randint(5, 8)
        if level == 3:
            if rng.random() < 0.5:
                values = [strip(Decimal(rng.randint(1, 99)) / 10) for _ in range(n)]
            else:
                values = [Decimal(rng.randint(-15, 15)) for _ in range(n)]
        else:
            values = [Decimal(rng.randint(1, 60)) for _ in range(n)]
        ordered = sorted(values)
        mid = n // 2
        value = ordered[mid] if n % 2 else (ordered[mid - 1] + ordered[mid]) / 2
        value = strip(value)
        return Draft(instruction="Work out the median.", prompt=_show(values), answer=num(value), answer_value=value, data={})


@register
class Mode(Generator):
    id = "statistics.averages.mode"
    title = "Finding the mode"
    strand = STRAND
    topic = TOPIC
    levels = {1: "The mode appears 3 times, others once", 2: "Longer lists with close counts"}

    def build(self, level: int, rng: random.Random) -> Draft:
        pool = rng.sample(range(1, 30), 5)
        mode = pool[0]
        top = 3 if level == 1 else 4
        values = [mode] * top
        # every other value appears fewer times than the mode
        for v in pool[1:]:
            values += [v] * rng.randint(1, top - 1 if level == 2 else 1)
        rng.shuffle(values)
        return Draft(instruction="Write down the mode.", prompt=_show(values), answer=num(mode), answer_value=mode, data={})


@register
class Range(Generator):
    id = "statistics.averages.range"
    title = "Finding the range"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Whole numbers", 2: "Including negative numbers or decimals"}

    def build(self, level: int, rng: random.Random) -> Draft:
        n = rng.randint(5, 9)
        if level == 1:
            values = [Decimal(rng.randint(1, 99)) for _ in range(n)]
        elif rng.random() < 0.5:
            values = [Decimal(rng.randint(-20, 20)) for _ in range(n)]
        else:
            values = [strip(Decimal(rng.randint(1, 200)) / 10) for _ in range(n)]
        value = strip(max(values) - min(values))
        return Draft(instruction="Work out the range.", prompt=_show(values), answer=num(value), answer_value=value, data={})


def _table(rows: list[tuple[str, int]], head: tuple[str, str]) -> str:
    body = r" \\ \hline ".join(f"{a} & {b}" for a, b in rows)
    return rf"\begin{{array}}{{|c|c|}} \hline \text{{{head[0]}}} & \text{{{head[1]}}} \\ \hline {body} \\ \hline \end{{array}}"


@register
class MeanFromFrequencyTable(Generator):
    id = "statistics.averages.frequency_table_mean"
    title = "Mean from a frequency table"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Ungrouped data", 2: "Estimated mean from grouped data"}

    def build(self, level: int, rng: random.Random) -> Draft:
        k = rng.randint(4, 6)
        freqs = [rng.randint(1, 12) for _ in range(k)]
        if level == 1:
            start = rng.randint(0, 5)
            xs = list(range(start, start + k))
            rows = [(str(x), f) for x, f in zip(xs, freqs)]
            head = ("Value", "Frequency")
            mids = [Fraction(x) for x in xs]
        else:
            w = rng.choice([5, 10, 20])
            lo = rng.randint(0, 3) * w
            rows = [(rf"{lo + i * w} < x \leq {lo + (i + 1) * w}", f) for i, f in enumerate(freqs)]
            head = ("Class", "Frequency")
            mids = [Fraction(2 * lo + (2 * i + 1) * w, 2) for i in range(k)]
        total = sum(freqs)
        mean = sum(m * f for m, f in zip(mids, freqs)) / total
        from ...fmt import round_dp

        value = round_dp(mean, 1)
        what = "Work out the mean." if level == 1 else "Work out an estimate for the mean."
        return Draft(
            instruction=what + " Give your answer to 1 decimal place.",
            prompt=_table(rows, head),
            answer=num(value),
            answer_value=value,
            data={"freqs": tuple(freqs)},
        )
