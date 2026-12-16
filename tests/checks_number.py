"""Independent checks for the Number strand."""

from __future__ import annotations

import math
import re
from decimal import Decimal
from fractions import Fraction

import sympy as sp

from check_registry import check, digits_count, frac_of, ints, items, maths, numbers
from latex_check import school_round, to_sympy


def _plain(text: str) -> str:
    return text.replace("{,}", "")


def _carries(a: int, b: int) -> bool:
    while a or b:
        if a % 10 + b % 10 >= 10:
            return True
        a, b = a // 10, b // 10
    return False


def _borrows(a: int, b: int) -> bool:
    while a or b:
        if a % 10 < b % 10:
            return True
        a, b = a // 10, b // 10
    return False


# ---------------------------------------------------------------- integers


@check("number.integers.add_no_carry")
def _(q):
    a, b = ints(q.prompt)
    assert not _carries(a, b) and q.answer_value == a + b


@check("number.integers.add_with_carry")
def _(q):
    a, b = ints(q.prompt)
    assert _carries(a, b) and q.answer_value == a + b


@check("number.integers.subtract_no_borrow")
def _(q):
    a, b = (int(t) for t in q.prompt.split(" - "))
    assert a >= b and not _borrows(a, b) and q.answer_value == a - b


@check("number.integers.subtract_with_borrow")
def _(q):
    a, b = (int(t) for t in q.prompt.split(" - "))
    assert a > b and _borrows(a, b) and q.answer_value == a - b


def _expr_value(q) -> sp.Expr:
    return to_sympy(q.prompt)


@check("number.integers.times_tables")
def _(q):
    if r"\square" in q.prompt:
        t, product = ints(q.prompt)
        assert int(q.answer) * t == product
        return
    a, b = ints(q.prompt)
    tables = {1: {2, 5, 10}, 2: {3, 4}, 3: {6, 7, 8, 9}, 4: {11, 12}}[q.level]
    assert a in tables or b in tables, "uses only this level's tables"
    assert int(q.answer) == a * b


@check("number.integers.short_multiplication")
def _(q):
    a, b = ints(q.prompt)
    assert digits_count(a) == q.level + 1 and 2 <= b <= 9
    assert int(_plain(q.answer)) == a * b


@check("number.integers.long_multiplication")
def _(q):
    a, b = ints(q.prompt)
    assert (digits_count(a), digits_count(b)) == {1: (2, 2), 2: (3, 2), 3: (4, 2), 4: (3, 3)}[q.level]
    assert int(_plain(q.answer)) == a * b


@check("number.integers.short_division")
def _(q):
    a, d = ints(q.prompt)
    assert 2 <= d <= 9 and digits_count(a) == q.level + 1
    assert a % d == 0 and int(_plain(q.answer)) * d == a


@check("number.integers.division_remainders")
def _(q):
    a, d = ints(q.prompt)
    quotient, remainder = (int(t) for t in re.findall(r"\d+", _plain(q.answer)))
    assert digits_count(a) == q.level + 1
    assert 0 < remainder < d and quotient * d + remainder == a


@check("number.integers.long_division")
def _(q):
    a, d = ints(q.prompt)
    assert 11 <= d <= 99 and digits_count(a) == q.level + 2
    assert a % d == 0 and int(_plain(q.answer)) * d == a


@check("number.integers.order_of_operations")
def _(q):
    assert _expr_value(q) == int(_plain(q.answer))
    assert int(_plain(q.answer)) >= 0
    if q.level < 3:
        assert "^" not in q.prompt and r"\div" not in q.prompt
    if q.level == 1:
        assert "(" not in q.prompt


# ---------------------------------------------------------------- place value


@check("number.place_value.digit_value")
def _(q):
    plain = _plain(q.prompt)
    m = re.search(r"\\underline\{(\d)\}", plain)
    before, after = plain[: m.start()], plain[m.end() :]
    digit = int(m.group(1))
    assert digit != 0
    assert int(_plain(q.answer)) == digit * 10 ** len(after)
    assert len(before) + 1 + len(after) in {1: {3}, 2: {4, 5}, 3: {6, 7}}[q.level]


@check("number.place_value.decimal_digit_value")
def _(q):
    m = re.search(r"\\underline\{(\d)\}", q.prompt)
    after_point = q.prompt.split(".")[1]
    position = after_point.index(r"\underline") + 1  # 1 = tenths
    assert Decimal(q.answer) == Decimal(m.group(1)) / Decimal(10) ** position
    assert position <= q.level


def _is_sorted_version(prompt: str, answer: str) -> None:
    shown = [Decimal(_plain(x)) for x in items(prompt)]
    given = [Decimal(_plain(x)) for x in items(answer)]
    assert given == sorted(shown)


@check("number.place_value.order_integers")
def _(q):
    _is_sorted_version(q.prompt, q.answer)


@check("number.place_value.order_decimals")
def _(q):
    _is_sorted_version(q.prompt, q.answer)
    if q.level >= 2:
        wholes = {x.split(".")[0] for x in items(q.prompt)}
        assert len(wholes) == 1, "same whole number, so only the decimals decide"


# ---------------------------------------------------------------- rounding


def _round_to_unit(x: Fraction, unit: Fraction) -> Fraction:
    return math.floor(x / unit + Fraction(1, 2)) * unit


@check("number.rounding.nearest_10_100_1000")
def _(q):
    unit = int(_plain(q.instruction.split("nearest ")[1].rstrip(".")))
    n = int(_plain(q.prompt))
    assert int(_plain(q.answer)) == _round_to_unit(Fraction(n), Fraction(unit))
    if q.level == 4:
        changed = sum(1 for x, y in zip(str(n).zfill(8), _plain(q.answer).zfill(8)) if x != y)
        assert changed >= 3, "rolls over into at least one more column"
    else:
        assert unit == 10**q.level


@check("number.rounding.decimal_places")
def _(q):
    places = 0 if "whole" in q.instruction else int(re.search(r"(\d) decimal", q.instruction).group(1))
    x = Fraction(Decimal(q.prompt))
    expected = _round_to_unit(x, Fraction(1, 10**places))
    assert Fraction(Decimal(q.answer)) == expected
    shown_places = len(q.answer.split(".")[1]) if "." in q.answer else 0
    assert shown_places == places, "trailing zeros are kept (4.0, not 4)"


@check("number.rounding.significant_figures")
def _(q):
    sf = int(re.search(r"(\d) significant", q.instruction).group(1))
    x = Fraction(Decimal(_plain(q.prompt)))
    lead = math.floor(sp.log(sp.Rational(x.numerator, x.denominator), 10))
    unit = Fraction(10) ** (lead - sf + 1)
    expected = _round_to_unit(x, unit)
    assert Fraction(Decimal(_plain(q.answer))) == expected
    if q.level <= 2:
        assert x.denominator == 1
    if q.level == 4:
        assert x < 1


@check("number.rounding.estimate")
def _(q):
    nums = [Fraction(n) for n in numbers(q.prompt)]

    def one_sf(v: Fraction) -> Fraction:
        lead = math.floor(sp.log(sp.Rational(v.numerator, v.denominator), 10))
        return _round_to_unit(v, Fraction(10) ** lead)

    r = [one_sf(v) for v in nums]
    expected = r[0] * r[1] / (r[2] if len(r) == 3 else 1)
    assert Fraction(Decimal(_plain(q.answer))) == expected
    assert all(a != b for a, b in zip(nums, r)), "every number actually needs rounding"


@check("number.rounding.error_intervals")
def _(q):
    rounded = Fraction(Decimal(_plain(maths(q.instruction)[1])))
    low, high = (Fraction(Decimal(_plain(t))) for t in re.split(r"\\leq [a-z] <", q.answer))
    if "truncated" in q.instruction:
        assert high - low in (1, Fraction(1, 10)) and low == rounded
    else:
        assert (low + high) / 2 == rounded
        width = high - low
        if "nearest" in q.instruction:
            unit = Fraction(int(re.search(r"nearest (\d+)", q.instruction).group(1))) if "whole" not in q.instruction else 1
            assert width == unit
        # every value inside rounds back to the printed result
        for v in (low, (low + high) / 2, high - Fraction(1, 10**6)):
            assert _round_to_unit(v, width) == rounded


# ---------------------------------------------------------------- negatives


@check("number.negatives.add_subtract")
def _(q):
    value = to_sympy(q.prompt)
    assert value == int(q.answer)
    assert "-" in q.prompt or int(q.answer) < 0
    if q.level == 3:
        assert "+ (-" in q.prompt
    if q.level == 4:
        assert "- (-" in q.prompt


@check("number.negatives.multiply_divide")
def _(q):
    assert to_sympy(q.prompt) == int(q.answer)
    assert "-" in q.prompt


# ---------------------------------------------------------------- factors


@check("number.factors.list_factors")
def _(q):
    n = ints(q.instruction)[0]
    assert [int(x) for x in items(q.answer)] == [d for d in range(1, n + 1) if n % d == 0]
    assert not sp.isprime(n)


@check("number.factors.find_primes")
def _(q):
    shown = [int(x) for x in items(q.prompt)]
    assert [int(x) for x in items(q.answer)] == sorted(n for n in shown if sp.isprime(n))


@check("number.factors.prime_factorisation")
def _(q):
    n = ints(q.instruction)[0]
    expected = sp.factorint(n)
    got = {}
    for part in q.answer.split(r" \times "):
        base, _, power = part.partition("^")
        got[int(base)] = int(power.strip("{}")) if power else 1
    assert got == expected
    assert n <= {1: 100, 2: 1000, 3: 5000}[q.level]


@check("number.factors.hcf")
def _(q):
    a, b = ints(q.instruction)
    assert int(q.answer) == sp.gcd(a, b) and int(q.answer) > 1


@check("number.factors.lcm")
def _(q):
    a, b = ints(q.instruction)
    assert int(_plain(q.answer)) == sp.ilcm(a, b)


# ---------------------------------------------------------------- powers


def _power_parts(text: str) -> tuple[int, int]:
    base, power = re.fullmatch(r"(\d+)\^\{(-?\d+)\}", text).groups()
    return int(base), int(power)


@check("number.powers.squares_cubes")
def _(q):
    assert to_sympy(q.prompt) == int(_plain(q.answer))


@check("number.powers.roots")
def _(q):
    assert to_sympy(q.prompt) == int(q.answer)


def _single_power_check(q):
    base, power = _power_parts(q.answer)
    assert to_sympy(q.prompt) == sp.Integer(base) ** power
    assert power >= 1, "only positive indices in the index-law generators"
    bases = {int(b) for b in re.findall(r"(\d+)\^", q.prompt)}
    assert bases == {base}


for _id in ("number.indices.multiply_powers", "number.indices.divide_powers", "number.indices.power_of_power", "number.indices.combined"):
    check(_id)(_single_power_check)


@check("number.indices.zero_negative")
def _(q):
    assert to_sympy(q.prompt) == to_sympy(q.answer)


@check("number.indices.fractional")
def _(q):
    assert sp.simplify(to_sympy(q.prompt) - to_sympy(q.answer)) == 0
    assert "frac" in q.prompt.split("^")[1]
    if q.level >= 3 and q.level != 4:
        assert "^{-" in q.prompt


# ---------------------------------------------------------------- standard form


def _sf(text: str) -> Fraction:
    m, e = re.fullmatch(r"([\d.]+) \\times 10\^\{(-?\d+)\}", text).groups()
    assert 1 <= Decimal(m) < 10, "mantissa between 1 and 10"
    return Fraction(Decimal(m)) * Fraction(10) ** int(e)


@check("number.standard_form.write")
def _(q):
    if r"\times" in q.prompt:
        m, e = re.fullmatch(r"([\d.]+) \\times 10\^\{(-?\d+)\}", q.prompt).groups()
        value = Fraction(Decimal(m)) * Fraction(10) ** int(e)
        assert not 1 <= Decimal(m) < 10
    else:
        value = Fraction(Decimal(_plain(q.prompt)))
    assert _sf(q.answer) == value


@check("number.standard_form.to_ordinary")
def _(q):
    assert Fraction(Decimal(_plain(q.answer))) == _sf(q.prompt)


@check("number.standard_form.calculate")
def _(q):
    expected = to_sympy(q.prompt)  # exact: decimals are parsed as fractions
    assert expected.is_Rational
    assert sp.Rational(str(_sf(q.answer))) == expected


# ---------------------------------------------------------------- surds


def _surd_check(q):
    assert sp.simplify(to_sympy(q.prompt) - to_sympy(q.answer)) == 0
    for inner in re.findall(r"\\sqrt\{(\d+)\}", q.answer):
        n = int(inner)
        assert all(n % (k * k) for k in range(2, math.isqrt(n) + 1)), "surd fully simplified"


for _id in ("number.surds.simplify", "number.surds.add_subtract", "number.surds.multiply"):
    check(_id)(_surd_check)


@check("number.surds.rationalise")
def _(q):
    assert sp.simplify(to_sympy(q.prompt) - to_sympy(q.answer)) == 0
    denominator = sp.denom(sp.together(to_sympy(q.answer)))
    assert denominator.is_Integer, "no surd left in the denominator"


# ---------------------------------------------------------------- fractions


def _value_equals(prompt: str, answer: str) -> Fraction:
    """Mixed numbers in the prompt are turned into sums before parsing."""
    expr = re.sub(r"(\d+)\\frac\{(\d+)\}\{(\d+)\}", r"(\1 + \\frac{\2}{\3})", prompt)
    value = to_sympy(expr)
    got = frac_of(answer)
    assert sp.Rational(got.numerator, got.denominator) == value
    return got


def _simplest(answer: str) -> None:
    for n, d in re.findall(r"\\frac\{(\d+)\}\{(\d+)\}", answer):
        assert math.gcd(int(n), int(d)) == 1, "answer in simplest form"
        if re.match(r"^-?\\frac", answer):
            pass


def _fraction_parts(prompt: str) -> list[tuple[int, int]]:
    return [(int(n), int(d)) for n, d in re.findall(r"\\frac\{(\d+)\}\{(\d+)\}", prompt)]


@check("number.fractions.simplify")
def _(q):
    (n, d), = _fraction_parts(q.prompt)
    assert math.gcd(n, d) > 1
    assert frac_of(q.answer) == Fraction(n, d)
    _simplest(q.answer)


@check("number.fractions.equivalent")
def _(q):
    left, right = q.prompt.split(" = ")
    (n, d), = _fraction_parts(left)
    target = int(re.search(r"\{(\d+)\}$", right).group(1))
    assert Fraction(int(q.answer), target) == Fraction(n, d)


@check("number.fractions.improper_to_mixed")
def _(q):
    (n, d), = _fraction_parts(q.prompt)
    assert n > d
    assert frac_of(q.answer) == Fraction(n, d) and re.match(r"\d+\\frac", q.answer)


@check("number.fractions.mixed_to_improper")
def _(q):
    w, n, d = (int(x) for x in re.fullmatch(r"(\d+)\\frac\{(\d+)\}\{(\d+)\}", q.prompt).groups())
    (an, ad), = _fraction_parts(q.answer)
    assert Fraction(an, ad) == w + Fraction(n, d) and an > ad


@check("number.fractions.add_subtract_same_denominator")
def _(q):
    parts = _fraction_parts(q.prompt)
    assert len({d for _, d in parts}) == 1, "same denominator"
    got = _value_equals(q.prompt, q.answer)
    _simplest(q.answer)
    assert got > 0
    if q.level == 1:
        a, b = parts[0][0], parts[1][0]
        total = a + b if "+" in q.prompt else a - b
        assert math.gcd(total, parts[0][1]) == 1, "already in simplest form"
    if q.level == 2:
        a, b = parts[0][0], parts[1][0]
        total = a + b if "+" in q.prompt else a - b
        assert math.gcd(total, parts[0][1]) > 1, "needs simplifying"
    if q.level == 3:
        assert got > 1


@check("number.fractions.add_subtract_related_denominators")
def _(q):
    (a, d1), (b, d2) = _fraction_parts(q.prompt)
    assert d1 != d2 and (d1 % d2 == 0 or d2 % d1 == 0)
    assert _value_equals(q.prompt, q.answer) > 0
    _simplest(q.answer)


@check("number.fractions.add_subtract_different_denominators")
def _(q):
    (a, d1), (b, d2) = _fraction_parts(q.prompt)
    assert d1 % d2 and d2 % d1, "neither denominator is a multiple of the other"
    if q.level < 3:
        assert math.gcd(d1, d2) == 1
    else:
        assert math.gcd(d1, d2) > 1
    assert _value_equals(q.prompt, q.answer) > 0
    _simplest(q.answer)


@check("number.fractions.add_subtract_mixed_numbers")
def _(q):
    assert _value_equals(q.prompt, q.answer) > 0
    _simplest(q.answer)


@check("number.fractions.multiply")
def _(q):
    _value_equals(q.prompt, q.answer)
    _simplest(q.answer)


@check("number.fractions.divide")
def _(q):
    _value_equals(q.prompt, q.answer)
    _simplest(q.answer)


@check("number.fractions.of_amount")
def _(q):
    n, d = _fraction_parts(q.instruction)[0]
    amount = int(_plain(maths(q.instruction)[1]))
    assert Fraction(n, d) * amount == int(_plain(q.answer))
    if q.level == 1:
        assert n == 1


# ---------------------------------------------------------------- decimals and FDP


def _dec_eval(q):
    value = to_sympy(q.prompt)
    assert value == sp.Rational(_plain(q.answer))


for _id in ("number.decimals.add_subtract", "number.decimals.multiply", "number.decimals.divide", "number.decimals.powers_of_ten"):
    check(_id)(_dec_eval)


@check("number.fdp.fraction_to_decimal")
def _(q):
    (n, d), = _fraction_parts(q.prompt)
    assert Fraction(Decimal(q.answer)) == Fraction(n, d)


@check("number.fdp.decimal_to_fraction")
def _(q):
    assert frac_of(q.answer) == Fraction(Decimal(q.prompt))
    _simplest(q.answer)


@check("number.fdp.percentage_decimal")
def _(q):
    if "%" in q.prompt:
        assert Decimal(_plain(q.answer)) * 100 == Decimal(_plain(q.prompt.replace(r"\%", "")))
    else:
        assert Decimal(_plain(q.prompt)) * 100 == Decimal(_plain(q.answer.replace(r"\%", "")))


@check("number.fdp.fraction_to_percentage")
def _(q):
    (n, d), = _fraction_parts(q.prompt)
    assert Fraction(Decimal(q.answer.replace(r"\%", ""))) == Fraction(100 * n, d)


@check("number.fdp.recurring_to_fraction")
def _(q):
    # expand the recurring decimal to 40 places and compare with the fraction
    m = re.fullmatch(r"0\.(\d*)\\dot\{(\d)\}(\d*)(?:\\dot\{(\d)\})?", q.prompt)
    pre, first, middle, last = m.group(1), m.group(2), m.group(3), m.group(4)
    rep = first + middle + (last or "")
    digits = (pre + rep * 40)[:40]
    got = frac_of(q.answer)
    approx = Fraction(int(digits), 10**40)
    assert abs(got - approx) < Fraction(1, 10**38)
    _simplest(q.answer)
