"""Circle theorems (Higher, Years 10 to 11). Diagram questions.

One theorem per generator. The figure is constructed from the theorem's own
numbers (arcs chosen first, points placed on the circle from them), so every
marked angle in the drawing really is the size its label says; a test
measures them.
"""

from __future__ import annotations

import random

from ...core import Draft, Generator, Question
from ...diagrams import labels as L
from ...diagrams.scene import Diagram, FigureBuilder, Part, polar
from ...registry import register
from .measures import deg

STRAND = "Geometry and measures"
TOPIC = "Circle theorems"
R = 3.0


def _figure(q: Question) -> FigureBuilder:
    """A figure turned to one of several orientations chosen by the seed."""
    rng = random.Random(q.seed)
    return FigureBuilder(turn=rng.choice([0, 30, 60, 90, 180, 210, 300]), mirror=rng.random() < 0.5)


def _circle(f: FigureBuilder, centre_dot: bool = True):
    from ...diagrams.scene import Circle

    f.point("O", 0, 0, label="O" if centre_dot else "", dot=centre_dot)
    f.add(Circle("circle", "O", R))


def _on(f: FigureBuilder, name: str, at: float):
    x, y = polar(R, at)
    f.point(name, x, y, label=name, dot=True)


class _Theorem(Generator):
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    instruction = "Work out the size of the angle marked \\(x\\)."


@register
class AngleAtCentre(_Theorem):
    id = "geometry.circle_theorems.angle_at_centre"
    title = "Angle at the centre is twice the angle at the circumference"
    levels = {1: "Find the angle at the centre", 2: "Find the angle at the circumference (halve)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        theta = rng.randint(20, 85)
        ans = 2 * theta if level == 1 else theta
        data = {"theta": theta, "u": rng.randint(35, 65)}
        return Draft(instruction=self.instruction, prompt="", answer=deg(ans), answer_value=ans, data=data)

    def draw(self, q: Question) -> Diagram:
        t = q.data["theta"]
        f = _figure(q)
        _circle(f)
        a = 240.0
        _on(f, "A", a)
        _on(f, "B", a + 2 * t)
        _on(f, "C", a + 2 * t + (360 - 2 * t) * q.data["u"] / 100)
        for s in (("O", "A"), ("O", "B"), ("C", "A"), ("C", "B")):
            f.segment(*s)
        centre = {"degrees": 2 * t}
        edge = {"degrees": t}
        (centre if q.level == 1 else edge).update(part="x")
        (edge if q.level == 1 else centre).update(label=L.degrees(edge["degrees"] if q.level == 1 else 2 * t))
        f.angle("A", "O", "B", **centre)
        f.angle("A", "C", "B", **edge)
        return Diagram((f.scene(rotatable=True),), (Part("x", "x", L.degrees(q.answer_value), q.answer, q.answer_value),))


@register
class AnglesSameSegment(_Theorem):
    id = "geometry.circle_theorems.same_segment"
    title = "Angles in the same segment are equal"
    levels = {1: "Find the equal angle"}

    def build(self, level: int, rng: random.Random) -> Draft:
        theta = rng.randint(20, 80)
        data = {"theta": theta, "u": rng.randint(20, 40), "v": rng.randint(60, 80)}
        return Draft(instruction=self.instruction, prompt="", answer=deg(theta), answer_value=theta, data=data)

    def draw(self, q: Question) -> Diagram:
        t = q.data["theta"]
        f = _figure(q)
        _circle(f, centre_dot=False)
        a = 240.0
        _on(f, "A", a)
        _on(f, "B", a + 2 * t)
        major = 360 - 2 * t
        _on(f, "C", a + 2 * t + major * q.data["u"] / 100)
        _on(f, "D", a + 2 * t + major * q.data["v"] / 100)
        for s in (("C", "A"), ("C", "B"), ("D", "A"), ("D", "B")):
            f.segment(*s)
        f.angle("A", "C", "B", label=L.degrees(t), degrees=t)
        f.angle("A", "D", "B", part="x", degrees=t)
        return Diagram((f.scene(rotatable=True),), (Part("x", "x", L.degrees(t), q.answer, t),))


@register
class AngleInSemicircle(_Theorem):
    id = "geometry.circle_theorems.semicircle"
    title = "The angle in a semicircle is 90°"
    levels = {1: "AB is a diameter: find the third angle of the triangle"}
    instruction = "\\(AB\\) is a diameter of the circle with centre \\(O\\). Work out the size of the angle marked \\(x\\)."

    def build(self, level: int, rng: random.Random) -> Draft:
        theta = rng.randint(15, 75)
        ans = 90 - theta
        return Draft(instruction=self.instruction, prompt="", answer=deg(ans), answer_value=ans, data={"theta": theta})

    def draw(self, q: Question) -> Diagram:
        t = q.data["theta"]
        f = _figure(q)
        _circle(f)
        _on(f, "A", 180)
        _on(f, "B", 0)
        _on(f, "C", 2 * t)  # angle CAB = half of arc BC = t
        for s in (("A", "B"), ("A", "C"), ("B", "C")):
            f.segment(*s)
        f.angle("B", "A", "C", label=L.degrees(t), degrees=t)
        f.angle("A", "B", "C", part="x", degrees=90 - t)
        return Diagram((f.scene(rotatable=True),), (Part("x", "x", L.degrees(90 - t), q.answer, 90 - t),))


@register
class CyclicQuadrilateral(_Theorem):
    id = "geometry.circle_theorems.cyclic_quadrilateral"
    title = "Opposite angles of a cyclic quadrilateral add up to 180°"
    levels = {
        1: "Find one angle",
        2: "Find two angles (both opposite pairs)",
        3: "Opposite angles written with algebra (form and solve an equation)",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        arcs = [90, 90, 90, 90]
        for i in range(3):
            move = 2 * rng.randint(-12, 12)
            arcs[i] += move
            arcs[i + 1] -= move
        s1, s2, s3, s4 = arcs  # arcs AB, BC, CD, DA
        angles = {"A": (s2 + s3) // 2, "B": (s3 + s4) // 2, "C": (s4 + s1) // 2, "D": (s1 + s2) // 2}
        data = {"arcs": tuple(arcs), "angles": angles}
        if level == 1:
            given = rng.choice("ABCD")
            find = {"A": "C", "B": "D", "C": "A", "D": "B"}[given]
            data.update(given=(given,), find=(find,))
            ans = angles[find]
            return Draft(instruction=self.instruction, prompt="", answer=deg(ans), answer_value=ans, data=data)
        if level == 2:
            data.update(given=("A", "B"), find=("C", "D"))
            text = "Work out the sizes of the angles marked \\(x\\) and \\(y\\)."
            ans = (angles["C"], angles["D"])
            return Draft(instruction=text, prompt="", answer=rf"x = {deg(ans[0])},\quad y = {deg(ans[1])}", answer_value=ans, data=data)
        pair = rng.choice([("A", "C"), ("B", "D")])
        x = rng.randint(3, 15)
        a = rng.randint(2, 6)
        c = rng.choice([n for n in range(1, 7) if n != a])
        b = angles[pair[0]] - a * x
        d = angles[pair[1]] - c * x
        data.update(pair=pair, a=a, b=b, c=c, d=d)
        return Draft(instruction="Work out the value of \\(x\\).", prompt="", answer=f"x = {x}", answer_value=x, data=data)

    def draw(self, q: Question) -> Diagram:
        d = q.data
        s1, s2, s3, _ = d["arcs"]
        f = _figure(q)
        _circle(f, centre_dot=False)
        start = 200.0
        at = {"A": start, "B": start + s1, "C": start + s1 + s2, "D": start + s1 + s2 + s3}
        for name, pos in at.items():
            _on(f, name, pos)
        order = "ABCDA"
        for i in range(4):
            f.segment(order[i], order[i + 1])
        nxt = {"A": ("D", "B"), "B": ("A", "C"), "C": ("B", "D"), "D": ("C", "A")}
        angles = d["angles"]
        parts = []
        if q.level == 3:
            p, r = d["pair"]
            f.angle(*_ends(nxt, p), label=L.angle_expr(d["a"], d["b"]), degrees=angles[p])
            f.angle(*_ends(nxt, r), label=L.angle_expr(d["c"], d["d"]), degrees=angles[r])
            parts.append(Part("x", "", f"x = {q.answer_value}", q.answer, None))
        else:
            for v in d["given"]:
                f.angle(*_ends(nxt, v), label=L.degrees(angles[v]), degrees=angles[v])
            for name, v in zip("xy", d["find"]):
                f.angle(*_ends(nxt, v), part=name, degrees=angles[v])
                parts.append(Part(name, name, L.degrees(angles[v]), deg(angles[v]), angles[v]))
        return Diagram((f.scene(rotatable=True),), tuple(parts))


def _ends(nxt, v):
    a, c = nxt[v]
    return a, v, c


@register
class TangentRadius(_Theorem):
    id = "geometry.circle_theorems.tangent_radius"
    title = "A tangent meets a radius at 90°"
    levels = {1: "Use the right angle in the triangle"}
    instruction = "\\(PT\\) is a tangent to the circle with centre \\(O\\). Work out the size of the angle marked \\(x\\)."

    def build(self, level: int, rng: random.Random) -> Draft:
        theta = rng.randint(20, 70)
        return Draft(instruction=self.instruction, prompt="", answer=deg(90 - theta), answer_value=90 - theta, data={"theta": theta})

    def draw(self, q: Question) -> Diagram:
        import math

        t = q.data["theta"]
        f = _figure(q)
        _circle(f)
        f.point("T", 0, -R, label="T", dot=True)
        length = R * math.tan(math.radians(t))
        f.point("P", length, -R, label="P", dot=True)
        f.point("T2", -1.4, -R)
        f.segment("T2", "P")
        f.segment("O", "T")
        f.segment("O", "P")
        f.angle("T", "O", "P", label=L.degrees(t), degrees=t)
        f.angle("O", "P", "T", part="x", degrees=90 - t)
        return Diagram((f.scene(rotatable=True),), (Part("x", "x", L.degrees(90 - t), q.answer, 90 - t),))


@register
class AlternateSegment(_Theorem):
    id = "geometry.circle_theorems.alternate_segment"
    title = "Alternate segment theorem"
    levels = {1: "Angle between tangent and chord equals the angle in the alternate segment"}
    instruction = "The line through \\(A\\) is a tangent to the circle. Work out the size of the angle marked \\(x\\)."

    def build(self, level: int, rng: random.Random) -> Draft:
        gamma = rng.randint(25, 75)
        data = {"gamma": gamma, "u": rng.randint(35, 65), "tangent_given": rng.random() < 0.5}
        return Draft(instruction=self.instruction, prompt="", answer=deg(gamma), answer_value=gamma, data=data)

    def draw(self, q: Question) -> Diagram:
        g = q.data["gamma"]
        f = _figure(q)
        _circle(f, centre_dot=False)
        _on(f, "A", 270)
        _on(f, "B", 270 + 2 * g)
        _on(f, "C", 270 + 2 * g + (360 - 2 * g) * q.data["u"] / 100)
        f.point("TR", 3.4, -R)
        f.point("TL", -3.4, -R)
        f.segment("TL", "TR")
        for s in (("A", "B"), ("A", "C"), ("B", "C")):
            f.segment(*s)
        given = {"label": L.degrees(g), "degrees": g}
        unknown = {"part": "x", "degrees": g}
        tangent, inscribed = (given, unknown) if q.data["tangent_given"] else (unknown, given)
        f.angle("TR", "A", "B", **tangent)
        f.angle("A", "C", "B", **inscribed)
        return Diagram((f.scene(rotatable=True),), (Part("x", "x", L.degrees(g), q.answer, g),))
