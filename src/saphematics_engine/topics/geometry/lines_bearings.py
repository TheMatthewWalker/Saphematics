"""Angles in parallel lines and bearings (Years 7 to 10). Diagram questions.

Each fact is its own generator (corresponding, alternate, co-interior), so a
level never swaps one fact for another. Levels: find the angle, then the
angle written with algebra (form and solve an equation; two-step equations
are the stated prerequisite), then both angles written with algebra.
"""

from __future__ import annotations

import math
import random

from ...core import Draft, Generator, Question
from ...diagrams import labels as L
from ...diagrams.scene import Diagram, FigureBuilder, Part, polar
from ...registry import register
from .measures import deg

STRAND = "Geometry and measures"
RAYS = ("E", "U", "W", "D")  # anticlockwise order of the four rays at a crossing


def _angle_at(theta: int, pos: int) -> int:
    """Size of the angle between ray ``pos`` and the next ray anticlockwise,
    where ``theta`` is the angle from the parallel line (east) up to the
    transversal."""
    return theta if pos % 2 == 0 else 180 - theta


class _Parallel(Generator):
    strand = STRAND
    topic = "Angles in parallel lines"
    has_diagram = True
    levels = {
        1: "Find the missing angle",
        2: "One angle written with algebra (form and solve an equation)",
        3: "Both angles written with algebra",
    }
    pairs: tuple[tuple[int, int], ...]  # (position at the lower crossing, position at the upper)
    adds_to_180 = False
    fact = ""

    def build(self, level: int, rng: random.Random) -> Draft:
        theta = rng.choice([t for t in range(25, 156) if not 80 <= t <= 100])
        p_pos, q_pos = rng.choice(self.pairs)
        if rng.random() < 0.5:  # which crossing holds the known angle
            known = ("P", p_pos)
            unknown = ("Q", q_pos)
        else:
            known, unknown = ("Q", q_pos), ("P", p_pos)
        k_val = _angle_at(theta, known[1])
        u_val = _angle_at(theta, unknown[1])
        data = {"theta": theta, "known": known, "unknown": unknown, "known_value": k_val, "unknown_value": u_val}
        if level == 1:
            text = "The lines marked with arrows are parallel. Work out the size of the angle marked \\(x\\)."
            return Draft(instruction=text, prompt="", answer=deg(u_val), answer_value=u_val, data=data)
        x = rng.randint(2, 15)
        a = rng.randint(2, 6)
        b = u_val - a * x
        data.update(a=a, b=b)
        if level == 3:
            c = rng.choice([n for n in range(1, 7) if n != a])
            d = k_val - c * x
            data.update(c=c, d=d)
        text = "The lines marked with arrows are parallel. Work out the value of \\(x\\)."
        return Draft(instruction=text, prompt="", answer=f"x = {x}", answer_value=x, data=data)

    def draw(self, q: Question) -> Diagram:
        d = q.data
        theta = d["theta"]
        h = 3.0
        qx = h / math.tan(math.radians(theta))
        f = FigureBuilder()
        left, right = min(0.0, qx) - 3.2, max(0.0, qx) + 3.2
        ux, uy = math.cos(math.radians(theta)), math.sin(math.radians(theta))
        f.point("P", 0, 0)
        f.point("Q", qx, h)
        f.point("PE", right, 0)
        f.point("PW", left, 0)
        f.point("QE", right, h)
        f.point("QW", left, h)
        f.point("PD", -1.8 * ux, -1.8 * uy)
        f.point("QU", qx + 1.8 * ux, h + 1.8 * uy)
        f.segment("PW", "PE", arrows=1, mark_at=0.12)
        f.segment("QW", "QE", arrows=1, mark_at=0.12)
        f.segment("PD", "QU")
        rays = {"P": {"E": "PE", "U": "Q", "W": "PW", "D": "PD"}, "Q": {"E": "QE", "U": "QU", "W": "QW", "D": "P"}}

        def mark(where, pos, **kw):
            r = rays[where]
            f.angle(r[RAYS[pos]], where, r[RAYS[(pos + 1) % 4]], inside=False, **kw)

        part_label = "x"
        if q.level == 1:
            mark(*d["known"], label=L.degrees(d["known_value"]), degrees=d["known_value"])
            answer = L.degrees(d["unknown_value"])
        else:
            klabel = L.degrees(d["known_value"]) if q.level == 2 else L.angle_expr(d["c"], d["d"])
            mark(*d["known"], label=klabel, degrees=d["known_value"])
            part_label = L.angle_expr(d["a"], d["b"])
            answer = L.degrees(d["unknown_value"])
        mark(*d["unknown"], label=part_label if q.level > 1 else "", part="x", degrees=d["unknown_value"])
        part = Part("x", "x", answer, q.answer, d["unknown_value"])
        return Diagram((f.scene(rotatable=True),), (part,))


@register
class CorrespondingAngles(_Parallel):
    id = "geometry.parallel_lines.corresponding"
    title = "Corresponding angles"
    pairs = ((0, 0), (1, 1), (2, 2), (3, 3))
    fact = "corresponding angles are equal"


@register
class AlternateAngles(_Parallel):
    id = "geometry.parallel_lines.alternate"
    title = "Alternate angles"
    pairs = ((0, 2), (1, 3))
    fact = "alternate angles are equal"


@register
class CoInteriorAngles(_Parallel):
    id = "geometry.parallel_lines.co_interior"
    title = "Co-interior angles"
    pairs = ((0, 3), (1, 2))
    adds_to_180 = True
    fact = "co-interior angles add up to 180°"


# --------------------------------------------------------------------------
# Bearings
# --------------------------------------------------------------------------


def three_figure(b: int) -> str:
    return rf"{b:03d}^{{\circ}}"


def _bearing_figure(bearing: int, show_back: bool) -> FigureBuilder:
    f = FigureBuilder()
    f.point("A", 0, 0, label="A", dot=True)
    bx, by = polar(4, 90 - bearing)
    f.point("B", bx, by, label="B", dot=True)
    f.point("NA", 0, 2.2)
    f.segment("A", "NA", style="north")
    f.segment("A", "B")
    if show_back:
        f.point("NB", bx, by + 2.2)
        f.segment("B", "NB", style="north")
    return f


@register
class BackBearing(Generator):
    id = "geometry.bearings.back_bearing"
    title = "Back bearings"
    strand = STRAND
    topic = "Bearings"
    has_diagram = True
    levels = {1: "Bearing under 180° (add 180°)", 2: "Bearing over 180° (subtract 180°)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        b = rng.choice([n for n in range(10, 171) if n != 90]) + (0 if level == 1 else 180)
        back = (b + 180) % 360
        text = rf"The bearing of B from A is \({three_figure(b)}\). Work out the bearing of A from B."
        return Draft(instruction=text, prompt="", answer=three_figure(back), answer_value=back, data={"bearing": b, "back": back})

    def draw(self, q: Question) -> Diagram:
        b, back = q.data["bearing"], q.data["back"]
        f = _bearing_figure(b, True)
        f.angle("B", "A", "NA", inside=False, label=L.bearing(b), degrees=b)
        f.angle("A", "B", "NB", inside=False, part="back", degrees=back)
        return Diagram((f.scene(),), (Part("back", "?", L.bearing(back), q.answer, back),))


@register
class BearingFromAngle(Generator):
    id = "geometry.bearings.from_angle"
    title = "Bearings from a marked angle"
    strand = STRAND
    topic = "Bearings"
    has_diagram = True
    levels = {
        1: "Acute angle clockwise from north (write with three figures)",
        2: "Obtuse angle clockwise from north",
        3: "Angle marked anticlockwise from north (subtract from 360°)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        if level == 1:
            shown = rng.randint(5, 85)
            b = shown
        elif level == 2:
            shown = rng.randint(95, 175)
            b = shown
        else:
            shown = rng.choice([n for n in range(10, 171) if n != 90])
            b = 360 - shown
        text = "Work out the bearing of B from A."
        return Draft(instruction=text, prompt="", answer=three_figure(b), answer_value=b, data={"shown": shown, "bearing": b})

    def draw(self, q: Question) -> Diagram:
        shown, b = q.data["shown"], q.data["bearing"]
        f = _bearing_figure(b, False)
        if q.level < 3:
            f.angle("B", "A", "NA", inside=False, label=L.degrees(shown), degrees=shown)
        else:
            f.angle("NA", "A", "B", inside=False, label=L.degrees(shown), degrees=shown)
        return Diagram((f.scene(),), (Part("bearing", "", L.bearing(b), q.answer, None),))
