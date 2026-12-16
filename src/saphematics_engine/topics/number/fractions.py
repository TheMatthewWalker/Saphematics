"""Fractions (Years 7 to 9).

Same-denominator, related-denominator and different-denominator adding are
separate generators, because each needs a different method, in the same way as
addition with and without carrying. Answers are always in simplest form, and
improper answers are given as mixed numbers.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from ...core import Draft, Generator
from ...fmt import frac, mixed, num, raw_frac, raw_mixed
from ...registry import register

STRAND = "Number"
TOPIC = "Fractions"


def _proper(rng: random.Random, d: int) -> int:
    """A numerator for a proper fraction already in simplest form."""
    return rng.choice([k for k in range(1, d) if math.gcd(k, d) == 1])


def _ans(x: Fraction, data: dict, prompt: str, instruction: str = "") -> Draft:
    return Draft(instruction=instruction, prompt=prompt, answer=mixed(x), answer_value=x, data=data)


@register
class SimplifyFractions(Generator):
    id = "number.fractions.simplify"
    title = "Simplifying fractions"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Common factor 2 to 5", 2: "Common factor up to 12", 3: "Numbers up to 3 digits"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.randint(3, 12) if level < 3 else rng.randint(5, 30)
        n = rng.choice([k for k in range(1, d) if math.gcd(k, d) == 1])
        g = rng.randint(2, {1: 5, 2: 12, 3: 30}[level])
        return Draft(
            instruction="Write in its simplest form.",
            prompt=raw_frac(n * g, d * g),
            answer=frac(Fraction(n, d)),
            answer_value=Fraction(n, d),
            data={"n": n * g, "d": d * g},
        )


@register
class EquivalentFractions(Generator):
    id = "number.fractions.equivalent"
    title = "Equivalent fractions (missing number)"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Scale up by 2 to 5", 2: "Scale up by up to 12", 3: "Scale down, or between two equivalent fractions"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.randint(2, 12)
        n = _proper(rng, d)
        k = rng.randint(2, 5 if level == 1 else 12)
        if level < 3:
            left, right_d, ans = raw_frac(n, d), d * k, n * k
            prompt = rf"{left} = \frac{{\square}}{{{right_d}}}"
        else:
            j = rng.randint(2, 6)
            g = math.gcd(n, d)
            n, d = n // g, d // g  # base fraction in simplest form
            prompt = rf"\frac{{{n * j}}}{{{d * j}}} = \frac{{\square}}{{{d * k}}}"
            ans = n * k
        return Draft(
            instruction="Find the missing number.",
            prompt=prompt,
            answer=str(ans),
            answer_value=ans,
            data={"n": n, "d": d, "k": k},
        )


@register
class ImproperToMixed(Generator):
    id = "number.fractions.improper_to_mixed"
    title = "Improper fractions to mixed numbers"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Denominators up to 5", 2: "Denominators up to 12"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.randint(2, 5 if level == 1 else 12)
        whole = rng.randint(1, 9)
        r = rng.choice([k for k in range(1, d) if math.gcd(k, d) == 1])
        value = Fraction(whole * d + r, d)
        return Draft(
            instruction="Write as a mixed number.",
            prompt=raw_frac(whole * d + r, d),
            answer=mixed(value),
            answer_value=value,
            data={"whole": whole, "r": r, "d": d},
        )


@register
class MixedToImproper(Generator):
    id = "number.fractions.mixed_to_improper"
    title = "Mixed numbers to improper fractions"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Denominators up to 5", 2: "Denominators up to 12"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.randint(2, 5 if level == 1 else 12)
        whole = rng.randint(1, 9)
        r = rng.choice([k for k in range(1, d) if math.gcd(k, d) == 1])
        value = Fraction(whole * d + r, d)
        return Draft(
            instruction="Write as an improper fraction.",
            prompt=raw_mixed(whole, r, d),
            answer=raw_frac(value.numerator, value.denominator),
            answer_value=value,
            data={"whole": whole, "r": r, "d": d},
        )


@register
class AddSubtractSameDenominator(Generator):
    id = "number.fractions.add_subtract_same_denominator"
    title = "Adding and subtracting fractions with the same denominator"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Answer is already in simplest form",
        2: "Answer needs simplifying",
        3: "Adding, answer more than 1 (give as a mixed number)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 3:
            d = rng.randint(3, 12)
            a = rng.randint(2, d - 1)
            b_choices = list(range(d - a + 1, d))  # a + b > d
            b = rng.choice([k for k in b_choices if math.gcd(k, d) == 1] or b_choices)
            op = "+"
        else:
            # Choose the answer's numerator first: coprime to d at level 1
            # (already simplest), sharing a factor with d at level 2.
            d = rng.randint(5, 15) if level == 1 else rng.choice([6, 8, 9, 10, 12, 14, 15])
            want = 1 if level == 1 else 2
            total = rng.choice([k for k in range(1, d - 1) if (math.gcd(k, d) == 1) == (want == 1)])
            if total >= 2 and rng.random() < 0.5:
                op, a = "+", rng.randint(1, total - 1)
                b = total - a
            else:
                op, a = "-", rng.randint(total + 1, d - 1)
                b = a - total
        value = Fraction(a, d) + Fraction(b, d) if op == "+" else Fraction(a, d) - Fraction(b, d)
        return _ans(value, {"a": a, "b": b, "d": d, "op": op}, f"{raw_frac(a, d)} {op} {raw_frac(b, d)}")


def _pair(rng: random.Random, kind: str) -> tuple[int, int]:
    """Two different denominators. related: one divides the other.
    coprime: no common factor. general: share a factor, neither divides the other."""
    if kind == "related":
        small = rng.randint(2, 6)
        return small, small * rng.randint(2, 4)
    if kind == "coprime":
        a = rng.randint(2, 9)
        b = rng.choice([k for k in range(2, 10) if math.gcd(a, k) == 1 and k != a])
        return a, b
    g = rng.randint(2, 4)
    m, n = rng.choice([(x, y) for x in range(2, 6) for y in range(2, 6) if x != y and math.gcd(x, y) == 1])
    return g * m, g * n


class _AddSubtract(Generator):
    strand = STRAND
    topic = TOPIC
    kind = "related"

    def _make(self, rng: random.Random, level: int, d1: int, d2: int) -> Draft:
        if rng.random() < 0.5:
            d1, d2 = d2, d1
        a, b = _proper(rng, d1), _proper(rng, d2)
        op = "+" if level == 1 else "-" if level == 2 else rng.choice("+-")
        x, y = Fraction(a, d1), Fraction(b, d2)
        if op == "-" and x < y:
            (a, d1, x), (b, d2, y) = (b, d2, y), (a, d1, x)
        value = x + y if op == "+" else x - y
        return _ans(value, {"a": a, "d1": d1, "b": b, "d2": d2, "op": op}, f"{raw_frac(a, d1)} {op} {raw_frac(b, d2)}")


@register
class AddSubtractRelated(_AddSubtract):
    id = "number.fractions.add_subtract_related_denominators"
    title = "Adding and subtracting fractions where one denominator is a multiple of the other"
    levels = {1: "Adding", 2: "Subtracting", 3: "Mixed adding and subtracting, larger denominators"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d1, d2 = _pair(rng, "related")
        return self._make(rng, level, d1, d2)


@register
class AddSubtractDifferent(_AddSubtract):
    id = "number.fractions.add_subtract_different_denominators"
    title = "Adding and subtracting fractions with different denominators"
    levels = {
        1: "Adding, denominators with no common factor",
        2: "Subtracting, denominators with no common factor",
        3: "Denominators sharing a factor (use the lowest common multiple)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        d1, d2 = _pair(rng, "coprime" if level < 3 else "general")
        return self._make(rng, level, d1, d2)


@register
class AddSubtractMixedNumbers(Generator):
    id = "number.fractions.add_subtract_mixed_numbers"
    title = "Adding and subtracting mixed numbers"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Adding, same denominator",
        2: "Adding, different denominators",
        3: "Subtracting, different denominators",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            d1 = d2 = rng.randint(3, 9)
        else:
            d1, d2 = _pair(rng, rng.choice(["related", "coprime"]))
        w1, w2 = rng.randint(1, 6), rng.randint(1, 6)
        a = rng.choice([k for k in range(1, d1) if math.gcd(k, d1) == 1])
        b = rng.choice([k for k in range(1, d2) if math.gcd(k, d2) == 1])
        x, y = w1 + Fraction(a, d1), w2 + Fraction(b, d2)
        op = "-" if level == 3 else "+"
        if op == "-" and x <= y:
            (w1, a, d1, x), (w2, b, d2, y) = (w2, b, d2, y), (w1, a, d1, x)
            if x == y:
                w1, x = w1 + 1, x + 1
        value = x + y if op == "+" else x - y
        return _ans(value, {"x": str(x), "y": str(y), "op": op}, f"{raw_mixed(w1, a, d1)} {op} {raw_mixed(w2, b, d2)}")


@register
class MultiplyFractions(Generator):
    id = "number.fractions.multiply"
    title = "Multiplying fractions"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "A fraction times a whole number",
        2: "Two proper fractions",
        3: "Two fractions that cancel before multiplying",
        4: "Mixed numbers",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            d = rng.randint(2, 12)
            n = _proper(rng, d)
            k = rng.randint(2, 12)
            return _ans(Fraction(n, d) * k, {"n": n, "d": d, "k": k}, rf"{raw_frac(n, d)} \times {k}")
        if level == 4:
            d1, d2 = rng.randint(2, 6), rng.randint(2, 6)
            w1, w2 = rng.randint(1, 4), rng.randint(1, 3)
            a, b = _proper(rng, d1), _proper(rng, d2)
            value = (w1 + Fraction(a, d1)) * (w2 + Fraction(b, d2))
            return _ans(value, {}, rf"{raw_mixed(w1, a, d1)} \times {raw_mixed(w2, b, d2)}")
        if level == 2:
            d1, d2 = rng.randint(2, 9), rng.randint(2, 9)
            a, b = _proper(rng, d1), _proper(rng, d2)
        else:
            # a/d1 * b/d2 where a shares a factor with d2 and b with d1
            g, h = rng.randint(2, 5), rng.randint(2, 5)
            a, b = g * rng.randint(1, 2), h * rng.randint(1, 2)
            d1 = h * rng.randint(a // h + 1, a // h + 3)  # d1 > a, shares h with b
            d2 = g * rng.randint(b // g + 1, b // g + 3)  # d2 > b, shares g with a
        value = Fraction(a, d1) * Fraction(b, d2)
        return _ans(value, {"a": a, "d1": d1, "b": b, "d2": d2}, rf"{raw_frac(a, d1)} \times {raw_frac(b, d2)}")


@register
class DivideFractions(Generator):
    id = "number.fractions.divide"
    title = "Dividing fractions"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "A fraction divided by a whole number",
        2: "A fraction divided by a fraction",
        3: "Mixed numbers",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        d1, d2 = rng.randint(2, 9), rng.randint(2, 9)
        a, b = _proper(rng, d1), _proper(rng, d2)
        if level == 1:
            k = rng.randint(2, 9)
            return _ans(Fraction(a, d1) / k, {"a": a, "d1": d1, "k": k}, rf"{raw_frac(a, d1)} \div {k}")
        if level == 2:
            return _ans(Fraction(a, d1) / Fraction(b, d2), {}, rf"{raw_frac(a, d1)} \div {raw_frac(b, d2)}")
        w1, w2 = rng.randint(1, 5), rng.randint(1, 3)
        value = (w1 + Fraction(a, d1)) / (w2 + Fraction(b, d2))
        return _ans(value, {}, rf"{raw_mixed(w1, a, d1)} \div {raw_mixed(w2, b, d2)}")


@register
class FractionOfAmount(Generator):
    id = "number.fractions.of_amount"
    title = "Finding a fraction of an amount"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Unit fractions (e.g. 1/4 of 28)", 2: "Non-unit fractions (e.g. 3/4 of 28)", 3: "Larger amounts and denominators"}

    def build(self, level: int, rng: random.Random) -> Draft:
        d = rng.randint(2, 10) if level < 3 else rng.randint(6, 25)
        n = 1 if level == 1 else rng.choice([k for k in range(2, d) if math.gcd(k, d) == 1] or [1])
        unit = rng.randint(2, 12) if level < 3 else rng.randint(11, 60)
        amount = d * unit
        ans = n * unit
        return Draft(
            instruction=rf"Find \({raw_frac(n, d)}\) of \({num(amount)}\).",
            prompt="",
            answer=num(ans),
            answer_value=ans,
            data={"n": n, "d": d, "amount": amount},
        )
