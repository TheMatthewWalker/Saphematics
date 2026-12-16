"""Rules that EVERY generator must follow.

These tests loop over the registry, so a new topic is checked automatically
the moment it is registered, before anyone writes topic-specific tests.
"""

import pytest

from saphematics_engine import MAX_LEVEL, MIN_LEVEL, Question, all_generators

GENERATORS = all_generators()
SEEDS = range(300)


def test_registry_is_not_empty():
    assert GENERATORS


@pytest.mark.parametrize("gen", GENERATORS, ids=lambda g: g.id)
def test_metadata_is_complete(gen):
    assert gen.id.count(".") >= 2, "ids look like strand.topic.skill"
    assert gen.title and gen.strand and gen.topic
    assert isinstance(gen.version, int) and gen.version >= 1
    assert all(MIN_LEVEL <= lvl <= MAX_LEVEL for lvl in gen.levels)
    assert all(desc for desc in gen.levels.values())


@pytest.mark.parametrize("gen", GENERATORS, ids=lambda g: g.id)
def test_every_level_generates_valid_questions(gen):
    for level in gen.supported_levels():
        for seed in SEEDS:
            q = gen.generate(level, seed)
            assert isinstance(q, Question)
            assert q.level == level
            assert (q.prompt.strip() or q.instruction.strip()) and q.answer.strip()
            assert q.answer_value is not None


@pytest.mark.parametrize("gen", GENERATORS, ids=lambda g: g.id)
def test_same_seed_gives_same_question(gen):
    for level in gen.supported_levels():
        for seed in range(50):
            assert gen.generate(level, seed) == gen.generate(level, seed)


@pytest.mark.parametrize("gen", GENERATORS, ids=lambda g: g.id)
def test_seeds_give_variety(gen):
    for level in gen.supported_levels():
        # Diagram questions often share their wording: the numbers are in the picture,
        # which is drawn from ``data``, so the data counts towards variety too.
        prompts = {(q.instruction, q.prompt, repr(q.data) if gen.has_diagram else "") for q in (gen.generate(level, s) for s in range(100))}
        assert len(prompts) > 1, f"level {level} always gives the same question"


@pytest.mark.parametrize("gen", GENERATORS, ids=lambda g: g.id)
def test_any_requested_level_is_clamped(gen):
    for level in range(MIN_LEVEL, MAX_LEVEL + 1):
        q = gen.generate(level, 1)
        assert q.level in gen.levels
