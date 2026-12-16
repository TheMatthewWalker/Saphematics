"""Static SVG for figures and tables (worksheets and answer keys), drawn with
drawsvg. Charts are drawn by ``charts.py``.

The label-placement rules here are mirrored exactly by the lesson-mode player
(``web/static/saph-diagrams.js``), so a diagram looks the same printed and on
the board.
"""

from __future__ import annotations

import math

import drawsvg as dw

from . import style as S
from .scene import Angle, Circle, Curve, Diagram, Polygon, Scene, Segment, Table, Text, centre_of


class _View:
    """Maps maths coordinates (y up) to SVG pixels (y down)."""

    def __init__(self, scene: Scene):
        pts = list(scene.points().values())
        if scene.grid:
            g = scene.grid
            x0, x1, y0, y1 = g.xmin, g.xmax, g.ymin, g.ymax
            self.k = S.GRID_UNIT
            pad = 34
        else:
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            for c in scene.by_type(Circle):
                ctr = scene.points()[c.centre]
                xs += [ctr.x - c.radius, ctr.x + c.radius]
                ys += [ctr.y - c.radius, ctr.y + c.radius]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            span = max(x1 - x0, y1 - y0, 1e-9)
            self.k = S.FIGURE_SIZE * scene.size / span
            pad = 30
        self.x0, self.y1 = x0, y1
        self.pad = pad
        self.width = (x1 - x0) * self.k + 2 * pad
        self.height = (y1 - y0) * self.k + 2 * pad
        labelled = [p for p in pts if not p.part]
        self.centre = centre_of(labelled or pts) if pts else (0.0, 0.0)

    def px(self, x: float, y: float) -> tuple[float, float]:
        return (x - self.x0) * self.k + self.pad, (self.y1 - y) * self.k + self.pad


class _Canvas(list):
    """Collects elements and the area their text covers, so the final SVG can
    be sized to fit every label."""

    def __init__(self, width, height):
        super().__init__()
        self.box = [0.0, 0.0, width, height]

    def cover(self, x0, y0, x1, y1):
        b = self.box
        self.box = [min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)]

    def drawing(self, margin=6) -> dw.Drawing:
        x0, y0, x1, y1 = self.box
        d = dw.Drawing(round(x1 - x0 + 2 * margin), round(y1 - y0 + 2 * margin), origin=(x0 - margin, y0 - margin))
        for e in self:
            d.append(e)
        return d


def _text(d, x, y, s, colour=S.INK, size=S.FONT_SIZE, italic=False, bold=False, anchor="middle"):
    w = 0.56 * size * len(s)
    left = {"middle": x - w / 2, "start": x, "end": x - w}[anchor]
    if hasattr(d, "cover"):
        d.cover(left, y - size * 0.6, left + w, y + size * 0.6)
    d.append(
        dw.Text(
            s,
            size,
            x,
            y,
            fill=colour,
            text_anchor=anchor,
            dominant_baseline="central",
            font_family=S.FONT,
            font_style="italic" if italic else "normal",
            font_weight="bold" if bold else "normal",
        )
    )


def _label_for(diagram: Diagram, label: str, part: str, answers: bool) -> tuple[str, str, bool]:
    """(text, colour, italic) for an element's label."""
    if part:
        p = diagram.part(part)
        if answers:
            return p.answer, S.TEAL, False
        shown = label or p.label
        return shown, S.INK, len(shown) == 1 and shown.isalpha()
    return label, S.INK, False


def segment_label_position(ax, ay, bx, by, cx, cy, side: int, gap: float):
    """Screen position of a side's label: off the midpoint, away from the
    centre (or to the chosen side). Works in screen pixels."""
    mx, my = (ax + bx) / 2, (ay + by) / 2
    dx, dy = bx - ax, by - ay
    n = math.hypot(dx, dy) or 1
    nx, ny = dy / n, -dx / n  # left of a->b on screen (y down)
    if side == 0:
        side = 1 if (mx - cx) * nx + (my - cy) * ny >= 0 else -1
    return mx + side * nx * gap, my + side * ny * gap


def angle_geometry(vx, vy, ax, ay, cx, cy):
    """Screen-space start angle and sweep (radians, anticlockwise as seen)."""
    t1 = math.atan2(-(ay - vy), ax - vx)
    t2 = math.atan2(-(cy - vy), cx - vx)
    sweep = (t2 - t1) % (2 * math.pi)
    return t1, sweep


def angle_radius(sweep: float) -> float:
    deg = math.degrees(sweep)
    if deg >= 40:
        return S.ANGLE_RADIUS
    return min(S.ANGLE_RADIUS * 40 / max(deg, 1), 2.4 * S.ANGLE_RADIUS)


def _figure(diagram: Diagram, scene: Scene, answers: bool) -> dw.Drawing:
    v = _View(scene)
    d = _Canvas(v.width, v.height)
    pts = scene.points()
    cx, cy = v.px(*v.centre)

    if scene.grid:
        g = scene.grid
        for x in range(g.xmin, g.xmax + 1):
            d.append(dw.Line(*v.px(x, g.ymin), *v.px(x, g.ymax), stroke=S.FAINT, stroke_width=0.8))
        for y in range(g.ymin, g.ymax + 1):
            d.append(dw.Line(*v.px(g.xmin, y), *v.px(g.xmax, y), stroke=S.FAINT, stroke_width=0.8))
        if g.axes:
            if g.ymin <= 0 <= g.ymax:
                d.append(dw.Line(*v.px(g.xmin, 0), *v.px(g.xmax, 0), stroke=S.INK, stroke_width=1.4))
                _text(d, *v.px(g.xmax, 0), "x", italic=True, anchor="start", size=14)
                for x in range(g.xmin, g.xmax + 1):
                    if x and x % g.step == 0:
                        px, py = v.px(x, 0)
                        _text(d, px, py + 11, str(x).replace("-", "−"), size=11)
            if g.xmin <= 0 <= g.xmax:
                d.append(dw.Line(*v.px(0, g.ymin), *v.px(0, g.ymax), stroke=S.INK, stroke_width=1.4))
                px, py = v.px(0, g.ymax)
                _text(d, px, py - 10, "y", italic=True, size=14)
                for y in range(g.ymin, g.ymax + 1):
                    if y and y % g.step == 0:
                        px, py = v.px(0, y)
                        _text(d, px - 6, py, str(y).replace("-", "−"), size=11, anchor="end")
            if g.xmin <= 0 <= g.xmax and g.ymin <= 0 <= g.ymax:
                px, py = v.px(0, 0)
                _text(d, px - 6, py + 11, "0", size=11, anchor="end")

    for poly in scene.by_type(Polygon):
        if poly.part and not answers:
            continue
        coords = [c for pid in poly.points for c in v.px(pts[pid].x, pts[pid].y)]
        colour = S.TEAL if poly.part else S.INK
        fill = {"shape": S.SHAPE_FILL, "image": S.IMAGE_FILL, "none": "none"}[poly.fill]
        d.append(dw.Lines(*coords, close=True, fill=fill, fill_opacity=0.14, stroke=colour, stroke_width=1.8))
        if poly.label:
            px, py = v.px(*centre_of([pts[p] for p in poly.points]))
            _text(d, px, py, poly.label, colour=colour, bold=True)

    for c in scene.by_type(Circle):
        px, py = v.px(pts[c.centre].x, pts[c.centre].y)
        d.append(dw.Circle(px, py, c.radius * v.k, fill="none", stroke=S.INK, stroke_width=1.8))

    for cv in scene.by_type(Curve):
        if cv.part and not answers:
            continue
        coords = [c for x, y in cv.points for c in v.px(x, y)]
        d.append(dw.Lines(*coords, fill="none", stroke=S.TEAL if cv.part else S.INK, stroke_width=2))

    for s in scene.by_type(Segment):
        if s.style == "answer" and not answers:
            continue
        ax, ay = v.px(pts[s.a].x, pts[s.a].y)
        bx, by = v.px(pts[s.b].x, pts[s.b].y)
        colour = {"faint": S.FAINT, "answer": S.TEAL}.get(s.style, S.INK)
        width = 1.2 if s.style in ("faint", "north") else 1.8
        d.append(dw.Line(ax, ay, bx, by, stroke=colour, stroke_width=width, stroke_dasharray="6 4" if s.dashed else None))
        ux, uy = bx - ax, by - ay
        n = math.hypot(ux, uy) or 1
        ux, uy = ux / n, uy / n
        if s.style == "north":
            d.append(dw.Lines(bx, by, bx - 7 * ux - 4 * uy, by - 7 * uy + 4 * ux, bx - 7 * ux + 4 * uy, by - 7 * uy - 4 * ux, close=True, fill=S.INK))
            _text(d, bx, by - 10, "N", bold=True, size=13)
        mx, my = ax + (bx - ax) * s.mark_at, ay + (by - ay) * s.mark_at
        for i in range(s.ticks):
            off = (i - (s.ticks - 1) / 2) * 5
            tx, ty = mx + ux * off, my + uy * off
            d.append(dw.Line(tx - 6 * uy, ty + 6 * ux, tx + 6 * uy, ty - 6 * ux, stroke=S.INK, stroke_width=1.4))
        for i in range(s.arrows):
            off = (i - (s.arrows - 1) / 2) * 7
            tx, ty = mx + ux * (off + 4), my + uy * (off + 4)
            d.append(dw.Lines(tx - 7 * ux - 5 * uy, ty - 7 * uy + 5 * ux, tx, ty, tx - 7 * ux + 5 * uy, ty - 7 * uy - 5 * ux, fill="none", stroke=S.INK, stroke_width=1.4))
        text, col, it = _label_for(diagram, s.label, s.part, answers)
        if text:
            lx, ly = segment_label_position(ax, ay, bx, by, cx, cy, s.label_side, S.LABEL_GAP + 4 * len(text) * abs(uy))
            _text(d, lx, ly, text, colour=col, italic=it)

    for a in scene.by_type(Angle):
        vx, vy = v.px(pts[a.vertex].x, pts[a.vertex].y)
        ax, ay = v.px(pts[a.a].x, pts[a.a].y)
        qx, qy = v.px(pts[a.c].x, pts[a.c].y)
        t1, sweep = angle_geometry(vx, vy, ax, ay, qx, qy)
        text, col, it = _label_for(diagram, a.label, a.part, answers)
        if a.right:
            r = 11
            u1 = (math.cos(t1), -math.sin(t1))
            u2 = (math.cos(t1 + sweep), -math.sin(t1 + sweep))
            d.append(
                dw.Lines(vx + r * u1[0], vy + r * u1[1], vx + r * (u1[0] + u2[0]), vy + r * (u1[1] + u2[1]), vx + r * u2[0], vy + r * u2[1], fill="none", stroke=S.INK, stroke_width=1.4)
            )
            r_label = 2.2 * r
        else:
            r = angle_radius(sweep)
            steps = max(int(math.degrees(sweep) / 4), 2)
            arc = []
            for i in range(steps + 1):
                t = t1 + sweep * i / steps
                arc += [vx + r * math.cos(t), vy - r * math.sin(t)]
            d.append(dw.Lines(*arc, fill="none", stroke=S.INK, stroke_width=1.4))
            r_label = r + 9 + 3.5 * len(text)
        if text:
            tm = t1 + sweep / 2
            _text(d, vx + r_label * math.cos(tm), vy - r_label * math.sin(tm), text, colour=col, italic=it)

    for p in pts.values():
        if p.part and not answers:
            continue
        px, py = v.px(p.x, p.y)
        colour = S.TEAL if p.part else S.INK
        if p.dot or p.part:
            d.append(dw.Circle(px, py, 3.2, fill=colour))
        name = p.label
        if name:
            dx, dy = px - cx, py - cy
            n = math.hypot(dx, dy)
            if n < 1e-6 or scene.grid:
                dx, dy, n = 1, -1, math.sqrt(2)
            gap = 13 + 3 * len(name)
            marks = [a for a in scene.by_type(Angle) if a.vertex == p.id]
            if marks:  # put the name opposite the marked angle, clear of its arc
                a = marks[0]
                t1, sweep = angle_geometry(px, py, *v.px(pts[a.a].x, pts[a.a].y), *v.px(pts[a.c].x, pts[a.c].y))
                tm = t1 + sweep / 2 + math.pi
                dx, dy, n = math.cos(tm), -math.sin(tm), 1.0
                gap = 15 + 3 * len(name)
            _text(d, px + dx / n * gap, py + dy / n * gap, name, colour=colour, bold=not p.part, size=14)

    for t in scene.by_type(Text):
        text, col, it = _label_for(diagram, t.text, t.part, answers)
        if text:
            _text(d, *v.px(t.x, t.y), text, colour=col, italic=it, size=12 if t.size == "small" else S.FONT_SIZE)
    return d.drawing()


def table_cell(diagram: Diagram, cell: str, answers: bool) -> tuple[str, bool]:
    """(text, is_answer) for one table cell."""
    if cell.startswith("@"):
        p = diagram.part(cell[1:])
        return (p.answer, True) if answers else (p.label, False)
    return cell, False


def _table(diagram: Diagram, scene: Scene, answers: bool) -> dw.Drawing:
    table = scene.by_type(Table)[0]
    rows = table.rows
    ncol = max(len(r) for r in rows)

    def width_of(text):
        return 9 * len(text) + 22

    widths = [
        max(max(width_of(table_cell(diagram, r[c], a)[0]) for a in (False, True)) for r in rows if c < len(r))
        for c in range(ncol)
    ]
    widths = [max(w, 44) for w in widths]
    h = 32
    total_w = sum(widths)
    d = dw.Drawing(total_w + 4, h * len(rows) + 4)
    y = 2
    for ri, row in enumerate(rows):
        x = 2
        for ci, cell in enumerate(row):
            header = ri == 0 or (table.header_column and ci == 0)
            d.append(dw.Rectangle(x, y, widths[ci], h, fill=S.PAPER if header else "white", stroke=S.INK, stroke_width=1.2))
            text, is_ans = table_cell(diagram, cell, answers)
            if text:
                _text(d, x + widths[ci] / 2, y + h / 2, text, colour=S.TEAL if is_ans else S.INK, bold=header, size=14)
            x += widths[ci]
        y += h
    return d


def scene_svg(diagram: Diagram, scene: Scene, answers: bool) -> str:
    if scene.kind == "figure":
        return _figure(diagram, scene, answers).as_svg()
    if scene.kind == "table":
        return _table(diagram, scene, answers).as_svg()
    from .charts import chart_svg

    return chart_svg(diagram, scene, answers)
