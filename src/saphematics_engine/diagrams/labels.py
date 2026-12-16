"""Plain-text labels for diagrams (LaTeX goes in answers, plain text on pictures)."""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction

MINUS = "−"


def number(n) -> str:
    if isinstance(n, Fraction):
        if n.denominator == 1:
            n = n.numerator
        else:
            d = n.denominator
            while d % 2 == 0:
                d //= 2
            while d % 5 == 0:
                d //= 5
            if d != 1:
                return f"{n.numerator}/{n.denominator}".replace("-", MINUS)
            n = Decimal(n.numerator) / Decimal(n.denominator)
    if isinstance(n, Decimal):
        text = format(n, "f")
    else:
        text = str(n)
    return text.replace("-", MINUS)


def degrees(n) -> str:
    return f"{number(n)}°"


def bearing(n: int) -> str:
    return f"{n:03d}°"


def linear(a: int, b: int, var: str = "x") -> str:
    """3x + 10, 2x − 4, x + 5 (plain text)."""
    head = var if a == 1 else f"{a}{var}"
    if b == 0:
        return head
    return f"{head} {'+' if b > 0 else MINUS} {abs(b)}"


def angle_expr(a: int, b: int) -> str:
    if b == 0:
        return f"{linear(a, b)}°"
    return f"({linear(a, b)})°"


def length(n, unit: str = "cm") -> str:
    return f"{number(n)} {unit}".strip()
