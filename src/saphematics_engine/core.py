"""Core types shared by every question generator.

Key ideas
---------
* A generator never touches the global ``random`` module. It receives its own
  ``random.Random`` instance, created from a seed. The same seed always gives
  the same question, which makes worksheets reproducible and tests repeatable.
* Every generator uses the same difficulty scale, 1 to 5, so a teacher can ask
  for "levels 2 to 4" across several topics at once. A generator says which
  levels it supports; a request outside that range is clamped to the nearest
  supported level.
* The answer is calculated by our own code from the generated numbers. No AI
  is involved at any point.
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, ClassVar, Mapping

if TYPE_CHECKING:  # pragma: no cover
    from .diagrams.scene import Diagram

MIN_LEVEL = 1
MAX_LEVEL = 5


@dataclass(frozen=True)
class Draft:
    """What a generator's ``build`` method returns: the maths, nothing else."""

    prompt: str  # LaTeX maths shown big, e.g. "347 + 285" (may be "" for word questions)
    answer: str  # LaTeX-ready answer text, e.g. "632"
    answer_value: Any  # exact machine value (int, Fraction, Decimal, tuple...)
    data: Mapping[str, Any] = field(default_factory=dict)  # generated params
    # Short command or word question in plain text, e.g. "Expand and simplify".
    # Inline maths inside it is wrapped in \( ... \) for KaTeX.
    instruction: str = ""


@dataclass(frozen=True)
class Question:
    """A fully generated question, with everything needed to regenerate it."""

    generator_id: str
    generator_version: int
    level: int
    seed: int
    prompt: str
    answer: str
    answer_value: Any
    data: Mapping[str, Any]
    instruction: str = ""


class Generator(ABC):
    """Base class for all question generators.

    Subclasses set the class attributes and implement :meth:`build`.
    """

    id: ClassVar[str]  # stable, unique, e.g. "number.integers.add_no_carry"
    version: ClassVar[int] = 1  # bump when output for a given seed changes
    title: ClassVar[str]  # shown to teachers
    strand: ClassVar[str]  # e.g. "Number", "Algebra"
    topic: ClassVar[str]  # e.g. "Addition and subtraction"
    levels: ClassVar[Mapping[int, str]]  # level -> teacher-facing description

    def supported_levels(self) -> list[int]:
        return sorted(self.levels)

    def clamp_level(self, level: int) -> int:
        """Map any requested level onto the nearest level this generator supports."""
        supported = self.supported_levels()
        return min(supported, key=lambda s: (abs(s - level), s))

    def generate(self, level: int, seed: int) -> Question:
        actual = self.clamp_level(level)
        rng = random.Random(seed)
        draft = self.build(actual, rng)
        return Question(
            generator_id=self.id,
            generator_version=self.version,
            level=actual,
            seed=seed,
            prompt=draft.prompt,
            answer=draft.answer,
            answer_value=draft.answer_value,
            data=dict(draft.data),
            instruction=draft.instruction,
        )

    #: True when :meth:`draw` returns a diagram for every question.
    has_diagram: ClassVar[bool] = False

    def draw(self, question: Question) -> "Diagram | None":
        """The question's diagram, drawn from ``question.data`` only.

        Called after the question is generated. It never receives the random
        generator, so the picture cannot disagree with the numbers in the
        question or its answer. Generators without a diagram return ``None``.
        """
        return None

    @abstractmethod
    def build(self, level: int, rng: random.Random) -> Draft:
        """Create one question at ``level`` using only ``rng`` for randomness.

        Rules:
        * Construct valid numbers directly; avoid "generate and retry until it
          fits" loops, which can run forever when no valid answer exists.
        * Compute the answer exactly (int, ``fractions.Fraction``,
          ``decimal.Decimal``), never with floats.
        """
