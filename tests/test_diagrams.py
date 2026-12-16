"""Rules every diagram must follow, checked for every generator that draws one.

* A diagram is drawn from the finished question only, the same way every
  time, and turns into JSON for the lesson-mode player.
* Every answer part an element points to exists, and every point an element
  uses exists.
* Drawn to scale: every labelled angle measures exactly its label, and every
  labelled length is drawn at one shared scale (within a picture).
* The worksheet SVG is valid, shows no answers, and the answer-key SVG does.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET

import pytest

from saphematics_engine import all_generators
from saphematics_engine.diagrams import Diagram, render_svgs
from saphematics_engine.diagrams import style
from saphematics_engine.diagrams.scene import (
    Angle,
    Circle,
    Polygon,
    Segment,
    Table,
    distance,
    measure_angle,
)

GENERATORS = all_generators()
DRAWN = [g for g in GENERATORS if g.has_diagram]
SEEDS = range(40)
SVG = "{http://www.w3.org/2000/svg}"


def test_there_are_diagram_topics():
    assert len(DRAWN) >= 30


@pytest.mark.parametrize("gen", [g for g in GENERATORS if not g.has_diagram], ids=lambda g: g.id)
def test_text_only_generators_draw_nothing(gen):
    assert gen.draw(gen.generate(gen.supported_levels()[0], 1)) is None


def _each(gen, seeds=SEEDS):
    for level in gen.supported_levels():
        for seed in seeds:
            q = gen.generate(level, seed)
            yield q, gen.draw(q)


@pytest.mark.parametrize("gen", DRAWN, ids=lambda g: g.id)
def test_diagram_is_well_formed(gen):
    for q, d in _each(gen):
        assert isinstance(d, Diagram) and d.scenes
        assert d == gen.draw(q), "same question, same picture"
        part_ids = [p.id for p in d.parts]
        assert len(part_ids) == len(set(part_ids))
        json.dumps(d.to_json())  # the lesson-mode player gets exactly this
        for s in d.scenes:
            assert s.kind in ("figure", "chart", "table")
            ids = [e.id for e in s.elements]
            assert len(ids) == len(set(ids)), f"duplicate element ids in {q.generator_id}"
            pts = s.points()
            for e in s.elements:
                for ref in _point_refs(e):
                    assert ref in pts, (e, ref)
                if getattr(e, "part", ""):
                    assert e.part in part_ids
                if isinstance(e, Table):
                    for row in e.rows:
                        for cell in row:
                            if cell.startswith("@"):
                                assert cell[1:] in part_ids
            if s.kind == "chart":
                assert s.chart and s.chart["type"] in ("bar", "pie", "box", "histogram", "scatter")


def _point_refs(e):
    if isinstance(e, Segment):
        return [e.a, e.b]
    if isinstance(e, Angle):
        return [e.a, e.vertex, e.c]
    if isinstance(e, Polygon):
        return list(e.points)
    if isinstance(e, Circle):
        return [e.centre]
    return []


@pytest.mark.parametrize("gen", DRAWN, ids=lambda g: g.id)
def test_drawn_to_scale(gen):
    """Measure the drawing: angles equal their labels, lengths share one scale."""
    for q, d in _each(gen, range(100)):
        for s in d.scenes:
            if s.kind != "figure" or not s.to_scale:
                continue
            pts = s.points()
            for a in s.by_type(Angle):
                if a.degrees is not None:
                    got = measure_angle(pts[a.a], pts[a.vertex], pts[a.c])
                    assert abs(got - a.degrees) < 1e-6, (q, a, got)
            scales = [distance(pts[e.a], pts[e.b]) / e.length for e in s.by_type(Segment) if e.length]
            if scales:
                assert max(scales) - min(scales) < 1e-9 * max(scales), (q, scales)
            if s.grid:  # grid pictures use whole-number coordinates, inside the grid
                g = s.grid
                for p in pts.values():
                    if p.dot or p.part or p.label:
                        assert g.xmin <= p.x <= g.xmax and g.ymin <= p.y <= g.ymax, (q, p)


def _texts(svg: str):
    root = ET.fromstring(svg)
    return [(t.get("fill"), "".join(t.itertext())) for t in root.iter(f"{SVG}text")]


@pytest.mark.parametrize("gen", DRAWN, ids=lambda g: g.id)
def test_svg_worksheet_and_answer_key(gen):
    """Static SVG renders for every level; the worksheet hides answers."""
    for q, d in _each(gen, range(3)):
        question = render_svgs(d, answers=False)
        key = render_svgs(d, answers=True)
        assert len(key) == len(d.scenes)
        assert len(question) == len([s for s in d.scenes if not s.answer_only])
        for svg in question + key:
            ET.fromstring(svg)  # well-formed XML
        drawn_parts = {e.part for s in d.scenes for e in s.elements if getattr(e, "part", "")}
        drawn_parts |= {c[1:] for s in d.scenes for t in s.by_type(Table) for r in t.rows for c in r if c.startswith("@")}
        figures_q = [svg for svg, s in zip(question, [s for s in d.scenes if not s.answer_only]) if s.kind != "chart"]
        for svg in figures_q:
            assert not [t for f, t in _texts(svg) if f == style.TEAL], "no revealed answers on a worksheet"
        if drawn_parts and any(s.kind != "chart" for s in d.scenes):
            teal = [t for svg, s in zip(key, d.scenes) if s.kind != "chart" for f, t in _texts(svg) if f == style.TEAL]
            assert teal, "the answer key shows the answers on the picture"


def test_rotatable_scenes_have_no_grid():
    for gen in DRAWN:
        for q, d in _each(gen, range(2)):
            for s in d.scenes:
                assert not (s.rotatable and s.grid), "grids and bearings keep their orientation"
