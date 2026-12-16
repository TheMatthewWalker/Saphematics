"""Factors, multiples and primes (Years 7 to 9).

Numbers are built from chosen primes, so every answer is known before the
question is written. HCF and LCM are separate generators; each level only makes
the numbers bigger.
"""

from __future__ import annotations

import math
import random
from collections import Counter

from ...core import Draft, Generator
from ...fmt import join_list, num
from ...registry import register

STRAND = "Number"
TOPIC = "Factors, multiples and primes"


def factors_of(n: int) -> list[int]:
    small = [d for d in range(1, math.isqrt(n) + 1) if n % d == 0]
    return sorted(set(small + [n // d for d in small]))


def is_prime(n: int) -> bool:
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))


def index_form(primes: Counter) -> str:
    parts = []
    for p in sorted(primes):
        k = primes[p]
        parts.append(str(p) if k == 1 else f"{p}^{{{k}}}")
    return r" \times ".join(parts)


@register
class ListFactors(Generator):
    id = "number.factors.list_factors"
    title = "Listing all the factors of a number"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Numbers up to 30", 2: "Numbers up to 60", 3: "Numbers up to 144"}

    def build(self, level: int, rng: random.Random) -> Draft:
        hi = {1: 30, 2: 60, 3: 144}[level]
        lo = {1: 4, 2: 31, 3: 61}[level]
        # pick a composite number so the list is interesting
        n = rng.randint(lo, hi)
        if is_prime(n):
            n = n + 1
        fs = factors_of(n)
        return Draft(
            instruction=f"List all the factors of {n}.",
            prompt="",
            answer=join_list(map(str, fs)),
            answer_value=tuple(fs),
            data={"n": n},
        )


@register
class FindPrimes(Generator):
    id = "number.factors.find_primes"
    title = "Spotting prime numbers"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Numbers up to 30", 2: "Numbers up to 100"}

    def build(self, level: int, rng: random.Random) -> Draft:
        hi = 30 if level == 1 else 100
        primes = [p for p in range(2, hi + 1) if is_prime(p)]
        others = [n for n in range(1, hi + 1) if not is_prime(n)]
        k = rng.randint(1, 3)
        chosen = rng.sample(primes, k) + rng.sample(others, 6 - k)
        rng.shuffle(chosen)
        found = sorted(n for n in chosen if is_prime(n))
        return Draft(
            instruction="Which of these numbers are prime?",
            prompt=join_list(map(str, chosen)),
            answer=join_list(map(str, found)),
            answer_value=tuple(found),
            data={"numbers": tuple(chosen)},
        )


@register
class PrimeFactorisation(Generator):
    id = "number.factors.prime_factorisation"
    title = "Writing a number as a product of prime factors"
    strand = STRAND
    topic = TOPIC
    levels = {
        1: "Numbers up to 100, primes 2, 3 and 5",
        2: "Numbers up to 1000, primes up to 7",
        3: "Numbers up to 5000, primes up to 13",
    }
    SETUP = {1: ([2, 3, 5], 100), 2: ([2, 3, 5, 7], 1000), 3: ([2, 3, 5, 7, 11, 13], 5000)}

    def build(self, level: int, rng: random.Random) -> Draft:
        pool, cap = self.SETUP[level]
        first, second = rng.sample(pool, 2)  # at least two different primes
        chosen = Counter([first, second])
        n = first * second
        for _ in range(rng.randint(1, 5)):
            fits = [p for p in pool if n * p <= cap]
            if not fits:
                break
            p = rng.choice(fits)
            chosen[p] += 1
            n *= p
        return Draft(
            instruction=f"Write {num(n)} as a product of its prime factors. Give your answer in index form.",
            prompt="",
            answer=index_form(chosen),
            answer_value=tuple(sorted(chosen.items())),
            data={"n": n},
        )


def _pair_with_hcf(rng: random.Random, level: int) -> tuple[int, int]:
    """Two numbers a = g*m, b = g*n with m, n coprime and distinct."""
    g = rng.randint(2, {1: 5, 2: 12, 3: 30}[level])
    top = {1: 30, 2: 100, 3: 999}[level] // g
    m = rng.randint(1, top - 1)
    n = rng.choice([k for k in range(m + 1, top + 1) if math.gcd(m, k) == 1])  # m+1 always qualifies
    return g * m, g * n


@register
class HighestCommonFactor(Generator):
    id = "number.factors.hcf"
    title = "Highest common factor (HCF)"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Numbers up to 30", 2: "Numbers up to 100", 3: "Numbers up to 999"}

    def build(self, level: int, rng: random.Random) -> Draft:
        a, b = _pair_with_hcf(rng, level)
        h = math.gcd(a, b)
        return Draft(
            instruction=f"Find the highest common factor (HCF) of {a} and {b}.",
            prompt="",
            answer=str(h),
            answer_value=h,
            data={"a": a, "b": b},
        )


@register
class LowestCommonMultiple(Generator):
    id = "number.factors.lcm"
    title = "Lowest common multiple (LCM)"
    strand = STRAND
    topic = TOPIC
    levels = {1: "Numbers up to 12", 2: "Numbers up to 30", 3: "Numbers up to 100"}

    def build(self, level: int, rng: random.Random) -> Draft:
        hi = {1: 12, 2: 30, 3: 100}[level]
        a = rng.randint(2, hi - 1)
        # mostly avoid "one divides the other", which makes the LCM trivial
        others = [k for k in range(a + 1, hi + 1) if k % a] or [a + 1]
        b = rng.choice(others)
        lcm = math.lcm(a, b)
        return Draft(
            instruction=f"Find the lowest common multiple (LCM) of {a} and {b}.",
            prompt="",
            answer=num(lcm),
            answer_value=lcm,
            data={"a": a, "b": b},
        )
