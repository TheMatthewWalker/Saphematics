"""Independent checks for the Ratio, proportion and rates of change strand."""

from __future__ import annotations

import math
import re
from decimal import Decimal
from fractions import Fraction

from check_registry import check, frac_of, maths, numbers


def _money(text: str) -> Fraction:
    return Fraction(Decimal(text.replace(r"\pounds", "").replace("{,}", "")))


def _pct(text: str) -> Fraction:
    return Fraction(Decimal(text.replace(r"\%", "").replace("{,}", "")))


def _num(text: str) -> Fraction:
    return Fraction(Decimal(text.replace("{,}", "")))


@check("ratio.percentages.of_amount")
def _(q):
    p, amount = maths(q.instruction)
    p, amount = _pct(p), _num(amount)
    assert p * amount / 100 == _num(q.answer)
    if q.level == 1:
        assert p in (10, 25, 50, 75)
    if q.level == 2:
        assert p % 5 == 0
    if q.level == 4:
        assert p.denominator != 1
    if q.level == 5:
        assert p > 100
    else:
        assert p < 100


@check("ratio.percentages.increase_decrease")
def _(q):
    amount, p = (maths(q.instruction)[0], maths(q.instruction)[1])
    amount, p = _money(amount), _pct(p)
    factor = 1 + p / 100 if q.instruction.startswith("Increase") else 1 - p / 100
    assert _money(q.answer) == amount * factor


@check("ratio.percentages.express_as_percentage")
def _(q):
    part, whole = (int(x) for x in maths(q.instruction))
    assert _pct(q.answer) == Fraction(100 * part, whole)


@check("ratio.percentages.percentage_change")
def _(q):
    old, new = (_money(x) for x in maths(q.instruction))
    change = (new - old) / old * 100
    assert ("increase" in q.instruction) == (change > 0)
    assert _pct(q.answer) == abs(change)
    if q.level == 1:
        assert _pct(q.answer).denominator == 1


@check("ratio.percentages.reverse")
def _(q):
    p, new = maths(q.instruction)
    p, new = _pct(p), _money(new)
    factor = 1 + p / 100 if "increase" in q.instruction else 1 - p / 100
    original = _money(q.answer)
    assert original * factor == new, "the original, changed by p%, gives the new price"


@check("ratio.percentages.simple_interest")
def _(q):
    principal, rate = _money(maths(q.instruction)[0]), _pct(maths(q.instruction)[1])
    years = int(re.search(r"for (\d+) years", q.instruction).group(1))
    assert _money(q.answer) == principal * (1 + rate * years / 100)


@check("ratio.percentages.compound_interest")
def _(q):
    principal, rate = _money(maths(q.instruction)[0]), _pct(maths(q.instruction)[1])
    years = int(re.search(r"after (\d+) years", q.instruction).group(1))
    down = "goes down" in q.instruction
    value = principal
    for _ in range(years):  # year by year, the way pupils are taught
        value = value * (100 - rate if down else 100 + rate) / 100
    expected = math.floor(value * 100 + Fraction(1, 2))
    assert _money(q.answer) * 100 == expected


def _ratio(text: str) -> list[Fraction]:
    return [Fraction(Decimal(x.strip())) for x in text.split(":")]


@check("ratio.ratio.simplify")
def _(q):
    shown, answer = _ratio(q.prompt), _ratio(q.answer)
    assert all(a.denominator == 1 for a in answer)
    assert math.gcd(*[int(a) for a in answer]) == 1
    k = shown[0] / answer[0]
    assert all(s == k * a for s, a in zip(shown, answer)), "same ratio"
    assert len(shown) == (3 if q.level == 2 else 2)


@check("ratio.ratio.one_to_n")
def _(q):
    a, b = _ratio(q.prompt)
    one, n = _ratio(q.answer)
    assert one == 1 and n == b / a


@check("ratio.ratio.share")
def _(q):
    ms = maths(q.instruction)
    if q.level <= 2:
        total, ratio = _money(ms[0]), [int(x) for x in ms[1].split(":")]
        shares = [Fraction(int(x)) for x in re.findall(r"\\pounds(\d+)", q.answer)]
        assert sum(shares) == total
        assert all(s * ratio[0] == shares[0] * r for s, r in zip(shares, ratio))
    else:
        ratio = [int(x) for x in ms[0].split(":")]
        given = _money(ms[1])
        total = _money(q.answer)
        unit = total / sum(ratio)
        if q.level == 3:
            assert abs(ratio[0] - ratio[1]) * unit == given
        else:
            assert ratio[0] * unit == given


@check("ratio.proportion.unitary")
def _(q):
    n1, n2 = (int(x) for x in re.findall(r"(\d+) \w", q.instruction)[:2])
    cost1 = _money(maths(q.instruction)[0])
    assert _money(q.answer) == cost1 / n1 * n2


def _proportion_check(q):
    eqs = [m.split("=")[1].strip() for m in maths(q.instruction) if "=" in m]
    x1, y1, x2 = Fraction(int(eqs[0])), frac_of(eqs[1]), Fraction(int(eqs[2]))
    text = q.instruction
    if "square root" in text or r"\sqrt{x}" in text:
        power = Fraction(1, 2)
    elif "square of" in text or "x^{2}" in text:
        power = Fraction(2)
    elif "x^{3}" in text:
        power = Fraction(3)
    else:
        power = Fraction(1)

    def p(x: Fraction) -> Fraction:
        if power.denominator == 2:
            r = math.isqrt(int(x))
            assert r * r == x
            return Fraction(r)
        return x**power

    y2 = frac_of(q.answer)
    if "inversely" in text:
        assert y1 * p(x1) == y2 * p(x2)
    else:
        assert y1 * p(x2) == y2 * p(x1)


check("ratio.proportion.direct_equation")(_proportion_check)
check("ratio.proportion.inverse_equation")(_proportion_check)


def _compound(q):
    m = re.findall(r"[Tt]he (\w+) is \\\(([\d.]+)\\\)", q.instruction)
    given = {name: Fraction(Decimal(v)) for name, v in m}
    ask = re.search(r"Work out the (\w+)", q.instruction).group(1)
    value = Fraction(Decimal(numbers(q.answer)[0]))
    measure, top, bottom = {
        "speed": ("speed", "distance", "time"),
        "density": ("density", "mass", "volume"),
        "pressure": ("pressure", "force", "area"),
    }[q.generator_id.split(".")[-1]]
    given[ask] = value
    assert given[measure] * given[bottom] == given[top]


for _id in ("ratio.compound.speed", "ratio.compound.density", "ratio.compound.pressure"):
    check(_id)(_compound)
