"""Reading and drawing statistical charts (Years 7 to 11). Diagram questions.

Charts are drawn with matplotlib from the question's own data, and every
value is placed on a grid line so it can be read exactly.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from ...core import Draft, Generator, Question
from ...diagrams import labels as L
from ...diagrams.scene import Diagram, Part, Scene, Table
from ...fmt import LIST_SEP, dec, num
from ...registry import register

STRAND = "Statistics"
TOPIC = "Charts and diagrams"

CONTEXTS = [
    ("favourite fruit", ("Apple", "Banana", "Orange", "Grape", "Pear")),
    ("way of getting to school", ("Walk", "Bus", "Car", "Cycle", "Train")),
    ("favourite sport", ("Football", "Netball", "Tennis", "Swimming", "Rugby")),
    ("favourite pet", ("Dog", "Cat", "Fish", "Rabbit", "Hamster")),
]


def _split(rng: random.Random, total: int, parts: int, least: int = 1) -> list[int]:
    """``parts`` whole numbers, each at least ``least``, adding to ``total``."""
    spare = total - parts * least
    cuts = sorted(rng.randint(0, spare) for _ in range(parts - 1))
    return [least + b - a for a, b in zip([0] + cuts, cuts + [spare])]


def _chart(spec: dict, **kw) -> Scene:
    return Scene("chart", chart=spec, **kw)


@register
class BarChartDifference(Generator):
    id = "statistics.charts.bar_chart"
    title = "Reading a bar chart"
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    levels = {1: "Scale goes up in 1s", 2: "Scale goes up in 2s", 3: "Scale goes up in 5s"}
    SCALES = {1: (1, 2, 12), 2: (2, 10, 40), 3: (5, 20, 100)}  # value step, labelled step, top

    def build(self, level: int, rng: random.Random) -> Draft:
        unit, _, top = self.SCALES[level]
        ctx_i = rng.randrange(len(CONTEXTS))
        k = rng.randint(4, 5)
        values = [unit * rng.randint(1, top // unit) for _ in range(k)]
        i, j = rng.sample(range(k), 2)
        if values[i] == values[j]:
            values[i] = values[i] + unit if values[i] < top else values[i] - unit
        if values[i] < values[j]:
            i, j = j, i
        names = CONTEXTS[ctx_i][1][:k]
        diff = values[i] - values[j]
        text = f"The bar chart shows each pupil's {CONTEXTS[ctx_i][0]}. How many more pupils chose {names[i]} than {names[j]}?"
        return Draft(instruction=text, prompt="", answer=num(diff), answer_value=diff, data={"ctx": ctx_i, "values": tuple(values), "pair": (i, j)})

    def draw(self, q: Question) -> Diagram:
        unit, major, top = self.SCALES[q.level]
        values = list(q.data["values"])
        names = list(CONTEXTS[q.data["ctx"]][1][: len(values)])
        spec = {"type": "bar", "categories": names, "values": values, "ymax": top, "step": major, "minor": unit, "ylabel": "Number of pupils"}
        return Diagram((_chart(spec),), (Part("answer", "", str(q.answer_value), q.answer, None),))


PIE_TOTALS = {1: (36, 72, 180), 2: (24, 30, 40, 45, 60, 90, 120)}


@register
class PieChartRead(Generator):
    id = "statistics.charts.pie_chart_read"
    title = "Reading a pie chart"
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    levels = {
        1: "Total is a simple fraction of 360 (36, 72, 180)",
        2: "Other totals (24, 30, 40...)",
        3: "Work backwards: find the total from one sector",
    }

    def build(self, level: int, rng: random.Random) -> Draft:
        total = rng.choice(PIE_TOTALS[min(level, 2)] if level < 3 else (24, 30, 36, 40, 45, 60, 72, 90, 120))
        ctx_i = rng.randrange(len(CONTEXTS))
        k = rng.randint(3, 5)
        freqs = _split(rng, total, k, max(1, total // 12))
        per = 360 // total
        angles = [f * per for f in freqs]
        i = rng.randrange(k)
        names = CONTEXTS[ctx_i][1][:k]
        what = CONTEXTS[ctx_i][0]
        if level < 3:
            text = f"The pie chart shows the {what} of {total} pupils. How many pupils chose {names[i]}?"
            ans = freqs[i]
        else:
            text = f"The pie chart shows the {what} of some pupils. {freqs[i]} pupils chose {names[i]}. How many pupils are there altogether?"
            ans = total
        return Draft(instruction=text, prompt="", answer=num(ans), answer_value=ans, data={"ctx": ctx_i, "freqs": tuple(freqs), "angles": tuple(angles), "total": total, "i": i})

    def draw(self, q: Question) -> Diagram:
        angles = list(q.data["angles"])
        names = list(CONTEXTS[q.data["ctx"]][1][: len(angles)])
        spec = {"type": "pie", "labels": names, "angles": angles, "angle_labels": [L.degrees(a) for a in angles]}
        return Diagram((_chart(spec),), (Part("answer", "", str(q.answer_value), q.answer, None),))


@register
class PieChartAngles(Generator):
    id = "statistics.charts.pie_chart_angles"
    title = "Drawing a pie chart: work out the angles"
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    levels = {1: "Total is a simple fraction of 360 (36, 72, 180)", 2: "Other totals (24, 30, 40...)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        total = rng.choice(PIE_TOTALS[level])
        ctx_i = rng.randrange(len(CONTEXTS))
        k = rng.randint(3, 5)
        freqs = _split(rng, total, k, max(1, total // 12))
        angles = [f * 360 // total for f in freqs]
        names = CONTEXTS[ctx_i][1][:k]
        text = f"The table shows the {CONTEXTS[ctx_i][0]} of {total} pupils. Work out the angle of each sector of a pie chart."
        ans = LIST_SEP.join(rf"\text{{{n}}}: {a}^{{\circ}}" for n, a in zip(names, angles))
        return Draft(instruction=text, prompt="", answer=ans, answer_value=tuple(angles), data={"ctx": ctx_i, "freqs": tuple(freqs)})

    def draw(self, q: Question) -> Diagram:
        freqs = q.data["freqs"]
        total = sum(freqs)
        names = CONTEXTS[q.data["ctx"]][1][: len(freqs)]
        angles = [f * 360 // total for f in freqs]
        rows = [("Choice", "Frequency", "Angle")] + [(n, str(f), f"@a{i}") for i, (n, f) in enumerate(zip(names, freqs))]
        table = Scene("table", (Table("freq", tuple(rows), header_column=True),))
        parts = tuple(Part(f"a{i}", "", L.degrees(a), rf"\text{{{n}}}: {a}^{{\circ}}", a) for i, (n, a) in enumerate(zip(names, angles)))
        spec = {"type": "pie", "labels": list(names), "angles": angles, "angle_labels": [f"@a{i}" for i in range(len(angles))]}
        return Diagram((table, _chart(spec, answer_only=True)), parts)


@register
class BoxPlotRead(Generator):
    id = "statistics.charts.box_plot"
    title = "Reading a box plot"
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    levels = {1: "Scale goes up in 1s", 2: "Scale goes up in 2s"}

    def build(self, level: int, rng: random.Random) -> Draft:
        unit = level  # 1 or 2
        gaps = [rng.randint(1, 6) for _ in range(4)]
        lo = rng.randint(0, 8)
        five = [lo]
        for g in gaps:
            five.append(five[-1] + g)
        five = [unit * v for v in five]
        med, iqr, rng_ = five[2], five[3] - five[1], five[4] - five[0]
        text = "The box plot shows the marks scored in a test. Write down the median, and work out the interquartile range and the range."
        ans = LIST_SEP.join([rf"\text{{median}} = {med}", rf"\text{{IQR}} = {iqr}", rf"\text{{range}} = {rng_}"])
        return Draft(instruction=text, prompt="", answer=ans, answer_value=(med, iqr, rng_), data={"five": tuple(five)})

    def draw(self, q: Question) -> Diagram:
        five = list(q.data["five"])
        unit = q.level
        major = 5 * unit
        xmax = major * math.ceil((five[-1] + unit) / major)
        spec = {"type": "box", "five": five, "xmin": 0, "xmax": xmax, "step": major, "minor": unit, "xlabel": "Mark"}
        med, iqr, r = q.answer_value
        parts = (
            Part("median", "", f"median = {med}", rf"\text{{median}} = {med}", None),
            Part("iqr", "", f"IQR = {five[3]} − {five[1]} = {iqr}", rf"\text{{IQR}} = {iqr}", None),
            Part("range", "", f"range = {five[4]} − {five[0]} = {r}", rf"\text{{range}} = {r}", None),
        )
        return Diagram((_chart(spec),), parts)


@register
class HistogramFrequency(Generator):
    id = "statistics.charts.histogram"
    title = "Histograms: frequency from frequency density"
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    levels = {1: "Frequency of one class", 2: "Total frequency (every class)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        k = rng.randint(4, 5)
        widths = [rng.choice([5, 10, 10, 20]) for _ in range(k)]
        start = rng.choice([0, 10, 20])
        bounds = [start]
        for w in widths:
            bounds.append(bounds[-1] + w)
        units = [rng.randint(1, 15) for _ in range(k)]  # density = units x 0.2
        dens = [Fraction(u, 5) for u in units]
        freqs = [int(d * w) for d, w in zip(dens, widths)]
        data = {"bounds": tuple(bounds), "dens": tuple(str(d) for d in dens), "freqs": tuple(freqs)}
        if level == 1:
            i = rng.randrange(k)
            data["i"] = i
            text = f"The histogram shows the times, in minutes, that some people took to finish a puzzle. How many people took more than {bounds[i]} and up to {bounds[i + 1]} minutes?"
            return Draft(instruction=text, prompt="", answer=num(freqs[i]), answer_value=freqs[i], data=data)
        text = "The histogram shows the times, in minutes, that some people took to finish a puzzle. How many people are there altogether?"
        return Draft(instruction=text, prompt="", answer=num(sum(freqs)), answer_value=sum(freqs), data=data)

    def draw(self, q: Question) -> Diagram:
        bounds = list(q.data["bounds"])
        dens = [Fraction(d) for d in q.data["dens"]]
        top = max(dens)
        ystep = Fraction(1) if top > 2 else Fraction(2, 5)
        ymax = ystep * math.ceil(top / ystep + Fraction(1, 2))
        spec = {"type": "histogram", "bounds": bounds, "densities": [float(d) for d in dens], "ymax": float(ymax), "ystep": float(ystep), "yminor": 0.2, "xlabel": "Time (minutes)"}
        freqs = q.data["freqs"]
        if q.level == 1:
            i = q.data["i"]
            w = bounds[i + 1] - bounds[i]
            parts = (Part("answer", "", f"{w} × {L.number(dec(dens[i]))} = {freqs[i]}", q.answer, None),)
        else:
            parts = tuple(
                Part(f"f{i}", "", f"{bounds[i]}–{bounds[i + 1]}: {bounds[i + 1] - bounds[i]} × {L.number(dec(d))} = {f}", num(f), None)
                for i, (d, f) in enumerate(zip(dens, freqs))
            ) + (Part("answer", "", f"total = {sum(freqs)}", q.answer, None),)
        return Diagram((_chart(spec),), parts)


SCATTER = [
    ("Hours of revision", "Test mark"),
    ("Temperature (°C)", "Ice creams sold"),
    ("Height (cm)", "Arm span (cm)"),
    ("Age of car (years)", "Value (£1000s)"),
]


@register
class ScatterCorrelation(Generator):
    id = "statistics.charts.scatter_correlation"
    title = "Scatter graphs: type of correlation"
    strand = STRAND
    topic = TOPIC
    has_diagram = True
    levels = {1: "Strong correlation, or none", 2: "Weak correlation"}

    def build(self, level: int, rng: random.Random) -> Draft:
        kind = rng.choice(["positive", "negative", "none"] if level == 1 else ["positive", "negative"])
        n = rng.randint(5, 7)  # pairs of x values, symmetric about the middle
        mid = 15
        offsets = sorted(rng.sample(range(1, 13), n))
        xs = [mid - d for d in offsets] + [mid + d for d in offsets]
        slope = {"positive": 1, "negative": -1, "none": 0}[kind] * rng.choice([1, 1.5, 2])
        pattern = [rng.choice([-1, 1]) * rng.randint(1, 4) for _ in offsets]
        pattern[1] = -pattern[0]  # never all the same, so the noise has spread
        var_x = sum(d * d for d in offsets) * 2 / len(xs)
        mean_p = sum(pattern) / len(pattern)
        var_p = sum((p - mean_p) ** 2 for p in pattern) / len(pattern)
        # r = 1 / sqrt(1 + var(noise) / (slope^2 var(x))), so the ratio sets the strength.
        if kind == "none":
            scale = math.sqrt(var_x / var_p) * 1.2
        else:
            ratio = rng.uniform(0.04, 0.12) if level == 1 else rng.uniform(0.8, 1.4)
            scale = math.sqrt(ratio * slope * slope * var_x / var_p)
        base = 40 if slope >= 0 else 70
        noise = pattern + pattern  # the same noise at x = mid - d and mid + d: uncorrelated with x
        ys = [round(base + slope * (x - mid) + scale * e, 1) for x, e in zip(xs, noise)]
        ctx_i = rng.randrange(len(SCATTER))
        word = {"positive": "Positive correlation", "negative": "Negative correlation", "none": "No correlation"}[kind]
        if level == 2:
            word = "Weak " + word.lower()
        text = "Describe the correlation shown by the scatter graph."
        return Draft(instruction=text, prompt="", answer=rf"\text{{{word}}}", answer_value=kind, data={"points": tuple(zip(xs, ys)), "ctx": ctx_i, "word": word})

    def draw(self, q: Question) -> Diagram:
        pts = [list(p) for p in q.data["points"]]
        ys = [p[1] for p in pts]
        xl, yl = SCATTER[q.data["ctx"]]
        spec = {"type": "scatter", "points": pts, "xlim": [0, 30], "ylim": [math.floor(min(ys) / 10) * 10 - 5, math.ceil(max(ys) / 10) * 10 + 5], "xlabel": xl, "ylabel": yl}
        return Diagram((_chart(spec),), (Part("answer", "", q.data["word"], q.answer, None),))
