"""Powers, roots and index laws with numbers (Years 7 to 11).

Each index law is its own generator. Zero and negative indices, and fractional
indices, are separate generators too, so a "multiply powers" question never
needs a negative index.
"""

from __future__ import annotations

import random
from fractions import Fraction

from ...core import Draft, Generator
from ...fmt import frac, num
from ...registry import register

STRAND = "Number"
TOPIC = "Powers and roots"


def _power(base: int, k: int) -> str:
    return f"{base}^{{{k}}}"


@register
class SquaresAndCubes(Generator):
    id = "number.powers.squares_cubes"
    title = "Square and cube numbers"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Squares up to 10²", 2: "Squares up to 15²", 3: "Cubes (1 to 5 and 10)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 3:
            n, k = rng.choice([1, 2, 3, 4, 5, 10]), 3
        else:
            n, k = rng.randint(1, 10 if level == 1 else 15), 2
        return Draft(prompt=_power(n, k), answer=num(n**k), answer_value=n**k, data={"n": n, "k": k})


@register
class SquareAndCubeRoots(Generator):
    id = "number.powers.roots"
    title = "Square and cube roots"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Square roots up to √100", 2: "Square roots up to √225", 3: "Cube roots"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 3:
            n = rng.choice([1, 2, 3, 4, 5, 10])
            prompt = rf"\sqrt[3]{{{n**3}}}"
        else:
            n = rng.randint(1, 10 if level == 1 else 15)
            prompt = rf"\sqrt{{{n * n}}}"
        return Draft(prompt=prompt, answer=str(n), answer_value=n, data={"n": n})


class _IndexLaw(Generator):
    strand = STRAND
    topic = "Index laws"
    levels = {1: "Small indices", 2: "Larger indices", 3: "Including a power of 1 written without an index"}

    def _exponents(self, rng: random.Random, level: int) -> tuple[int, int]:
        hi = 9 if level == 1 else 25
        return rng.randint(2, hi), rng.randint(2, hi)


@register
class IndexLawMultiply(_IndexLaw):
    id = "number.indices.multiply_powers"
    title = "Index laws: multiplying powers"

    def build(self, level: int, rng: random.Random) -> Draft:
        base = rng.randint(2, 12)
        m, n = self._exponents(rng, level)
        left = str(base) if level == 3 else _power(base, m)
        m = 1 if level == 3 else m
        ans = m + n
        return Draft(
            instruction="Write as a single power.",
            prompt=rf"{left} \times {_power(base, n)}",
            answer=_power(base, ans),
            answer_value=(base, ans),
            data={"base": base, "m": m, "n": n},
        )


@register
class IndexLawDivide(_IndexLaw):
    id = "number.indices.divide_powers"
    title = "Index laws: dividing powers"

    def build(self, level: int, rng: random.Random) -> Draft:
        base = rng.randint(2, 12)
        m, n = self._exponents(rng, level)
        n = 1 if level == 3 else n
        m = m + n + 1  # answer index is at least 2, never zero or negative
        ans = m - n
        right = str(base) if level == 3 else _power(base, n)
        return Draft(
            instruction="Write as a single power.",
            prompt=rf"{_power(base, m)} \div {right}",
            answer=_power(base, ans),
            answer_value=(base, ans),
            data={"base": base, "m": m, "n": n},
        )


@register
class IndexLawPowerOfPower(_IndexLaw):
    id = "number.indices.power_of_power"
    title = "Index laws: a power of a power"
    levels = {1: "Small indices", 2: "Larger indices"}

    def build(self, level: int, rng: random.Random) -> Draft:
        base = rng.randint(2, 12)
        hi = 6 if level == 1 else 15
        m, n = rng.randint(2, hi), rng.randint(2, hi)
        return Draft(
            instruction="Write as a single power.",
            prompt=rf"\left({_power(base, m)}\right)^{{{n}}}",
            answer=_power(base, m * n),
            answer_value=(base, m * n),
            data={"base": base, "m": m, "n": n},
        )


@register
class IndexLawsCombined(_IndexLaw):
    id = "number.indices.combined"
    title = "Index laws: combining the laws"
    levels = {1: "Multiply then divide", 2: "Including a power of a power"}

    def build(self, level: int, rng: random.Random) -> Draft:
        base = rng.randint(2, 9)
        a, b = rng.randint(2, 9), rng.randint(2, 9)
        if level == 1:
            c = rng.randint(1, a + b - 2)
            top, ans = rf"{_power(base, a)} \times {_power(base, b)}", a + b - c
        else:
            c = rng.randint(1, a * b - 2)
            top, ans = rf"\left({_power(base, a)}\right)^{{{b}}}", a * b - c
        return Draft(
            instruction="Write as a single power.",
            prompt=rf"\frac{{{top}}}{{{_power(base, c)}}}",
            answer=_power(base, ans),
            answer_value=(base, ans),
            data={"base": base, "a": a, "b": b, "c": c},
        )


@register
class ZeroAndNegativeIndices(Generator):
    id = "number.indices.zero_negative"
    title = "Zero and negative indices"
    strand = STRAND
    topic = "Index laws"
    levels = {
        1: "Index of 0 or -1",
        2: "Negative indices (e.g. 2⁻³)",
        3: "Negative powers of fractions (e.g. (2/3)⁻²)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 3:
            b = rng.randint(2, 5)
            a = rng.choice([k for k in range(1, 6) if k != b and Fraction(k, b).denominator == b])
            k = rng.randint(1, 3)
            value = Fraction(b, a) ** k
            prompt = rf"\left(\frac{{{a}}}{{{b}}}\right)^{{-{k}}}"
            data = {"a": a, "b": b, "k": k}
        else:
            base = rng.randint(2, 12)
            k = rng.choice([0, -1]) if level == 1 else -rng.randint(2, 3 if base <= 5 else 2)
            value = Fraction(base) ** k
            prompt = _power(base, k)
            data = {"base": base, "k": k}
        return Draft(prompt=prompt, answer=frac(value), answer_value=value, data=data)


@register
class FractionalIndices(Generator):
    id = "number.indices.fractional"
    title = "Fractional indices"
    strand = STRAND
    topic = "Index laws"
    levels = {
        1: "Unit fractions, e.g. 8^(1/3)",
        2: "Non-unit fractions, e.g. 8^(2/3)",
        3: "Negative fractional indices",
        4: "Fractions raised to fractional powers",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        n = rng.choice([2, 2, 3])
        root = rng.randint(2, 10 if n == 2 else 5)
        m = 1 if level == 1 else rng.randint(2, 3 if root <= 4 else 2)
        if m % n == 0:
            m += 1
        sign = -1 if level >= 3 else 1
        if level == 4:
            top = rng.choice([t for t in range(1, root) if Fraction(t, root).denominator == root])
            base = Fraction(top**n, root**n)
            sign = rng.choice([-1, 1])
            value = (Fraction(top, root) ** m) ** sign
            base_tex = rf"\left(\frac{{{base.numerator}}}{{{base.denominator}}}\right)"
        else:
            base = root**n
            value = Fraction(root) ** (m * sign)
            base_tex = str(base)
        exp = f"{'-' if sign < 0 else ''}\\frac{{{m}}}{{{n}}}"
        return Draft(
            prompt=f"{base_tex}^{{{exp}}}",
            answer=frac(value),
            answer_value=value,
            data={"base": str(base), "m": m, "n": n, "sign": sign},
        )
