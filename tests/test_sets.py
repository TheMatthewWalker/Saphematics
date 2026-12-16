import pytest

from saphematics_engine import QuestionSetSpec, build_question_set
from saphematics_engine.sets import level_for

ADD = "number.integers.add_no_carry"
SUB = "number.integers.subtract_with_borrow"


def test_fixed_level():
    assert [level_for(i, 5, 3, 3) for i in range(5)] == [3, 3, 3, 3, 3]


def test_ramp_hits_both_ends():
    levels = [level_for(i, 10, 1, 4) for i in range(10)]
    assert levels[0] == 1 and levels[-1] == 4
    assert levels == sorted(levels)


def test_single_question_uses_lower_level():
    assert level_for(0, 1, 2, 5) == 2


def test_topics_are_interleaved():
    qs = build_question_set(QuestionSetSpec((ADD, SUB), 6, 2, 2, seed=7))
    assert [q.generator_id for q in qs] == [ADD, SUB] * 3


def test_set_is_reproducible():
    spec = QuestionSetSpec((ADD, SUB), 12, 1, 4, seed=2026)
    assert build_question_set(spec) == build_question_set(spec)


def test_no_duplicates_when_avoidable():
    qs = build_question_set(QuestionSetSpec((ADD,), 30, 3, 3, seed=1))
    assert len({q.prompt for q in qs}) == 30


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(generator_ids=(), count=5, level_from=1, level_to=1, seed=0),
        dict(generator_ids=(ADD,), count=0, level_from=1, level_to=1, seed=0),
        dict(generator_ids=(ADD,), count=5, level_from=0, level_to=1, seed=0),
        dict(generator_ids=(ADD,), count=5, level_from=3, level_to=2, seed=0),
    ],
)
def test_invalid_specs_are_rejected(kwargs):
    with pytest.raises(ValueError):
        QuestionSetSpec(**kwargs)
