"""Independent checks for the Algebra strand, mostly with SymPy."""

from __future__ import annotations

import math
import re
from fractions import Fraction

import sympy as sp

from check_registry import check, frac_of, ints, items, maths
from latex_check import to_sympy

x, y, n = sp.symbols("x y n")


def _same(a: str, b: str) -> bool:
    return sp.expand(to_sympy(a) - to_sympy(b)) == 0


def _free(expr: str) -> set[str]:
    return {str(s) for s in to_sympy(expr).free_symbols}


# ---------------------------------------------------------------- expressions


@check("algebra.expressions.collect_like_terms")
def _(q):
    assert _same(q.prompt, q.answer)
    answer = to_sympy(q.answer)
    # simplified: no two terms with the same letters
    bodies = [sp.Mul(*[f for f in sp.Mul.make_args(t) if not f.is_Number]) for t in sp.Add.make_args(answer)]
    assert len(bodies) == len(set(bodies))
    letters = _free(q.prompt)
    assert len(letters) == (2 if q.level == 3 else 1)
    if q.level == 1:
        assert " - " not in q.prompt
    if q.level == 4:
        assert "^{2}" in q.prompt


@check("algebra.expressions.simplify_products")
def _(q):
    assert _same(q.prompt, q.answer)
    assert q.prompt.count(r"\times") == (2 if q.level == 3 else 1)


@check("algebra.expressions.substitution")
def _(q):
    values = dict(re.findall(r"([xy]) = (-?\d+)", maths(q.instruction)[0]))
    expr = to_sympy(q.prompt).subs({sp.Symbol(k): int(v) for k, v in values.items()})
    assert expr == int(q.answer)
    if q.level < 4:
        assert all(int(v) > 0 for v in values.values())
    else:
        assert any(int(v) < 0 for v in values.values())


@check("algebra.expand.single_bracket")
def _(q):
    assert _same(q.prompt, q.answer)
    assert "(" not in q.answer
    if q.level == 3:
        assert "^{2}" in q.answer


@check("algebra.factorise.common_factor")
def _(q):
    assert _same(q.prompt, q.answer)
    inside = re.search(r"\((.*)\)", q.answer).group(1)
    # nothing more can be taken out of the bracket
    assert sp.factor_terms(to_sympy(inside)) == to_sympy(inside)


@check("algebra.expand.double_brackets")
def _(q):
    assert _same(q.prompt, q.answer)
    assert "(" not in q.answer


@check("algebra.expand.triple_brackets")
def _(q):
    assert _same(q.prompt, q.answer)
    assert sp.degree(to_sympy(q.answer)) == 3


@check("algebra.factorise.quadratic")
def _(q):
    assert _same(q.prompt, q.answer)
    brackets = re.findall(r"\(([^()]*)\)", q.answer)
    assert len(brackets) == 2
    for b in brackets:
        assert sp.factor_terms(to_sympy(b)) == to_sympy(b), "each bracket fully factorised"
    lead = sp.Poly(to_sympy(q.prompt)).LC()
    assert (lead == 1) == (q.level < 3)


@check("algebra.factorise.difference_of_two_squares")
def _(q):
    assert _same(q.prompt, q.answer)
    expr = to_sympy(q.prompt)
    assert len(sp.Add.make_args(expr)) == 2 and " - " in q.prompt


def _monomial_check(q):
    if r"\div" in q.prompt:
        top, bottom = q.prompt.split(r" \div ")
        assert sp.simplify(to_sympy(top) / to_sympy(bottom) - to_sympy(q.answer)) == 0
    else:
        assert _same(q.prompt, q.answer)


for _id in ("algebra.indices.multiply", "algebra.indices.divide", "algebra.indices.power_of_power"):
    check(_id)(_monomial_check)


@check("algebra.fractions.simplify")
def _(q):
    assert sp.simplify(to_sympy(q.prompt) - to_sympy(q.answer)) == 0
    num, den = sp.fraction(sp.together(to_sympy(q.answer)))
    assert sp.gcd(num, den) == 1, "no common factor left"


@check("algebra.fractions.add_subtract")
def _(q):
    assert sp.simplify(to_sympy(q.prompt) - to_sympy(q.answer)) == 0
    assert q.answer.count(r"\frac") <= 1, "a single fraction"


# ---------------------------------------------------------------- equations


def _solution(q) -> tuple[sp.Symbol, sp.Expr]:
    var, value = q.answer.split(" = ")
    return sp.Symbol(var), to_sympy(value)


def _solves(q):
    lhs, rhs = q.prompt.split(" = ")
    v, value = _solution(q)
    eq = sp.Eq(to_sympy(lhs), to_sympy(rhs))
    sols = sp.solve(eq, v)
    assert sols == [value], (sols, value)
    return value


@check("algebra.equations.one_step")
def _(q):
    value = _solves(q)
    assert value.is_integer and value > 0


@check("algebra.equations.two_step")
def _(q):
    value = _solves(q)
    assert value.is_integer
    if q.level == 1:
        assert value > 0


@check("algebra.equations.unknown_both_sides")
def _(q):
    value = _solves(q)
    if q.level == 1:
        assert value.is_integer and value > 0
    elif q.level == 2:
        assert value.is_integer and value < 0
    else:
        assert not value.is_integer


@check("algebra.equations.brackets")
def _(q):
    value = _solves(q)
    assert value.is_integer
    assert q.prompt.count("(") == q.level


REL = {"<": sp.StrictLessThan, ">": sp.StrictGreaterThan, r"\leq": sp.LessThan, r"\geq": sp.GreaterThan}


def _split_rel(text: str):
    """Split at the first (left-most) inequality sign."""
    found = [(text.find(f" {sym} "), sym) for sym in (r"\leq", r"\geq", "<", ">") if f" {sym} " in text]
    assert found, text
    pos, sym = min(found)
    return text[:pos], sym, text[pos + len(sym) + 2 :]


@check("algebra.inequalities.solve")
def _(q):
    left, sym, right = _split_rel(q.prompt)
    var, asym, bound = _split_rel(q.answer)
    v = sp.Symbol(var)
    b = to_sympy(bound)
    original = REL[sym](to_sympy(left), to_sympy(right))
    # test values either side of, and at, the boundary
    for t in (b - 1, b - sp.Rational(1, 7), b, b + sp.Rational(1, 7), b + 1):
        assert bool(original.subs(v, t)) == bool(REL[asym](v, b).subs(v, t))
    if q.level == 4:
        assert asym != sym, "dividing by a negative flips the sign"


@check("algebra.inequalities.double")
def _(q):
    lo, s1, rest = _split_rel(q.prompt)
    mid, s2, hi = _split_rel(rest)
    alo, a1, arest = _split_rel(q.answer)
    var, a2, ahi = _split_rel(arest)
    v = sp.Symbol(var)
    expr = to_sympy(mid)
    for t in range(int(to_sympy(alo)) - 3, int(to_sympy(ahi)) + 4):
        for s in (t, t + sp.Rational(1, 3)):
            inside_q = bool(REL[s1](to_sympy(lo), expr.subs(v, s))) and bool(REL[s2](expr.subs(v, s), to_sympy(hi)))
            inside_a = bool(REL[a1](to_sympy(alo), s)) and bool(REL[a2](s, to_sympy(ahi)))
            assert inside_q == inside_a


@check("algebra.inequalities.integer_solutions")
def _(q):
    lo, s1, rest = _split_rel(q.prompt)
    mid, s2, hi = _split_rel(rest)
    expr = to_sympy(mid)
    brute = [k for k in range(-50, 51) if REL[s1](to_sympy(lo), expr.subs(n, k)) and REL[s2](expr.subs(n, k), to_sympy(hi))]
    assert [int(t) for t in items(q.answer)] == brute


@check("algebra.simultaneous.linear")
def _(q):
    lines = re.findall(r"([^\\]+?) = (-?\d+)", q.prompt.replace(r"\begin{aligned}", "").replace(r"\end{aligned}", ""))
    eqs = [sp.Eq(to_sympy(lhs), int(rhs)) for lhs, rhs in lines]
    sol = sp.solve(eqs, [x, y])
    gx, gy = ints(q.answer)
    assert sol == {x: gx, y: gy}
    (a1, b1), (a2, b2) = [(sp.Poly(e.lhs, x, y).coeff_monomial(x), sp.Poly(e.lhs, x, y).coeff_monomial(y)) for e in eqs]
    matching = abs(a1) == abs(a2) or abs(b1) == abs(b2)
    one_multiple = any(abs(p) % abs(r) == 0 or abs(r) % abs(p) == 0 for p, r in ((a1, a2), (b1, b2)))
    if q.level == 1:
        assert matching
    elif q.level == 2:
        assert one_multiple and not matching
    else:
        assert not one_multiple


@check("algebra.quadratics.solve_factorising")
def _(q):
    var = q.answer.split(" = ")[0]
    v = sp.Symbol(var)
    lhs = to_sympy(q.prompt.split(" = ")[0])
    expected = sorted(sp.solve(lhs, v))
    got = sorted(to_sympy(part.split(" = ")[1]) for part in items(q.answer))
    assert got == expected
    assert all(r.is_rational for r in expected)


@check("algebra.quadratics.formula")
def _(q):
    var = q.data["var"]
    v = sp.Symbol(var)
    lhs = to_sympy(q.prompt.split(" = ")[0])
    roots = sorted(sp.solve(lhs, v), key=lambda r: float(r))
    assert all(not r.is_rational for r in roots), "needs the formula, not factorising"
    if q.level < 3:
        got = [sp.Rational(part.split(" = ")[1]) for part in items(q.answer)]
        expected = [sp.floor(r * 100 + sp.Rational(1, 2)) / 100 for r in roots]
        assert got == expected
    else:
        body = q.answer.split(" = ", 1)[1]
        plus, minus = to_sympy(body.replace(r"\pm", "+")), to_sympy(body.replace(r"\pm", "-"))
        got = sorted([plus, minus], key=float)
        assert all(sp.simplify(a - b) == 0 for a, b in zip(got, roots))


@check("algebra.quadratics.complete_square")
def _(q):
    assert _same(q.prompt, q.answer)
    assert q.answer.count("x") == 1, "x appears once, inside the square"


@check("algebra.formulae.rearrange")
def _(q):
    subj, other = sp.Symbol(q.data["subject"]), sp.Symbol(q.data["other"])
    lhs, rhs = q.prompt.split(" = ")
    _, ans = q.answer.split(" = ", 1)
    formula = to_sympy(rhs).subs(subj, to_sympy(ans))
    # substituting the rearranged subject back gives an identity (checked for positive values)
    for val in (2, 5, sp.Rational(7, 3), 11):
        assert sp.simplify(formula.subs(other, val) - val) == 0
    assert subj not in to_sympy(ans).free_symbols


# ---------------------------------------------------------------- sequences


def _terms(prompt: str) -> list[sp.Expr]:
    return [to_sympy(t) for t in items(prompt) if t != r"\ldots"]


@check("algebra.sequences.arithmetic_next_terms")
def _(q):
    shown = _terms(q.prompt)
    d = shown[1] - shown[0]
    assert all(b - a == d for a, b in zip(shown, shown[1:]))
    assert _terms(q.answer) == [shown[-1] + d, shown[-1] + 2 * d]
    if q.level == 1:
        assert d > 0 and d.is_integer
    if q.level == 2:
        assert d < 0 and min(shown + _terms(q.answer)) < 0
    if q.level == 3:
        assert not d.is_integer


@check("algebra.sequences.geometric_next_terms")
def _(q):
    shown = _terms(q.prompt)
    r = shown[1] / shown[0]
    assert all(b == a * r for a, b in zip(shown, shown[1:]))
    assert _terms(q.answer) == [shown[-1] * r, shown[-1] * r * r]
    assert {1: r > 1, 2: 0 < r < 1, 3: r < 0}[q.level]


@check("algebra.sequences.linear_nth_term")
def _(q):
    rule = to_sympy(q.answer)
    assert [rule.subs(n, k) for k in range(1, 6)] == _terms(q.prompt)
    assert sp.degree(rule, n) == 1


@check("algebra.sequences.term_from_rule")
def _(q):
    rule = to_sympy(maths(q.instruction)[1])
    k = ints(q.instruction.split("term number")[1])[0]
    assert rule.subs(n, k) == int(q.answer.replace("{,}", ""))


@check("algebra.sequences.quadratic_nth_term")
def _(q):
    rule = to_sympy(q.answer)
    assert [rule.subs(n, k) for k in range(1, 6)] == _terms(q.prompt)
    assert sp.degree(rule, n) == 2


# ---------------------------------------------------------------- graphs


def _points(text: str) -> list[tuple[sp.Expr, sp.Expr]]:
    pts = []
    for m in maths(text):
        inner = re.search(r"\((.+)\)$", m)
        if inner and ", " in inner.group(1):
            a, b = inner.group(1).split(", ")
            pts.append((to_sympy(a), to_sympy(b)))
    return pts


def _line(text: str) -> tuple[sp.Expr, sp.Expr]:
    rhs = to_sympy(text.split(" = ")[1])
    return sp.Poly(rhs, x).coeff_monomial(x), sp.Poly(rhs, x).coeff_monomial(1)


@check("algebra.graphs.gradient_two_points")
def _(q):
    (x1, y1), (x2, y2) = _points(q.instruction)
    m = (y2 - y1) / (x2 - x1)
    assert to_sympy(q.answer) == m
    assert {1: m > 0 and m.is_integer, 2: m < 0 and m.is_integer, 3: not m.is_integer}[q.level]


@check("algebra.graphs.gradient_intercept")
def _(q):
    lhs, rhs = q.prompt.split(" = ")
    sol = sp.solve(sp.Eq(to_sympy(lhs), to_sympy(rhs)), y)[0]
    m, c = (to_sympy(t.split(" = ")[1]) for t in items(q.answer))
    assert sp.expand(sol - (m * x + c)) == 0


@check("algebra.graphs.equation_of_line")
def _(q):
    m, c = _line(q.answer)
    pts = _points(q.instruction)
    for px, py in pts:
        assert m * px + c == py
    if q.level == 1:
        assert to_sympy(maths(q.instruction)[0]) == m
    assert (m.is_integer) == (q.level < 3)


@check("algebra.graphs.parallel_perpendicular")
def _(q):
    m0, _c0 = _line(maths(q.instruction)[0])
    m, c = _line(q.answer)
    (px, py), = _points(q.instruction)
    assert m * px + c == py
    assert (m == m0) if q.level == 1 else (m * m0 == -1)


@check("algebra.graphs.midpoint")
def _(q):
    (ax, ay), (bx, by) = [(to_sympy(a), to_sympy(b)) for a, b in re.findall(r"\((-?\d+), (-?\d+)\)", q.instruction)]
    mx_, my_ = (to_sympy(t) for t in re.fullmatch(r"\((.+), (.+)\)", q.answer).groups())
    assert (mx_, my_) == ((ax + bx) / 2, (ay + by) / 2)


# ---------------------------------------------------------------- functions


@check("algebra.functions.evaluate")
def _(q):
    f = to_sympy(maths(q.instruction)[0].split(" = ")[1])
    a = ints(maths(q.instruction)[1])[0]
    assert f.subs(x, a) == int(q.answer.replace("{,}", ""))


@check("algebra.functions.composite")
def _(q):
    f = to_sympy(maths(q.instruction)[0].split(" = ")[1])
    g = to_sympy(maths(q.instruction)[1].split(" = ")[1])
    fg = sp.expand(f.subs(x, g))
    if q.level == 1:
        a = ints(maths(q.instruction)[2])[0]
        assert fg.subs(x, a) == int(q.answer)
    else:
        assert sp.expand(to_sympy(q.answer.split(" = ")[1]) - fg) == 0


@check("algebra.functions.inverse")
def _(q):
    f = to_sympy(maths(q.instruction)[0].split(" = ")[1])
    inv = to_sympy(q.answer.split(" = ")[1])
    assert sp.simplify(f.subs(x, inv) - x) == 0
    assert sp.simplify(inv.subs(x, f) - x) == 0


__all__ = ["frac_of", "Fraction", "math"]
