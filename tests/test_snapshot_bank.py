"""Every generator, every level, two fixed seeds: the output must never change
by accident, because saved worksheets and lessons are regenerated from their
seeds. The answers themselves are proved by ``test_independent.py``.

After a deliberate change, bump the generator's ``version`` and run
``python tools/build_catalogue.py`` to refresh ``tests/snapshots.json`` and
``docs/TOPIC_CATALOGUE.md``.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from saphematics_engine import all_generators, get_generator

ROOT = Path(__file__).resolve().parent.parent
BANK = json.loads((Path(__file__).parent / "snapshots.json").read_text(encoding="utf-8"))
SEEDS = (1, 2026)


def test_bank_covers_every_generator():
    assert sorted(BANK) == sorted(g.id for g in all_generators())


@pytest.mark.parametrize("generator_id", sorted(BANK))
def test_output_is_unchanged(generator_id):
    gen = get_generator(generator_id)
    saved = BANK[generator_id]
    assert saved["version"] == gen.version, "version changed: refresh the snapshots"
    for level, expected in saved["levels"].items():
        got = [[q.instruction, q.prompt, q.answer] for q in (gen.generate(int(level), s) for s in SEEDS)]
        assert got == expected, f"{generator_id} level {level} changed for a fixed seed"


@pytest.mark.parametrize("generator_id", sorted(g for g in BANK if "diagrams" in BANK[g]))
def test_diagrams_are_unchanged(generator_id):
    sys.path.insert(0, str(ROOT / "tools"))
    from build_catalogue import diagram_hash

    gen = get_generator(generator_id)
    assert gen.has_diagram
    for level, expected in BANK[generator_id]["diagrams"].items():
        got = [diagram_hash(gen.draw(gen.generate(int(level), s))) for s in SEEDS]
        assert got == expected, f"{generator_id} level {level}: the diagram changed for a fixed seed"


def test_every_diagram_generator_is_in_the_bank():
    assert all("diagrams" in BANK[g.id] for g in all_generators() if g.has_diagram)


def test_catalogue_is_up_to_date():
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "build_catalogue.py"), "--check"], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
