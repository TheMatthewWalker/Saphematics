"""Topic-specific checks for whole-number addition and subtraction.

The answer is checked against an *independent* calculation made from the
printed question text, not from the generator's internal numbers. If the
prompt and answer ever disagree, these tests fail.

Hypothesis tries thousands of random seeds and, if one fails, shrinks it to
the simplest failing example.
"""

from hypothesis import given, settings, strategies as st

from saphematics_engine import get_generator

SEEDS = st.integers(min_value=0, max_value=2**64 - 1)
LEVELS = st.sampled_from([1, 2, 3, 4])


def parse(prompt: str) -> tuple[int, str, int]:
    left, op, right = prompt.split(" ")
    return int(left), op, int(right)


def digits_lsd_first(n: int, width: int) -> list[int]:
    """347, 4 -> [7, 4, 3, 0] (units first, padded with zeros)."""
    return [(n // 10**i) % 10 for i in range(width)]


def carries(a: int, b: int) -> list[bool]:
    """Column method: which columns produce a carry?"""
    width = max(len(str(a)), len(str(b)))
    da, db = digits_lsd_first(a, width), digits_lsd_first(b, width)
    out, carry = [], 0
    for x, y in zip(da, db):
        total = x + y + carry
        carry = 1 if total >= 10 else 0
        out.append(bool(carry))
    return out


def borrows(a: int, b: int) -> list[bool]:
    """Column method: which columns need to borrow (exchange)?"""
    width = max(len(str(a)), len(str(b)))
    da, db = digits_lsd_first(a, width), digits_lsd_first(b, width)
    out, borrow = [], 0
    for x, y in zip(da, db):
        need = x - borrow < y
        borrow = 1 if need else 0
        out.append(need)
    return out


def test_column_helpers_against_known_examples():
    assert carries(150, 160) == [False, True, False]
    assert carries(23, 45) == [False, False]
    assert borrows(512, 161) == [False, True, False]
    assert borrows(87, 35) == [False, False]


@settings(max_examples=2000)
@given(seed=SEEDS, level=LEVELS)
def test_add_no_carry(seed, level):
    q = get_generator("number.integers.add_no_carry").generate(level, seed)
    a, op, b = parse(q.prompt)
    assert op == "+"
    assert len(str(a)) == len(str(b)) == level
    assert not any(carries(a, b))
    assert q.answer_value == a + b and q.answer == str(a + b)


@settings(max_examples=2000)
@given(seed=SEEDS, level=LEVELS)
def test_add_with_carry(seed, level):
    q = get_generator("number.integers.add_with_carry").generate(level, seed)
    a, op, b = parse(q.prompt)
    assert op == "+"
    assert len(str(a)) == len(str(b)) == level
    assert any(carries(a, b))
    assert q.answer_value == a + b and q.answer == str(a + b)


@settings(max_examples=2000)
@given(seed=SEEDS, level=LEVELS)
def test_subtract_no_borrow(seed, level):
    q = get_generator("number.integers.subtract_no_borrow").generate(level, seed)
    a, op, b = parse(q.prompt)
    assert op == "-"
    assert len(str(a)) == len(str(b)) == level
    assert a >= b
    assert not any(borrows(a, b))
    assert q.answer_value == a - b and q.answer == str(a - b)


@settings(max_examples=2000)
@given(seed=SEEDS, level=LEVELS)
def test_subtract_with_borrow(seed, level):
    q = get_generator("number.integers.subtract_with_borrow").generate(level, seed)
    a, op, b = parse(q.prompt)
    assert op == "-"
    if level == 1:
        assert len(str(a)) == 2 and len(str(b)) == 1
    else:
        assert len(str(a)) == len(str(b)) == level
    assert a > b, "answers are never negative or zero"
    assert any(borrows(a, b))
    assert q.answer_value == a - b and q.answer == str(a - b)
