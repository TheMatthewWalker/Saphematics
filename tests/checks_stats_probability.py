"""Independent checks for Statistics and Probability.

Averages are recomputed with Python's ``statistics`` module on exact
Fractions; probabilities by listing every equally likely outcome.
"""

from __future__ import annotations

import itertools
import re
import statistics
from collections import Counter
from decimal import Decimal
from fractions import Fraction

from check_registry import check, frac_of, ints, items, maths


def _data(prompt: str) -> list[Fraction]:
    return [Fraction(Decimal(v.replace("{,}", ""))) for v in items(prompt)]


def _ans(text: str) -> Fraction:
    return Fraction(Decimal(text.replace("{,}", "")))


@check("statistics.averages.mean")
def _(q):
    if q.level == 3:
        mean = int(maths(q.instruction)[0])
        values = _data(maths(q.instruction)[1])
        count = len(values) + 1
        assert statistics.mean(values + [_ans(q.answer)]) == mean and count == ints(q.instruction)[0]
        assert _ans(q.answer) > 0
        return
    values = _data(q.prompt)
    assert statistics.mean(values) == _ans(q.answer)
    if q.level == 1:
        assert _ans(q.answer).denominator == 1


@check("statistics.averages.median")
def _(q):
    values = _data(q.prompt)
    assert statistics.median(values) == _ans(q.answer)
    assert len(values) % 2 == {1: 1, 2: 0}.get(q.level, len(values) % 2)


@check("statistics.averages.mode")
def _(q):
    counts = Counter(_data(q.prompt)).most_common()
    assert counts[0][1] > counts[1][1], "exactly one mode"
    assert counts[0][0] == _ans(q.answer)


@check("statistics.averages.range")
def _(q):
    values = _data(q.prompt)
    assert max(values) - min(values) == _ans(q.answer)


@check("statistics.averages.frequency_table_mean")
def _(q):
    chunks = q.prompt.split(r"\\ \hline")
    rows = [c.replace(r"\hline", "").split("&") for c in chunks if "&" in c and r"\text" not in c]
    total, weighted = 0, Fraction(0)
    for label, f in rows:
        bounds = [int(b) for b in re.findall(r"\d+", label)]
        f = f.replace(r"\\", "").replace(r"\end{array}", "").strip()
        mid = Fraction(sum(bounds), len(bounds))  # a value, or the midpoint of a class
        total += int(f)
        weighted += mid * int(f)
    mean = weighted / total
    assert _ans(q.answer) * 10 == int(mean * 10 + Fraction(1, 2))
    assert ("estimate" in q.instruction) == (q.level == 2)


def _bag(text: str) -> dict[str, int]:
    return {colour: int(k) for k, colour in re.findall(r"(\d+) (\w+)", text.split("counters")[0])}


def _outcomes(bag: dict[str, int]) -> list[str]:
    return [c for c, k in bag.items() for _ in range(k)]


@check("probability.basic.single_event")
def _(q):
    bag = _bag(q.instruction)
    counters = _outcomes(bag)
    want = re.search(r"that it is (.+)\.$", q.instruction).group(1)
    if want.startswith("not "):
        good = [c for c in counters if c != want[4:]]
    else:
        good = [c for c in counters if c in want.split(" or ")]
    assert frac_of(q.answer) == Fraction(len(good), len(counters))


@check("probability.basic.missing_probability")
def _(q):
    row = q.prompt.split(r"\text{Probability} & ")[1].split(r" \\")[0]
    cells = [c.strip() for c in row.split("&")]
    known = sum(Fraction(Decimal(c)) for c in cells if c != "x")
    xs = cells.count("x")
    x = Fraction(Decimal(q.answer.split(" = ")[1]))
    assert known + xs * x == 1 and x > 0


@check("probability.basic.expected_outcomes")
def _(q):
    p, trials = maths(q.instruction)
    assert frac_of(p) * int(trials) == int(q.answer.replace("{,}", ""))


DICE = range(1, 7)


@check("probability.combined.independent")
def _(q):
    text = q.instruction
    if "bag" in text:
        bag = _bag(text)
        first, second = re.search(r"first is (\w+) and the second is (\w+)", text).groups()
        counters = _outcomes(bag)
        pairs = list(itertools.product(counters, repeat=2))  # with replacement
        good = [p for p in pairs if p == (first, second)]
    elif "coin" in text:
        side, target = re.search(r"getting (\w+) and a (\d)", text).groups()
        pairs = list(itertools.product(["heads", "tails"], DICE))
        good = [p for p in pairs if p == (side, int(target))]
    else:
        pairs = list(itertools.product(DICE, DICE))
        first = int(re.search(r"first shows (\d)", text).group(1))
        second_text = re.search(r"second shows (.+)\.$", text).group(1)
        if second_text.isdigit():
            good = [p for p in pairs if p == (first, int(second_text))]
        else:
            parity = 0 if "even" in second_text else 1
            good = [p for p in pairs if p[0] == first and p[1] % 2 == parity]
    assert frac_of(q.answer) == Fraction(len(good), len(pairs))


@check("probability.combined.without_replacement")
def _(q):
    bag = _bag(q.instruction)
    counters = list(enumerate(_outcomes(bag)))  # label each counter
    pairs = [(a, b) for a, b in itertools.permutations(counters, 2)]
    if "both counters are" in q.instruction:
        colour = re.search(r"both counters are (\w+)", q.instruction).group(1)
        good = [p for p in pairs if p[0][1] == colour and p[1][1] == colour]
    else:
        c1, c2 = re.search(r"one counter is (\w+) and one is (\w+)", q.instruction).groups()
        good = [p for p in pairs if {p[0][1], p[1][1]} == {c1, c2}]
    assert frac_of(q.answer) == Fraction(len(good), len(pairs))
