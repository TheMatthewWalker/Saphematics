# Adding a topic

Each skill is one generator class. This walks through adding one.

## 1. Create the module

Put it under the right strand, e.g. `src/saphematics_engine/topics/number/fractions.py`.
Any module under `topics/` is found automatically. A new strand folder needs an
empty `__init__.py`.

## 2. Write the generator

```python
import random
from fractions import Fraction

from ...core import Draft, Generator
from ...registry import register


@register
class AddUnlikeFractions(Generator):
    id = "number.fractions.add_unlike"
    title = "Adding fractions with different denominators"
    strand = "Number"
    topic = "Fractions"
    levels = {
        1: "One denominator is a multiple of the other",
        2: "Different denominators, answer less than 1",
        3: "Answers that become mixed numbers",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        ...  # choose numbers directly from rng so the level's rule always holds
        answer = Fraction(a, b) + Fraction(c, d)  # exact, never float
        return Draft(
            prompt=rf"\frac{{{a}}}{{{b}}} + \frac{{{c}}}{{{d}}}",
            answer=latex_fraction(answer),
            answer_value=answer,
            data={"a": a, "b": b, "c": c, "d": d},
        )
```

Checklist:

- [ ] Only `rng` for randomness.
- [ ] No "retry until it fits" loops.
- [ ] Exact arithmetic (`int`, `Fraction`, `Decimal`).
- [ ] Each level's description says what a teacher will see.

## 3. Write its property test

Create `tests/topics/<strand>/test_<module>.py`. Use Hypothesis to try many
seeds, and check the answer **independently**: work it out again from the
printed prompt, by a different method from the generator's. Also check the
level's rule (e.g. "denominators differ", "answer is greater than 1").

## 4. Run the tests

```bash
pip install -e ".[dev]"
pytest
```

The contract tests pick up the new generator automatically. Add a line to
`tests/test_snapshots.py` with a hand-checked fixed-seed question.
