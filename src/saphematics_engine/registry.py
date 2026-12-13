"""Central list of every generator, so the website can build its topic menu
and the test suite can check every generator automatically."""

from __future__ import annotations

import importlib
import pkgutil

from .core import Generator, MAX_LEVEL, MIN_LEVEL

_REGISTRY: dict[str, Generator] = {}


def register(cls: type[Generator]) -> type[Generator]:
    """Class decorator: ``@register`` adds a generator to the registry."""
    instance = cls()
    if instance.id in _REGISTRY:
        raise ValueError(f"Duplicate generator id: {instance.id}")
    if not instance.levels:
        raise ValueError(f"{instance.id} declares no levels")
    bad = [lvl for lvl in instance.levels if not MIN_LEVEL <= lvl <= MAX_LEVEL]
    if bad:
        raise ValueError(f"{instance.id} has levels outside {MIN_LEVEL}-{MAX_LEVEL}: {bad}")
    _REGISTRY[instance.id] = instance
    return cls


def load_topics() -> None:
    """Import every module under ``saphematics_engine.topics`` so that their
    ``@register`` decorators run. Safe to call more than once."""
    from . import topics

    for mod in pkgutil.walk_packages(topics.__path__, topics.__name__ + "."):
        importlib.import_module(mod.name)


def get_generator(generator_id: str) -> Generator:
    load_topics()
    return _REGISTRY[generator_id]


def all_generators() -> list[Generator]:
    load_topics()
    return [_REGISTRY[k] for k in sorted(_REGISTRY)]
