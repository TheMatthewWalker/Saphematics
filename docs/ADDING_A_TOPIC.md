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
- [ ] A harder level never needs a different method (that is a new generator). See `docs/TOPIC_PLAN.md`.

## 3. Write its independent check

Add a function to the matching `tests/checks_<strand>.py`:

```python
@check("number.fractions.add_unlike")
def _(q):
    # work the answer out again from the PRINTED question, a different way
    assert sp.simplify(to_sympy(q.prompt) - to_sympy(q.answer)) == 0
    # and check this level's rule, so it never drifts into another topic
    (a, d1), (b, d2) = _fraction_parts(q.prompt)
    assert d1 != d2
```

`tests/test_independent.py` runs it over many random seeds and fails if any
generator has no check. `tests/latex_check.py` has `to_sympy`, which turns
our LaTeX back into SymPy.

## 3b. Questions with a diagram

Set `has_diagram = True` and add a `draw` method. Put everything the picture
needs into `data` in `build`, then draw from `question.data` only:

```python
from ...diagrams.scene import Diagram, FigureBuilder, Part

    has_diagram = True

    def draw(self, q):
        f = FigureBuilder()
        f.point("A", 0, 0, label="A")
        ...
        f.segment("A", "B", label="8 cm", length=8)          # length: checked to scale
        f.angle("B", "A", "C", part="x", degrees=q.answer_value)
        part = Part("x", "x", "52°", q.answer, q.answer_value)  # placeholder, answer, LaTeX
        return Diagram((f.scene(rotatable=True),), (part,))
```

- Draw to scale and pass `length` / `degrees` for every labelled side and
  angle: `tests/test_diagrams.py` measures them.
- Each separately revealable answer is a `Part`, in the order lesson mode
  should reveal them.
- Use `Scene(kind="chart", chart={...})` for charts and `Table` for tables.
- The independent check should read the diagram (`get_generator(id).draw(q)`)
  as a pupil would. See `tests/checks_diagrams.py`.

## 4. Refresh the catalogue and snapshots, then run the tests

```bash
pip install -e ".[dev]"
python tools/build_catalogue.py   # updates docs/TOPIC_CATALOGUE.md, docs/diagrams/ and tests/snapshots.json
pytest
```

If you change what an existing generator prints for a given seed, bump its
`version` first: saved worksheets depend on seeds giving the same questions.
