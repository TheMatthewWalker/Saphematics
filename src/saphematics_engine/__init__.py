"""Saphematics question engine.

Pure-Python, deterministic maths question generators. No web code lives here,
so the engine can be tested on its own and reused by the website, a CLI, or
anything else.
"""

from .core import Generator, Question, Draft, MIN_LEVEL, MAX_LEVEL
from .registry import register, get_generator, all_generators, load_topics
from .sets import QuestionSetSpec, build_question_set

__all__ = [
    "Generator",
    "Question",
    "Draft",
    "MIN_LEVEL",
    "MAX_LEVEL",
    "register",
    "get_generator",
    "all_generators",
    "load_topics",
    "QuestionSetSpec",
    "build_question_set",
]
