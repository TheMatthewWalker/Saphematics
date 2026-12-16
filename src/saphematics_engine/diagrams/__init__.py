"""Diagrams: drawn from a finished question's own numbers.

* ``scene``  : the plain-data description (points, sides, angles, charts, tables, answer parts)
* ``render`` : static SVG for worksheets and answer keys
* ``Diagram.to_json`` : the same description for the lesson-mode player (JSXGraph)

The scene module has no dependencies. Rendering needs the ``diagrams`` extra
(drawsvg and matplotlib).
"""

from .scene import Angle, Circle, Curve, Diagram, FigureBuilder, Grid, Part, Point, Polygon, Scene, Segment, Table, Text

__all__ = ["Angle", "Circle", "Curve", "Diagram", "FigureBuilder", "Grid", "Part", "Point", "Polygon", "Scene", "Segment", "Table", "Text", "render_svgs"]


def render_svgs(diagram: Diagram, answers: bool = False) -> list[str]:
    """One SVG string per scene. Without answers, answer-only scenes are left
    out and answer parts show their placeholder."""
    from .svg import scene_svg

    return [scene_svg(diagram, s, answers) for s in diagram.scenes if answers or not s.answer_only]
