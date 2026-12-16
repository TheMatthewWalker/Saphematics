"""Build the lesson-mode diagram demo: web/demo/questions.json.

    python tools/build_lesson_demo.py

The demo page (web/demo/index.html) loads this file and the player
(web/static/saph-diagrams.js). For every diagram question type and level it
stores a few generated questions: the diagram description for the player,
and the static SVGs (worksheet and answer key) the website prints.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from saphematics_engine import all_generators  # noqa: E402
from saphematics_engine.diagrams.svg import scene_svg  # noqa: E402

SEEDS = (11, 22, 33)


def strip_xml(svg: str) -> str:
    return svg.split("?>", 1)[1].strip() if svg.startswith("<?xml") else svg


def main() -> None:
    out = []
    for g in all_generators():
        if not g.has_diagram:
            continue
        for level in g.supported_levels():
            for seed in SEEDS:
                q = g.generate(level, seed)
                d = g.draw(q)
                out.append(
                    {
                        "id": g.id,
                        "title": g.title,
                        "strand": g.strand,
                        "topic": g.topic,
                        "level": level,
                        "levels": {str(k): v for k, v in g.levels.items()},
                        "seed": seed,
                        "instruction": q.instruction,
                        "prompt": q.prompt,
                        "answer": q.answer,
                        "diagram": d.to_json(),
                        "svg": [
                            {
                                "q": None if s.answer_only else strip_xml(scene_svg(d, s, False)),
                                "a": strip_xml(scene_svg(d, s, True)),
                            }
                            for s in d.scenes
                        ],
                    }
                )
    demo = ROOT / "web" / "demo"
    (demo / "questions.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    shutil.copy(ROOT / "web" / "static" / "saph-diagrams.js", demo / "saph-diagrams.js")
    print(f"{len(out)} questions written to web/demo/questions.json")


if __name__ == "__main__":
    main()
