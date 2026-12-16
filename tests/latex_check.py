"""Test-only tools for checking answers independently of the generators.

``to_sympy`` turns the LaTeX that generators print back into a SymPy
expression, so a test can recompute an answer from the *printed* question
with a computer-algebra system instead of trusting the generator's own sums.
It understands only the LaTeX our generators emit.
"""

from __future__ import annotations

import re
from decimal import Decimal
from fractions import Fraction

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)


def _group(s: str, i: int) -> tuple[str, int]:
    """s[i] is '{'; return the contents and the index after the matching '}'."""
    assert s[i] == "{", (s, i)
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1 : j], j + 1
    raise ValueError(f"unbalanced braces in {s!r}")


def latex_to_text(s: str) -> str:
    """LaTeX subset -> a string SymPy's parser accepts."""
    s = s.replace("{,}", "").replace(r"\left", "").replace(r"\right", "")
    s = s.replace(r"\times", "*").replace(r"\div", "/").replace(r"\cdot", "*")
    s = s.replace(r"\pi", " pi ").replace(r"\,", "").replace("−", "-")
    out = ""
    i = 0
    while i < len(s):
        if s.startswith(r"\frac", i):
            num, i = _group(s, i + 5)
            den, i = _group(s, i)
            out += f"(({latex_to_text(num)})/({latex_to_text(den)}))"
        elif s.startswith(r"\sqrt[", i):
            close = s.index("]", i)
            n = s[i + 6 : close]
            body, i = _group(s, close + 1)
            out += f"(({latex_to_text(body)})**(1/({n})))"
        elif s.startswith(r"\sqrt", i):
            body, i = _group(s, i + 5)
            out += f"sqrt({latex_to_text(body)})"
        elif s[i] == "^" and i + 1 < len(s) and s[i + 1] == "{":
            body, i = _group(s, i + 1)
            out += f"**({latex_to_text(body)})"
        elif s[i] == "{":
            body, i = _group(s, i)
            out += f"({latex_to_text(body)})"
        else:
            out += s[i]
            i += 1
    return out.replace("[", "(").replace("]", ")")


def to_sympy(s: str) -> sp.Expr:
    text = latex_to_text(s)
    # decimals become exact fractions: 3.47 -> (347/100)
    text = re.sub(r"(\d+)\.(\d+)", lambda m: f"({int(m.group(1) + m.group(2))}/1{'0' * len(m.group(2))})", text)
    return parse_expr(text, transformations=TRANSFORMS, local_dict={"pi": sp.pi, "sqrt": sp.sqrt}, evaluate=True)


def same(a, b) -> bool:
    """True if two expressions (or numbers) are mathematically identical."""
    return sp.simplify(sp.sympify(a) - sp.sympify(b)) == 0


def exact(x) -> sp.Expr:
    """int / Fraction / Decimal -> exact SymPy number."""
    if isinstance(x, Fraction):
        return sp.Rational(x.numerator, x.denominator)
    if isinstance(x, Decimal):
        return sp.Rational(str(x))
    return sp.sympify(x)


def parse_number(s: str) -> Fraction:
    """A printed number answer -> Fraction. Handles '12{,}345', '-3.25',
    '\\frac{3}{4}', '-\\frac{1}{2}' and mixed numbers '2\\frac{1}{3}'."""
    s = s.replace("{,}", "").strip()
    m = re.fullmatch(r"(-?)(\d+)?\\frac\{(\d+)\}\{(\d+)\}", s)
    if m:
        sign = -1 if m.group(1) else 1
        whole = int(m.group(2) or 0)
        return sign * (whole + Fraction(int(m.group(3)), int(m.group(4))))
    return Fraction(Decimal(s))


def sym_from_value(x) -> sp.Expr:
    return exact(x)


def school_round(x: sp.Expr, places: int) -> Fraction:
    """Round half up with SymPy at high precision, a different route from
    the engine's Decimal rounding."""
    scaled = sp.N(x * sp.Integer(10) ** places, 80)
    return Fraction(int(sp.floor(scaled + sp.Rational(1, 2))), 10**places)
