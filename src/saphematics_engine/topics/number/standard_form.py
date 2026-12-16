"""Standard form (Years 9 to 11).

Converting and calculating are separate generators. Mantissas have at most
two decimal places so every answer is exact.
"""

from __future__ import annotations

import random
from decimal import Decimal

from ...core import Draft, Generator
from ...fmt import num, strip
from ...registry import register

STRAND = "Number"
TOPIC = "Standard form"


def sf_parts(x: Decimal) -> tuple[Decimal, int]:
    """1234.5 -> (1.2345, 3). x must be positive."""
    e = x.adjusted()
    return strip(x.scaleb(-e)), e


def sf_tex(m: Decimal, e: int) -> str:
    return rf"{num(strip(m))} \times 10^{{{e}}}"


def _mantissa(rng: random.Random, dp: int = 1) -> Decimal:
    """A number from 1 up to (not including) 10 with up to ``dp`` decimal places."""
    scale = 10**dp
    return strip(Decimal(rng.randint(scale + 1, 10 * scale - 1)).scaleb(-dp))


def _draft(prompt: str, value: Decimal, instruction: str, data: dict) -> Draft:
    m, e = sf_parts(value)
    return Draft(instruction=instruction, prompt=prompt, answer=sf_tex(m, e), answer_value=(m, e), data=data)


@register
class ToStandardForm(Generator):
    id = "number.standard_form.write"
    title = "Writing numbers in standard form"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Large numbers",
        2: "Small numbers (less than 1)",
        3: "Numbers like 34 × 10⁵ that are not yet in standard form",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        m = _mantissa(rng, rng.randint(1, 2))
        if level == 1:
            value = m.scaleb(rng.randint(3, 8))
            prompt = num(strip(value))
        elif level == 2:
            value = m.scaleb(-rng.randint(1, 6))
            prompt = num(strip(value))
        else:
            shift = rng.choice([-2, -1, 1, 2])  # e.g. 34 (shift 1) or 0.34 (shift -1)
            e = rng.randint(-6, 8)
            shown = strip(m.scaleb(shift))
            value = m.scaleb(shift + e)
            prompt = sf_tex(shown, e)
        return _draft(prompt, strip(value), "Write in standard form.", {"value": str(value)})


@register
class FromStandardForm(Generator):
    id = "number.standard_form.to_ordinary"
    title = "Converting standard form to ordinary numbers"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Positive powers of 10", 2: "Negative powers of 10"}

    def build(self, level: int, rng: random.Random) -> Draft:
        m = _mantissa(rng, rng.randint(1, 2))
        e = rng.randint(2, 7) if level == 1 else -rng.randint(1, 5)
        value = strip(m.scaleb(e))
        return Draft(
            instruction="Write as an ordinary number.",
            prompt=sf_tex(m, e),
            answer=num(value),
            answer_value=value,
            data={"m": str(m), "e": e},
        )


@register
class StandardFormCalculations(Generator):
    id = "number.standard_form.calculate"
    title = "Calculating with standard form"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Multiplying (no adjusting needed)",
        2: "Multiplying where the answer needs adjusting",
        3: "Dividing",
        4: "Adding and subtracting",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        p, q = rng.randint(-5, 9), rng.randint(-5, 9)
        ins = "Work out. Give your answer in standard form."
        if level in (1, 2):
            if level == 1:
                a = strip(Decimal(rng.randint(11, 49)).scaleb(-1))
                hi = int(100 / a)  # tenths: b * 10 < 100 / a, so a * b < 10
                b = strip(Decimal(rng.randint(11, hi - 1 if hi * a == 100 else hi)).scaleb(-1))
            else:
                a = _mantissa(rng)
                lo = int(100 / a) + 1  # tenths: b * 10 > 100 / a, so a * b > 10
                b = strip(Decimal(rng.randint(lo, 99)).scaleb(-1))
            value = (a * b).scaleb(p + q)
            prompt = rf"({sf_tex(a, p)}) \times ({sf_tex(b, q)})"
        elif level == 3:
            b, c = _mantissa(rng), _mantissa(rng)
            prod = b * c
            a = prod if prod < 10 else prod / 10
            value = (a / b).scaleb(p - q)
            prompt = rf"({sf_tex(strip(a), p)}) \div ({sf_tex(b, q)})"
        else:
            a, b = _mantissa(rng), _mantissa(rng)
            q = p - rng.randint(1, 2)
            op = rng.choice("+-")
            value = a.scaleb(p) + (b.scaleb(q) if op == "+" else -b.scaleb(q))
            prompt = rf"{sf_tex(a, p)} {op} {sf_tex(b, q)}"
        return _draft(prompt, strip(value), ins, {"p": p, "q": q})
