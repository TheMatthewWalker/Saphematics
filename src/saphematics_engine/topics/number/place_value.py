"""Place value and ordering (Year 7).

Levels only make the numbers longer or closer together. Decimals have their
own generators, so an integer place-value question never needs decimals.
"""

from __future__ import annotations

import random
from decimal import Decimal

from ...core import Draft, Generator
from ...fmt import join_list, num
from ...registry import register

STRAND = "Number"


def _digits(rng: random.Random, n: int) -> list[int]:
    return [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(n - 1)]


@register
class DigitValue(Generator):
    id = "number.place_value.digit_value"
    title = "Value of a digit"
    strand = STRAND
    topic = "Place value"
    levels = {
        1: "3-digit numbers",
        2: "4- and 5-digit numbers",
        3: "6- and 7-digit numbers (up to millions)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        n = {1: 3, 2: rng.choice([4, 5]), 3: rng.choice([6, 7])}[level]
        digits = _digits(rng, n)
        pos = rng.randrange(n)
        if digits[pos] == 0:
            digits[pos] = rng.randint(1, 9)  # the asked-about digit is never 0
        value = int("".join(map(str, digits)))
        place = 10 ** (n - 1 - pos)
        answer = digits[pos] * place
        shown = num(value)
        # Underline the chosen digit: count digits, skipping the "{,}" separators.
        k, i = -1, 0
        while True:
            if shown[i].isdigit():
                k += 1
                if k == pos:
                    break
            i += 1
        shown = shown[:i] + rf"\underline{{{shown[i]}}}" + shown[i + 1 :]
        return Draft(
            instruction="What is the value of the underlined digit?",
            prompt=shown,
            answer=num(answer),
            answer_value=answer,
            data={"number": value, "position": pos},
        )


@register
class DecimalDigitValue(Generator):
    id = "number.place_value.decimal_digit_value"
    title = "Value of a digit in a decimal"
    strand = STRAND
    topic = "Place value"
    levels = {1: "Tenths", 2: "Tenths and hundredths", 3: "Up to thousandths"}

    def build(self, level: int, rng: random.Random) -> Draft:
        places = level
        whole = rng.randint(0, 99)
        dps = [rng.randint(0, 9) for _ in range(places)]
        pos = places - 1 if level == 1 else rng.randrange(places)
        dps[pos] = rng.randint(1, 9)
        dps[-1] = dps[-1] or rng.randint(1, 9)  # no trailing zero
        text = f"{whole}." + "".join(map(str, dps))
        answer = Decimal(dps[pos]).scaleb(-(pos + 1))
        shown = f"{whole}." + "".join(rf"\underline{{{d}}}" if i == pos else str(d) for i, d in enumerate(dps))
        return Draft(
            instruction="What is the value of the underlined digit?",
            prompt=shown,
            answer=format(answer, "f"),
            answer_value=answer,
            data={"number": text, "position": pos},
        )


@register
class OrderIntegers(Generator):
    id = "number.place_value.order_integers"
    title = "Ordering whole numbers"
    strand = STRAND
    topic = "Place value"
    levels = {
        1: "Five numbers up to 999",
        2: "Five 4-digit numbers sharing leading digits",
        3: "Five large numbers with the same number of digits",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            values = rng.sample(range(10, 1000), 5)
        else:
            n = 4 if level == 2 else rng.choice([6, 7])
            prefix = rng.randint(10 ** (n - 3), 10 ** (n - 2) - 1) if level == 3 else rng.randint(1, 9)
            tail = n - len(str(prefix))
            values = [prefix * 10**tail + t for t in rng.sample(range(10**tail), 5)]
        shuffled = values[:]
        rng.shuffle(shuffled)
        ordered = sorted(values)
        return Draft(
            instruction="Write these numbers in order, smallest first.",
            prompt=join_list(num(v) for v in shuffled),
            answer=join_list(num(v) for v in ordered),
            answer_value=tuple(ordered),
            data={"numbers": tuple(shuffled)},
        )


@register
class OrderDecimals(Generator):
    id = "number.place_value.order_decimals"
    title = "Ordering decimals"
    strand = STRAND
    topic = "Place value"
    levels = {
        1: "Same number of decimal places",
        2: "Different numbers of decimal places",
        3: "Up to 3 decimal places, same whole number",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        whole = rng.randint(0, 9)
        if level == 1:
            dp = rng.choice([1, 2])
            pool = [k for k in range(1, 10**dp) if dp == 1 or k % 10]
            parts = rng.sample(pool, 5)
            wholes = [rng.randint(0, 9) for _ in parts] if rng.random() < 0.3 else [whole] * 5
            values = [w + Decimal(k).scaleb(-dp) for w, k in zip(wholes, parts)]
        elif level == 2:
            tenths = rng.sample(range(1, 10), 2)  # shown with 1 d.p.
            hundredths = rng.sample([k for k in range(1, 100) if k % 10], 3)
            values = [whole + Decimal(k).scaleb(-1) for k in tenths]
            values += [whole + Decimal(k).scaleb(-2) for k in hundredths]
        else:
            values = [whole + Decimal(k).scaleb(-3) for k in rng.sample(range(1, 1000), 5)]
        values = [v.normalize() for v in values]
        values = list(dict.fromkeys(values))
        values = [v if v.as_tuple().exponent <= 0 else v.quantize(Decimal(1)) for v in values]
        shuffled = values[:]
        rng.shuffle(shuffled)
        ordered = sorted(values)
        show = lambda v: format(v, "f")  # noqa: E731
        return Draft(
            instruction="Write these decimals in order, smallest first.",
            prompt=join_list(show(v) for v in shuffled),
            answer=join_list(show(v) for v in ordered),
            answer_value=tuple(ordered),
            data={"numbers": tuple(shuffled)},
        )
