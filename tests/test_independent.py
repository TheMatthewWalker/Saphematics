"""Run every generator's independent check over many random seeds.

Hypothesis picks the seeds and levels; if a check fails it shrinks to the
smallest failing seed, so the report says exactly which question was wrong.
"""

import os

import pytest
from hypothesis import HealthCheck, given, settings, strategies as st

import checks_algebra  # noqa: F401  (registers checks)
import checks_diagrams  # noqa: F401
import checks_geometry  # noqa: F401
import checks_number  # noqa: F401
import checks_ratio  # noqa: F401
import checks_stats_probability  # noqa: F401
from check_registry import CHECKS
from saphematics_engine import all_generators

GENERATORS = all_generators()
SEEDS = st.integers(min_value=0, max_value=2**64 - 1)
# 150 random questions per generator on every push; set SAPH_EXAMPLES=2000
# (or more) for a deep run before a release.
EXAMPLES = int(os.environ.get("SAPH_EXAMPLES", "150"))


def test_every_generator_has_an_independent_check():
    missing = sorted(g.id for g in GENERATORS if g.id not in CHECKS)
    assert not missing, f"no independent check for: {missing}"


def test_no_checks_for_unknown_generators():
    known = {g.id for g in GENERATORS}
    assert not sorted(set(CHECKS) - known)


@pytest.mark.parametrize("gen", GENERATORS, ids=lambda g: g.id)
@settings(max_examples=EXAMPLES, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(seed=SEEDS, data=st.data())
def test_answers_are_correct(gen, seed, data):
    level = data.draw(st.sampled_from(gen.supported_levels()), label="level")
    q = gen.generate(level, seed)
    CHECKS[gen.id](q)
