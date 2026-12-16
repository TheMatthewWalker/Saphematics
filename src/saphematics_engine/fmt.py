"""Shared helpers for writing numbers and expressions as LaTeX, and for exact
rounding. Every generator uses these, so all questions look the same.

Nothing here uses floats: values are ``int``, ``Fraction`` or ``Decimal``.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, getcontext
from fractions import Fraction
from typing import Iterable, Mapping, Sequence

getcontext().prec = 60

# Pi to 60 decimal places, so rounding to a few places is always exact.
PI = Decimal("3.141592653589793238462643383279502884197169399375105820974944")


# --------------------------------------------------------------------------
# Numbers
# --------------------------------------------------------------------------


def num(n: int | Decimal | Fraction) -> str:
    """An integer or terminating decimal as LaTeX, with a thousands comma for
    numbers of five digits or more (UK convention: 12,345 but 4500)."""
    if isinstance(n, Fraction):
        if n.denominator != 1:
            raise ValueError("use frac() for non-integer fractions")
        n = n.numerator
    if isinstance(n, Decimal):
        text = format(n, "f")
    else:
        text = str(n)
    sign = ""
    if text.startswith("-"):
        sign, text = "-", text[1:]
    whole, _, frac_part = text.partition(".")
    if len(whole) >= 5:
        groups = []
        while whole:
            groups.insert(0, whole[-3:])
            whole = whole[:-3]
        whole = "{,}".join(groups)
    return sign + whole + ("." + frac_part if frac_part else "")


def dec(x: Decimal | int | Fraction, places: int | None = None) -> Decimal:
    """Exact Decimal. A Fraction must terminate. ``places`` keeps trailing zeros."""
    if isinstance(x, Fraction):
        d = x.denominator
        while d % 2 == 0:
            d //= 2
        while d % 5 == 0:
            d //= 5
        if d != 1:
            raise ValueError(f"{x} does not terminate")
        value = Decimal(x.numerator) / Decimal(x.denominator)
    else:
        value = Decimal(x)
    if places is not None:
        return value.quantize(Decimal(1).scaleb(-places))
    return strip(value)


def strip(x: Decimal) -> Decimal:
    """Remove trailing zeros without switching to exponent form (1E+2)."""
    x = x.normalize()
    if x == x.to_integral_value():
        return x.quantize(Decimal(1))
    return x


def round_dp(x: Decimal | Fraction | int, places: int) -> Decimal:
    """Round half up to ``places`` decimal places (school rounding)."""
    if isinstance(x, Fraction):
        x = Decimal(x.numerator) / Decimal(x.denominator)
    return Decimal(x).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def round_sf(x: Decimal | int, sf: int) -> Decimal:
    """Round half up to ``sf`` significant figures. Keeps significant zeros
    (0.0998 to 2 s.f. is 0.10). Large results are plain integers (5000)."""
    x = Decimal(x)
    if x == 0:
        return Decimal(0)
    exponent = x.adjusted()  # position of the leading digit
    places = sf - 1 - exponent
    rounded = x.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    if rounded.adjusted() > exponent:  # e.g. 9.96 -> 10.0: one digit too many
        places -= 1
        rounded = rounded.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    if places <= 0:
        return Decimal(int(rounded))
    return rounded


# --------------------------------------------------------------------------
# Fractions
# --------------------------------------------------------------------------


def frac(x: Fraction | int) -> str:
    """Simplest form: 3/4 -> \\frac{3}{4}, -1/2 -> -\\frac{1}{2}, 4/1 -> 4."""
    x = Fraction(x)
    if x.denominator == 1:
        return num(x.numerator)
    sign = "-" if x < 0 else ""
    return rf"{sign}\frac{{{abs(x.numerator)}}}{{{x.denominator}}}"


def raw_frac(n: int, d: int) -> str:
    """A fraction exactly as given, not simplified (for questions)."""
    return rf"\frac{{{n}}}{{{d}}}"


def mixed(x: Fraction | int) -> str:
    """Mixed number: 7/3 -> 2\\frac{1}{3}. Proper fractions and integers as usual."""
    x = Fraction(x)
    if x.denominator == 1 or abs(x) < 1:
        return frac(x)
    sign = "-" if x < 0 else ""
    whole, rest = divmod(abs(x.numerator), x.denominator)
    return rf"{sign}{whole}\frac{{{rest}}}{{{x.denominator}}}"


def raw_mixed(whole: int, n: int, d: int) -> str:
    return rf"{whole}\frac{{{n}}}{{{d}}}"


# --------------------------------------------------------------------------
# Algebra
# --------------------------------------------------------------------------


def coef_term(coef: int | Fraction, body: str, first: bool) -> str:
    """One term of a sum. ``body`` is the letters part ('' for a constant).
    Coefficients of 1 and -1 are hidden in front of letters."""
    coef = Fraction(coef)
    sign = "-" if coef < 0 else "+"
    mag = abs(coef)
    if body and mag == 1:
        mag_text = ""
    elif mag.denominator == 1:
        mag_text = str(mag.numerator)
    else:
        mag_text = frac(mag)
    text = mag_text + body
    if first:
        return ("-" if sign == "-" else "") + text
    return f" {sign} {text}"


def monomial(powers: Mapping[str, int] | Sequence[tuple[str, int]]) -> str:
    """{'x': 2, 'y': 1} -> 'x^{2}y'. Letters in the order given."""
    items = powers.items() if isinstance(powers, Mapping) else powers
    out = ""
    for letter, p in items:
        if p == 0:
            continue
        out += letter if p == 1 else f"{letter}^{{{p}}}"
    return out


def terms(pairs: Iterable[tuple[int | Fraction, str]]) -> str:
    """Join (coefficient, letters) pairs into a sum, skipping zero terms.
    An empty sum is '0'."""
    out = ""
    for coef, body in pairs:
        if coef == 0:
            continue
        out += coef_term(coef, body, first=(out == ""))
    return out or "0"


def poly(coeffs: Sequence[int | Fraction], var: str = "x") -> str:
    """Highest power first: [1, -3, 2] -> 'x^{2} - 3x + 2'."""
    deg = len(coeffs) - 1
    pairs = []
    for i, c in enumerate(coeffs):
        p = deg - i
        body = "" if p == 0 else (var if p == 1 else f"{var}^{{{p}}}")
        pairs.append((c, body))
    return terms(pairs)


def linear(a: int | Fraction, b: int | Fraction, var: str = "x") -> str:
    """a*var + b."""
    return poly([a, b], var)


def bracket(expr: str) -> str:
    return rf"\left({expr}\right)"


def signed(n: int | Fraction | Decimal) -> str:
    """A number in brackets if negative, for substituting: 3 \\times (-2)."""
    text = frac(n) if isinstance(n, (int, Fraction)) else num(n)
    return f"({text})" if n < 0 else text


LIST_SEP = r",\quad "


def join_list(items: Iterable[str]) -> str:
    """Items of a list answer, spaced so thousands commas stay readable."""
    return LIST_SEP.join(items)


def text_frac(x: Fraction | int) -> str:
    """A fraction inside an instruction sentence, as inline maths."""
    return rf"\({frac(x)}\)"


def mx(latex: str) -> str:
    """Inline maths inside an instruction sentence."""
    return rf"\({latex}\)"
