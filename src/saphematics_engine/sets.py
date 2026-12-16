"""Build a set of questions (a worksheet or a lesson) from a teacher's choices."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from .core import MAX_LEVEL, MIN_LEVEL, Question
from .registry import get_generator

MAX_DUPLICATE_RETRIES = 20


def derive_seed(set_seed: int, index: int, attempt: int = 0) -> int:
    """Stable per-question seed. Uses SHA-256 rather than Python's ``hash()``,
    which changes between runs, so a saved worksheet always regenerates the same."""
    digest = hashlib.sha256(f"{set_seed}:{index}:{attempt}".encode()).digest()
    return int.from_bytes(digest[:8], "big")


@dataclass(frozen=True)
class QuestionSetSpec:
    generator_ids: tuple[str, ...]  # one or more topics
    count: int
    level_from: int
    level_to: int  # same as level_from for a fixed difficulty
    seed: int

    def __post_init__(self) -> None:
        if not self.generator_ids:
            raise ValueError("Choose at least one topic")
        if self.count < 1:
            raise ValueError("count must be at least 1")
        for lvl in (self.level_from, self.level_to):
            if not MIN_LEVEL <= lvl <= MAX_LEVEL:
                raise ValueError(f"level must be {MIN_LEVEL}-{MAX_LEVEL}")
        if self.level_from > self.level_to:
            raise ValueError("level_from must not be above level_to")


def level_for(index: int, count: int, level_from: int, level_to: int) -> int:
    """Difficulty ramps evenly from ``level_from`` (first question) to
    ``level_to`` (last question)."""
    if count == 1:
        return level_from
    exact = level_from + (level_to - level_from) * index / (count - 1)
    return int(exact + 0.5)  # round half up, avoiding banker's rounding


def build_question_set(spec: QuestionSetSpec) -> list[Question]:
    """Topics are interleaved (A, B, C, A, B, C...) and difficulty ramps up.
    Exact repeats are avoided where the generator can offer an alternative."""
    questions: list[Question] = []
    seen: set[tuple[str, str, str]] = set()
    for i in range(spec.count):
        generator = get_generator(spec.generator_ids[i % len(spec.generator_ids)])
        level = level_for(i, spec.count, spec.level_from, spec.level_to)
        for attempt in range(MAX_DUPLICATE_RETRIES):
            q = generator.generate(level, derive_seed(spec.seed, i, attempt))
            if (q.generator_id, q.instruction, q.prompt) not in seen:
                break
        seen.add((q.generator_id, q.instruction, q.prompt))
        questions.append(q)
    return questions
