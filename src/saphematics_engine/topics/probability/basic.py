"""Probability (Years 7 to 11).

Single events, the "not" rule, expected outcomes, independent events and
events without replacement are separate generators. Probabilities are exact
fractions in simplest form (or decimals when the question uses decimals).
"""

from __future__ import annotations

import math
import random
from decimal import Decimal
from fractions import Fraction

from ...core import Draft, Generator
from ...fmt import dec, frac, join_list, num, strip
from ...registry import register

STRAND = "Probability"
TOPIC = "Probability"
COLOURS = ["red", "blue", "green", "yellow", "white", "black"]


def _bag(rng: random.Random, k: int, hi: int = 9) -> dict[str, int]:
    names = rng.sample(COLOURS, k)
    return {c: rng.randint(1, hi) for c in names}


def _bag_text(bag: dict[str, int]) -> str:
    parts = [f"{n} {c}" for c, n in bag.items()]
    return "A bag contains " + ", ".join(parts[:-1]) + f" and {parts[-1]} counters."


@register
class SingleEvent(Generator):
    id = "probability.basic.single_event"
    title = "Probability of a single event"
    strand = STRAND
    topic = TOPIC
    levels = {1: "One colour from a bag", 2: "Either of two colours", 3: "Not a given colour"}

    def build(self, level: int, rng: random.Random) -> Draft:
        bag = _bag(rng, 3 if level == 1 else 4)
        total = sum(bag.values())
        colours = list(bag)
        if level == 1:
            c = rng.choice(colours)
            p, what = Fraction(bag[c], total), c
        elif level == 2:
            c1, c2 = rng.sample(colours, 2)
            p, what = Fraction(bag[c1] + bag[c2], total), f"{c1} or {c2}"
        else:
            c = rng.choice(colours)
            p, what = 1 - Fraction(bag[c], total), f"not {c}"
        text = _bag_text(bag) + f" One counter is taken at random. Find the probability that it is {what}."
        return Draft(instruction=text, prompt="", answer=frac(p), answer_value=p, data={"bag": tuple(bag.items())})


@register
class ProbabilityTableMissing(Generator):
    id = "probability.basic.missing_probability"
    title = "Probabilities add up to 1 (missing value in a table)"
    strand = STRAND
    topic = TOPIC
    levels = {1: "One missing decimal probability", 2: "Two equal missing probabilities"}

    def build(self, level: int, rng: random.Random) -> Draft:
        k = rng.randint(3, 4)
        hundredths = [rng.randint(5, 40) for _ in range(k - (1 if level == 1 else 2))]
        rest = 100 - sum(hundredths)
        if level == 2 and rest % 2:
            hundredths[0] += 1
            rest -= 1
        if rest <= 0:
            hundredths = [10] * len(hundredths)
            rest = 100 - sum(hundredths)
        missing = Decimal(rest if level == 1 else rest // 2) / 100
        known = [strip(Decimal(h) / 100) for h in hundredths]
        outcomes = ["A", "B", "C", "D"][:k]
        row = known + (["x"] if level == 1 else ["x", "x"])
        cells = " & ".join(num(v) if not isinstance(v, str) else v for v in row)
        table = rf"\begin{{array}}{{|c|{'c|' * k}}} \hline \text{{Outcome}} & {' & '.join(outcomes)} \\ \hline \text{{Probability}} & {cells} \\ \hline \end{{array}}"
        return Draft(instruction=r"The table shows the probability of each outcome. Find \(x\).", prompt=table, answer=f"x = {num(strip(missing))}", answer_value=strip(missing), data={"known": tuple(map(str, known))})


@register
class ExpectedOutcomes(Generator):
    id = "probability.basic.expected_outcomes"
    title = "Expected number of outcomes (relative frequency)"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Fraction probabilities", 2: "Decimal probabilities"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            d = rng.choice([2, 3, 4, 5, 6, 8, 10])
            p = Fraction(rng.choice([k for k in range(1, d) if math.gcd(k, d) == 1]), d)
            trials = d * rng.randint(5, 40)
            ptext = frac(p)
        else:
            p = Fraction(rng.randint(1, 19), 20)
            trials = 20 * rng.randint(2, 30)
            ptext = num(dec(p))
        value = int(p * trials)
        text = rf"The probability that a spinner lands on red is \({ptext}\). It is spun \({trials}\) times. How many times would you expect it to land on red?"
        return Draft(instruction=text, prompt="", answer=num(value), answer_value=value, data={"p": str(p), "trials": trials})


@register
class IndependentEvents(Generator):
    id = "probability.combined.independent"
    title = "Independent events (the AND rule)"
    strand = STRAND
    topic = "Combined events"
    levels = {1: "Coins and dice", 2: "Two bags, or one bag with replacement"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            target, t2 = rng.randint(1, 6), rng.randint(1, 6)
            form = rng.randrange(3)
            if form == 0:
                coin = rng.choice(["heads", "tails"])
                p = Fraction(1, 2) * Fraction(1, 6)
                text = f"A fair coin is thrown and a fair six-sided dice is rolled. Find the probability of getting {coin} and a {target}."
            elif form == 1:
                p = Fraction(1, 6) * Fraction(1, 6)
                text = f"Two fair six-sided dice are rolled. Find the probability that the first shows {target} and the second shows {t2}."
            else:
                parity = rng.choice(["an even number", "an odd number"])
                p = Fraction(1, 6) * Fraction(1, 2)
                text = f"Two fair six-sided dice are rolled. Find the probability that the first shows {target} and the second shows {parity}."
        else:
            bag = _bag(rng, 3)
            total = sum(bag.values())
            c1, c2 = rng.choice(list(bag)), rng.choice(list(bag))
            p = Fraction(bag[c1], total) * Fraction(bag[c2], total)
            text = _bag_text(bag) + f" A counter is taken at random and put back. A second counter is then taken. Find the probability that the first is {c1} and the second is {c2}."
        return Draft(instruction=text, prompt="", answer=frac(p), answer_value=p, data={})


@register
class WithoutReplacement(Generator):
    id = "probability.combined.without_replacement"
    title = "Dependent events (without replacement)"
    strand = STRAND
    topic = "Combined events"
    levels = {1: "Both the same colour", 2: "One of each colour (either order)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        bag = _bag(rng, 2 if level == 2 else 3)
        for c in bag:
            bag[c] = max(bag[c], 2)
        total = sum(bag.values())
        colours = list(bag)
        if level == 1:
            c = rng.choice(colours)
            p = Fraction(bag[c], total) * Fraction(bag[c] - 1, total - 1)
            what = f"both counters are {c}"
        else:
            a, b = colours
            p = 2 * Fraction(bag[a], total) * Fraction(bag[b], total - 1)
            what = f"one counter is {a} and one is {b}"
        text = _bag_text(bag) + f" Two counters are taken at random without replacement. Find the probability that {what}."
        return Draft(instruction=text, prompt="", answer=frac(p), answer_value=p, data={"bag": tuple(bag.items())})
