# Saphematics architecture

Saphematics is a website for UK maths teachers (Years 7 to 11) that generates
questions by topic and difficulty, shows them in a lesson mode that reveals
answers one at a time, and prints worksheets. No AI is used to create or solve
questions: every answer is computed by tested code in this repository.

The full plan, with the reasoning behind each choice, is in the project's
"Saphematics: platform plan" document.

## Stack

| Layer | Choice |
| --- | --- |
| Language | Python 3.13 |
| Question engine | `src/saphematics_engine`, a pure-Python package with no web code |
| Tests | pytest + Hypothesis (property-based testing) |
| Web app (next) | Django 6.x, server-rendered templates + HTMX, Alpine.js for small interactions |
| Maths display | KaTeX |
| Database | PostgreSQL (SQLite in development) |
| Hosting | One small always-on server in a UK or EU region |

## Two halves

```
browser ──► Django web app ──► question engine (pure Python)
                 │                    ▲
                 ▼                    │ checked by
             PostgreSQL         pytest + Hypothesis (CI)
```

* The **engine** knows only maths. It has no idea about users or classes, so its
  tests run in seconds with no database.
* The **web app** knows about teachers, classes, plans and saved sets. It never
  does maths itself; it asks the engine.

## Engine concepts

| Concept | Where | Notes |
| --- | --- | --- |
| `Generator` | `core.py` | One class per skill. Implements `build(level, rng) -> Draft`. |
| `Question` | `core.py` | Prompt, answer, exact `answer_value`, plus the generator id, version, level and seed needed to regenerate it. |
| Levels | `core.py` | One shared scale, 1 to 5. A generator lists the levels it supports; other requests are clamped to the nearest. |
| Registry | `registry.py` | `@register` adds a generator. `all_generators()` feeds the topic menu and the contract tests. |
| Question sets | `sets.py` | `QuestionSetSpec` (topics, count, level range, seed) -> list of questions. Topics take turns; levels ramp evenly from start to finish; repeats are avoided. |
| Seeds | `sets.py` | Per-question seeds come from SHA-256 of `set_seed:index:attempt`, so a saved set always regenerates identically. |

Ids follow `strand.topic.skill`, for example `number.integers.add_with_carry`.
Strands follow the GCSE subject content: number; algebra; ratio, proportion and
rates of change; geometry and measures; probability; statistics.

## Rules for generators

1. Use only the `rng` passed in. Never the global `random` module.
2. Construct valid numbers directly. Do not loop "until it fits": that is how
   the original subtraction-with-borrow generator froze at the 1–9 level.
3. Compute answers exactly with `int`, `fractions.Fraction` or
   `decimal.Decimal`. Never floats.
4. Prompts and answers are LaTeX-ready strings so KaTeX can render them.
5. Bump `version` whenever the output for a given seed changes, and update the
   snapshot test.

## Tests

1. `tests/test_contract.py` runs over every registered generator: all levels
   work for hundreds of seeds, same seed gives the same question, different
   seeds give variety, metadata is complete.
2. `tests/topics/...` property tests check each answer with an independent
   method worked out from the printed question (column method now; SymPy for
   algebra later, inside tests only).
3. `tests/test_snapshots.py` pins hand-checked output for a fixed seed, so an
   accidental change is caught.

GitHub Actions runs the whole suite on every push and pull request
(`.github/workflows/tests.yml`).

## Data model (planned for the web app)

| Model | Fields |
| --- | --- |
| Organisation | name; a solo teacher gets a personal one |
| Membership | teacher, organisation, role (teacher / head of department) |
| Plan | organisation, year group, ordered weeks, each a list of generator ids |
| SchoolClass | organisation, name (e.g. 9X2), year group, plan, band_low, band_high |
| SavedSet | owner, optional class, generator ids, count, level range, seed, snapshot of the questions (JSON) |
| Timetable | teacher, cycle length (1 or 2 weeks), date a Week A starts, period times |
| TimetableSlot | timetable, week (A/B), weekday, period, class |
| LessonPlan | class, slot, date, seed; one per scheduled lesson |
| Stage | lesson plan, order, name (e.g. Starter, Main, Challenge), generator ids, level_from, level_to, question count |

### Timetable and lesson stages

- Which week a date falls in: count whole weeks from the Week A start date;
  in a two-week cycle, even counts are Week A and odd counts are Week B.
  Holidays do not shift the cycle unless the teacher resets the start date.
- The Today screen looks up today's slots, finds each class's LessonPlan for
  today's date, and presents its stages in order.
- A lesson's questions come from running `build_question_set` once per stage,
  each with its own topics and level range, using the plan's seed plus the
  stage order. The result is the same every time the lesson is opened.
- "Copy to next lesson, one level harder" copies the stages to the class's
  next LessonPlan and raises each level range by one, capped at 5.

No pupil data is stored. Saved sets keep a snapshot so improving a generator
never changes a worksheet that was already used.
