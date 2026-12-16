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
| `Question` | `core.py` | Instruction (plain text with inline \\( maths \\)), prompt (display maths), answer, exact `answer_value`, plus the generator id, version, level and seed needed to regenerate it. |
| Formatting | `fmt.py` | Shared LaTeX helpers (numbers with thousands commas, fractions, mixed numbers, polynomials) and exact school rounding. |
| Levels | `core.py` | One shared scale, 1 to 5. A generator lists the levels it supports; other requests are clamped to the nearest. |
| Registry | `registry.py` | `@register` adds a generator. `all_generators()` feeds the topic menu and the contract tests. |
| Question sets | `sets.py` | `QuestionSetSpec` (topics, count, level range, seed) -> list of questions. Topics take turns; levels ramp evenly from start to finish; repeats are avoided. |
| Seeds | `sets.py` | Per-question seeds come from SHA-256 of `set_seed:index:attempt`, so a saved set always regenerates identically. |
| Diagrams | `diagrams/` | `Generator.draw(question) -> Diagram`, drawn from the finished question's data. Rendered to SVG for print, and to JSON for the lesson-mode player. See "Diagrams" below. |

Ids follow `strand.topic.skill`, for example `number.integers.add_with_carry`.
Strands follow the GCSE subject content: number; algebra; ratio, proportion and
rates of change; geometry and measures; probability; statistics.

## Diagrams

A diagram is drawn **after** the question is generated, from the question's
own numbers. `Generator.draw(question)` receives only the finished
`Question` (never the random generator), so the picture cannot disagree with
the question or its answer.

```
build(level, rng) ──► Question ──► draw(question) ──► Diagram (plain data)
                                                        │
                       worksheet / answer key ◄── render_svgs()   (drawsvg, matplotlib)
                       lesson mode           ◄── Diagram.to_json() → saph-diagrams.js (JSXGraph)
```

| Piece | Where | What it does |
| --- | --- | --- |
| Scene model | `diagrams/scene.py` | Points, sides, angles, circles, polygons, curves, text, tables, grids and chart specs. Coordinates are maths units (y up). |
| Answer parts | `diagrams/scene.py` (`Part`) | Each answer the teacher reveals on its own: a side, an angle, a tree branch, a table cell, an image vertex. Elements point to a part; the question shows its placeholder (`x`, `?`), the answer key and lesson mode show the answer. |
| Static SVG | `diagrams/svg.py`, `diagrams/charts.py` | Figures and tables with drawsvg; bar, pie, box plot, histogram and scatter charts with matplotlib. Used for printed worksheets and answer keys. |
| Lesson player | `web/static/saph-diagrams.js` | JSXGraph on the chalkboard: reveal parts one at a time, click a side or angle to highlight it, turn a figure (buttons or drag). Label placement mirrors `svg.py`. |
| Demo | `web/demo/` | `python tools/build_lesson_demo.py`, then serve `web/demo/` to try every diagram question in lesson mode. |

Tests specific to diagrams (`tests/test_diagrams.py`, `tests/checks_diagrams.py`):

* every diagram is well formed, the same for the same question, and turns into JSON;
* **drawn to scale**: every labelled angle is measured from the coordinates
  and must equal its label; every labelled length must be drawn at one
  shared scale; grid points stay on the grid;
* worksheet SVGs never show answers, and answer keys do;
* each diagram question has an independent check that reads the diagram as
  a pupil would and works the answer out another way (SymPy, brute-force
  counting, matrices), and checks the figure obeys its theorem (points on the
  circle, tangent at 90° to the radius, parallel lines parallel...);
* the snapshot bank pins a fingerprint of every diagram for two seeds.

A scene can be turned in lesson mode only when its orientation does not
matter (`rotatable`): never grids, bearings or charts.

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
2. `tests/test_independent.py` runs each generator's **independent check**
   (in `tests/checks_<strand>.py`) over 150 random questions per generator on
   every push (`SAPH_EXAMPLES=2000 pytest` for a deep run). A check re-reads
   the *printed* question and works the answer out a different way: SymPy for
   algebra and surds, brute force for probability and inequalities, Python's
   `statistics` module for averages, 80-digit SymPy for pi, roots and trig. It
   also checks the level's rule (for example "no column carries"), which is
   how we prove a level never drifts into another topic. The suite fails if
   any generator has no check.
3. `tests/test_snapshot_bank.py` pins the exact output of every generator at
   every level for two fixed seeds (`tests/snapshots.json`), so saved
   worksheets always regenerate identically. `tests/test_snapshots.py` keeps
   the original hand-checked examples.
4. `docs/TOPIC_CATALOGUE.md` (every question type with an example per level)
   and the snapshot bank are generated by `python tools/build_catalogue.py`;
   a test fails if either is out of date.

The topic list, the difficulty rules and the boundary review are in
[TOPIC_PLAN.md](TOPIC_PLAN.md).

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
