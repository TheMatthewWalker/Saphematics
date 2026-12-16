# Saphematics

Question generation, lesson presentation and printable worksheets for UK
secondary maths (Years 7 to 11, GCSE).

Every question and answer is produced by deterministic, tested Python code. No
AI is involved in creating or solving questions.

## Status

Phase 1: the question engine. The web app comes next. See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the design and
[docs/ADDING_A_TOPIC.md](docs/ADDING_A_TOPIC.md) to add a topic.

## Try it

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                 # run all tests
python program.py      # try the generators in the terminal
```

Lesson-mode diagrams (reveal sides and angles one at a time, highlight, turn):

```bash
python tools/build_lesson_demo.py
python -m http.server -d web/demo 8000   # then open http://localhost:8000
```
