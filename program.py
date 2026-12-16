"""Small command-line front end for the question engine.

Run from the repository root:  python program.py
The real product will be a website; this stays as a quick way to try generators.
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from saphematics_engine import QuestionSetSpec, all_generators, build_question_set  # noqa: E402


def ask_int(prompt: str, low: int, high: int) -> int:
    while True:
        raw = input(prompt).strip()
        if raw.isdigit() and low <= int(raw) <= high:
            return int(raw)
        print(f"Please enter a whole number from {low} to {high}.")


def main() -> None:
    generators = all_generators()
    print("Choose a topic:")
    for i, gen in enumerate(generators, start=1):
        print(f"  {i}. {gen.title}")
    gen = generators[ask_int("Topic number: ", 1, len(generators)) - 1]

    print("\nDifficulty levels:")
    for level, desc in gen.levels.items():
        print(f"  {level}. {desc}")
    levels = gen.supported_levels()
    low = ask_int("Easiest level: ", levels[0], levels[-1])
    high = ask_int("Hardest level: ", low, levels[-1])
    count = ask_int("Number of questions: ", 1, 100)

    spec = QuestionSetSpec((gen.id,), count, low, high, seed=random.randrange(2**32))
    questions = build_question_set(spec)

    score = 0
    for n, q in enumerate(questions, start=1):
        if q.instruction:
            print(f"\nQ{n}. {q.instruction}")
        reply = input(f"    {q.prompt} = " if q.prompt else "    Answer: ").strip()
        if reply == q.answer:
            print("Correct!")
            score += 1
        else:
            print(f"Not quite. The answer is {q.answer}.")
    print(f"\nYou scored {score} out of {count}. (Set seed: {spec.seed})")


if __name__ == "__main__":
    main()
