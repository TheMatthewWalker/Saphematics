"""Fixed-seed snapshots, hand-checked.

If one of these fails, a generator now gives different questions for the same
seed. That is allowed only on purpose: bump the generator's ``version`` and
update the expected values here (checking the new answers by hand).
"""

import pytest

from saphematics_engine import get_generator

SEED = 12345

EXPECTED = {
    "number.integers.add_no_carry": {1: ("7 + 1", "8"), 2: ("74 + 12", "86"), 3: ("743 + 122", "865"), 4: ("7439 + 1220", "8659")},
    "number.integers.add_with_carry": {1: ("1 + 9", "10"), 2: ("16 + 55", "71"), 3: ("164 + 559", "723"), 4: ("1547 + 5394", "6941")},
    "number.integers.subtract_no_borrow": {1: ("7 - 6", "1"), 2: ("70 - 60", "10"), 3: ("705 - 601", "104"), 4: ("7054 - 6014", "1040")},
    "number.integers.subtract_with_borrow": {1: ("70 - 5", "65"), 2: ("25 - 17", "8"), 3: ("254 - 139", "115"), 4: ("2546 - 1392", "1154")},
}

CASES = [(gid, lvl, qa) for gid, levels in EXPECTED.items() for lvl, qa in levels.items()]


@pytest.mark.parametrize("generator_id,level,expected", CASES)
def test_fixed_seed_output(generator_id, level, expected):
    q = get_generator(generator_id).generate(level, SEED)
    assert (q.prompt, q.answer) == expected
