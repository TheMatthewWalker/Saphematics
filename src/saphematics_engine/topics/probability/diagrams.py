"""Probability with diagrams: tree diagrams, Venn diagrams and sample-space
grids (Years 9 to 11).

Tree branches and Venn regions that the pupil must work out are answer
parts, so lesson mode can fill them in one at a time before the final answer.
"""

from __future__ import annotations

import random
from fractions import Fraction

from ...core import Draft, Generator, Question
from ...diagrams import labels as L
from ...diagrams.scene import Circle, Diagram, FigureBuilder, Part, Polygon, Scene, Table, Text
from ...fmt import LIST_SEP, dec, frac, num, raw_frac
from ...registry import register

STRAND = "Probability"


def _p_tex(p, decimal: bool) -> str:
    return num(dec(p)) if decimal else frac(p)


def _p_text(p, decimal: bool) -> str:
    return L.number(dec(p)) if decimal else L.number(Fraction(p))


def _prob(rng: random.Random, decimal: bool) -> Fraction:
    if decimal:
        return Fraction(rng.randint(1, 9), 10)
    d = rng.randint(3, 9)
    n = rng.choice([k for k in range(1, d) if Fraction(k, d).denominator == d])
    return Fraction(n, d)


# --------------------------------------------------------------------------
# Tree diagrams
# --------------------------------------------------------------------------


def _tree(first: tuple[str, str], second: tuple[str, str], labels: dict) -> list:
    """Elements of a two-stage tree. ``labels`` maps branch keys ('1', '2',
    '11', '12', '21', '22') to (text, part)."""
    f = FigureBuilder()
    f.point("r", 0, 0)
    ys = {"1": 1.8, "2": -1.8, "11": 2.7, "12": 0.9, "21": -0.9, "22": -2.7}
    for key, y in ys.items():
        if len(key) == 1:
            f.point(f"n{key}", 3.0, y)
            f.point(f"m{key}", 4.7, y)  # second-stage branches start after the outcome's name
        else:
            f.point(f"n{key}", 8.0, y)
    for key, y in ys.items():
        parent = "r" if len(key) == 1 else f"m{key[0]}"
        text, part = labels.get(key, ("", ""))
        side = 1 if key.endswith("1") else -1
        f.segment(parent, f"n{key}", label=text, part=part, label_side=side)
        name = (first if len(key) == 1 else second)[int(key[-1]) - 1]
        x = 3.85 if len(key) == 1 else 8.2 + 0.11 * len(name)
        f.add(Text(f"t{key}", x, y, name, size="small"))
    return f.elements


class _Tree(Generator):
    strand = STRAND
    topic = "Tree diagrams"
    has_diagram = True


INDEPENDENT = [
    ("A biased coin lands on heads with probability {p}. A spinner lands on red with probability {q}. The coin is thrown and the spinner is spun.",
     ("Heads", "Tails"), ("Red", "Not red"),
     ("the coin shows heads", "the coin shows tails"), ("the spinner lands on red", "the spinner does not land on red")),
    ("The probability that Amir is late on Monday is {p}. The probability that he is late on Tuesday is {q}, whatever happens on Monday.",
     ("Late", "On time"), ("Late", "On time"),
     ("Amir is late on Monday", "Amir is on time on Monday"), ("he is late on Tuesday", "he is on time on Tuesday")),
    ("The probability that it rains on Saturday is {p}. The probability that it rains on Sunday is {q}, whatever happens on Saturday.",
     ("Rain", "No rain"), ("Rain", "No rain"),
     ("it rains on Saturday", "it does not rain on Saturday"), ("it rains on Sunday", "it does not rain on Sunday")),
]


def _outcome(ctx, stage: int, which: int) -> str:
    return (ctx[3] if stage == 1 else ctx[4])[which]


class _Independent(_Tree):
    levels = {1: "Decimal probabilities", 2: "Fraction probabilities"}

    def _setup(self, level, rng):
        ctx_i = rng.randrange(len(INDEPENDENT))
        p, q = _prob(rng, level == 1), _prob(rng, level == 1)
        return ctx_i, p, q

    def _intro(self, ctx_i, p, q, decimal):
        fmt = (lambda v: f"\\({_p_tex(v, decimal)}\\)")
        return INDEPENDENT[ctx_i][0].format(p=fmt(p), q=fmt(q))

    def draw(self, q: Question) -> Diagram:
        d = q.data
        decimal = q.level == 1
        p, r = Fraction(d["p"]), Fraction(d["q"])
        ctx = INDEPENDENT[d["ctx"]]
        parts = [
            Part("b2", "", _p_text(1 - p, decimal), _p_tex(1 - p, decimal), None),
            Part("b12", "", _p_text(1 - r, decimal), _p_tex(1 - r, decimal), None),
            Part("b22", "", _p_text(1 - r, decimal), _p_tex(1 - r, decimal), None),
        ]
        labels = {
            "1": (_p_text(p, decimal), ""),
            "2": ("", "b2"),
            "11": (_p_text(r, decimal), ""),
            "12": ("", "b12"),
            "21": (_p_text(r, decimal), ""),
            "22": ("", "b22"),
        }
        parts.append(Part("answer", "", L.number(dec(q.answer_value)) if decimal else L.number(q.answer_value), q.answer, None))
        scene = Scene("figure", tuple(_tree(ctx[1], ctx[2], labels)), to_scale=False)
        return Diagram((scene,), tuple(parts))


@register
class TreeIndependent(_Independent):
    id = "probability.tree.independent_one_path"
    title = "Tree diagrams: independent events (one path)"

    def build(self, level: int, rng: random.Random) -> Draft:
        ctx_i, p, q_ = self._setup(level, rng)
        i, j = rng.randint(0, 1), rng.randint(0, 1)
        if i == 0 and j == 0:
            j = 1  # at least one branch needs the "1 minus" step
        ans = (p if i == 0 else 1 - p) * (q_ if j == 0 else 1 - q_)
        ctx = INDEPENDENT[ctx_i]
        text = (
            self._intro(ctx_i, p, q_, level == 1)
            + f" Complete the tree diagram, then work out the probability that {_outcome(ctx, 1, i)} and {_outcome(ctx, 2, j)}."
        )
        return Draft(instruction=text, prompt="", answer=_p_tex(ans, level == 1), answer_value=ans, data={"ctx": ctx_i, "p": str(p), "q": str(q_), "path": (i, j)})


@register
class TreeIndependentEither(_Independent):
    id = "probability.tree.independent_two_paths"
    title = "Tree diagrams: independent events (add two paths)"

    def build(self, level: int, rng: random.Random) -> Draft:
        ctx_i, p, q_ = self._setup(level, rng)
        ans = p * (1 - q_) + (1 - p) * q_
        ctx = INDEPENDENT[ctx_i]
        text = (
            self._intro(ctx_i, p, q_, level == 1)
            + f" Complete the tree diagram, then work out the probability that exactly one of these happens: {_outcome(ctx, 1, 0)}; {_outcome(ctx, 2, 0)}."
        )
        return Draft(instruction=text, prompt="", answer=_p_tex(ans, level == 1), answer_value=ans, data={"ctx": ctx_i, "p": str(p), "q": str(q_)})


@register
class TreeWithoutReplacement(_Tree):
    id = "probability.tree.without_replacement"
    title = "Tree diagrams: without replacement"
    levels = {1: "Both the same named colour (one path)", 2: "One of each colour (add two paths)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        r, b = rng.randint(2, 9), rng.randint(2, 9)
        n = r + b
        if level == 1:
            colour = rng.choice(["red", "blue"])
            k = r if colour == "red" else b
            ans = Fraction(k * (k - 1), n * (n - 1))
            ask = f"both counters are {colour}"
        else:
            ans = Fraction(2 * r * b, n * (n - 1))
            ask = "one counter of each colour is taken"
            colour = ""
        text = (
            f"A bag contains {r} red and {b} blue counters. Two counters are taken at random, without replacement. "
            f"Complete the tree diagram, then work out the probability that {ask}."
        )
        return Draft(instruction=text, prompt="", answer=frac(ans), answer_value=ans, data={"r": r, "b": b, "colour": colour})

    def draw(self, q: Question) -> Diagram:
        r, b = q.data["r"], q.data["b"]
        n = r + b
        second = {"11": (r - 1, n - 1), "12": (b, n - 1), "21": (r, n - 1), "22": (b - 1, n - 1)}
        labels = {"1": (f"{r}/{n}", ""), "2": (f"{b}/{n}", "")}
        parts = []
        for key, (top, bottom) in second.items():
            labels[key] = ("", f"b{key}")
            parts.append(Part(f"b{key}", "", f"{top}/{bottom}", raw_frac(top, bottom), None))
        parts.append(Part("answer", "", L.number(q.answer_value), q.answer, None))
        scene = Scene("figure", tuple(_tree(("Red", "Blue"), ("Red", "Blue"), labels)), to_scale=False)
        return Diagram((scene,), tuple(parts))


# --------------------------------------------------------------------------
# Venn diagrams
# --------------------------------------------------------------------------

VENN = [  # group, first set, second set, letters, second set's object (for "but not ...")
    ("students", "study French", "study Spanish", "F", "S", "Spanish"),
    ("people", "own a cat", "own a dog", "C", "D", "a dog"),
    ("members of a club", "play football", "play tennis", "F", "T", "tennis"),
    ("pupils", "have a brother", "have a sister", "B", "S", "a sister"),
]


def _venn_numbers(rng: random.Random) -> tuple[int, int, int, int]:
    """(only A, both, only B, neither), all at least 1."""
    return rng.randint(2, 20), rng.randint(1, 12), rng.randint(2, 20), rng.randint(1, 15)


def _venn_scene(ctx, regions: dict) -> Scene:
    """``regions`` maps 'a', 'ab', 'b', 'n' to (text, part)."""
    f = FigureBuilder()
    for pid, (x, y) in {"c1": (-1.1, 0), "c2": (1.1, 0), "k1": (-4.2, -2.6), "k2": (4.2, -2.6), "k3": (4.2, 2.6), "k4": (-4.2, 2.6)}.items():
        f.point(pid, x, y)
    f.add(Polygon("universe", ("k1", "k2", "k3", "k4"), fill="none"))
    f.add(Circle("A", "c1", 2.0), Circle("B", "c2", 2.0))
    f.add(Text("nameA", -2.6, 2.0, ctx[3]), Text("nameB", 2.6, 2.0, ctx[4]), Text("xi", -3.8, 2.25, "ξ"))
    where = {"a": (-1.9, 0), "ab": (0, 0), "b": (1.9, 0), "n": (3.5, -2.1)}
    for key, (x, y) in where.items():
        text, part = regions[key]
        f.add(Text(f"r_{key}", x, y, text, part=part))
    return f.scene(to_scale=False)


class _Venn(Generator):
    strand = STRAND
    topic = "Venn diagrams"
    has_diagram = True

    def _regions(self, q):
        a, ab, b, n = q.data["regions"]
        return {"a": (str(a), ""), "ab": (str(ab), ""), "b": (str(b), ""), "n": (str(n), "")}

    def draw(self, q: Question) -> Diagram:
        ctx = VENN[q.data["ctx"]]
        return Diagram((_venn_scene(ctx, self._regions(q)),), (Part("answer", "", L.number(q.answer_value), q.answer, None),))


@register
class VennComplete(_Venn):
    id = "probability.venn.complete"
    title = "Venn diagrams: complete from information"
    levels = {1: "Given the total, each set and the overlap", 2: "Given the total, each set and how many are in neither"}

    def build(self, level: int, rng: random.Random) -> Draft:
        ctx_i = rng.randrange(len(VENN))
        a, ab, b, n = _venn_numbers(rng)
        ctx = VENN[ctx_i]
        total = a + ab + b + n
        both = f"{ab} do both" if level == 1 else f"{n} do neither"
        text = f"There are {total} {ctx[0]}. {a + ab} {ctx[1]}. {b + ab} {ctx[2]}. {both}. Complete the Venn diagram."
        ans = LIST_SEP.join([rf"\text{{{ctx[3]} only}} = {a}", rf"\text{{both}} = {ab}", rf"\text{{{ctx[4]} only}} = {b}", rf"\text{{neither}} = {n}"])
        return Draft(instruction=text, prompt="", answer=ans, answer_value=(a, ab, b, n), data={"ctx": ctx_i, "regions": (a, ab, b, n)})

    def draw(self, q: Question) -> Diagram:
        ctx = VENN[q.data["ctx"]]
        a, ab, b, n = q.data["regions"]
        order = ["ab", "a", "b", "n"] if q.level == 1 else ["n", "ab", "a", "b"]
        values = {"a": a, "ab": ab, "b": b, "n": n}
        given = "ab" if q.level == 1 else "n"
        regions = {k: (str(values[k]), "") if k == given else ("", k) for k in values}
        names = {"a": f"{ctx[3]} only", "ab": "both", "b": f"{ctx[4]} only", "n": "neither"}
        parts = tuple(Part(k, "", str(values[k]), rf"\text{{{names[k]}}} = {values[k]}", None) for k in order if k != given)
        return Diagram((_venn_scene(ctx, regions),), parts)


@register
class VennProbability(_Venn):
    id = "probability.venn.probability"
    title = "Venn diagrams: probabilities"
    levels = {1: "One region", 2: "A whole set, or not in a set", 3: "Either set (the union)"}

    def build(self, level: int, rng: random.Random) -> Draft:
        ctx_i = rng.randrange(len(VENN))
        a, ab, b, n = _venn_numbers(rng)
        ctx = VENN[ctx_i]
        total = a + ab + b + n
        x, y = ctx[1], ctx[2]
        choice = rng.randint(0, 2)
        if level == 1:
            ask, count = [(f"{x} and {y}", ab), (f"{x} but not {ctx[5]}", a), ("do neither", n)][choice]
        elif level == 2:
            ask, count = [(x, a + ab), (y, b + ab), (f"do not {x}", b + n)][choice]
        else:
            ask, count = f"{x} or {y} (or both)", a + ab + b
        p = Fraction(count, total)
        text = f"The Venn diagram shows information about {total} {ctx[0]}. One is chosen at random. Work out the probability that they {ask}."
        return Draft(instruction=text, prompt="", answer=frac(p), answer_value=p, data={"ctx": ctx_i, "regions": (a, ab, b, n), "count": count})


@register
class VennConditional(_Venn):
    id = "probability.venn.conditional"
    title = "Venn diagrams: conditional probability"
    levels = {1: "Given one set, the probability of the other"}

    def build(self, level: int, rng: random.Random) -> Draft:
        ctx_i = rng.randrange(len(VENN))
        a, ab, b, n = _venn_numbers(rng)
        ctx = VENN[ctx_i]
        total = a + ab + b + n
        given_first = rng.random() < 0.5
        given, other = (ctx[1], ctx[2]) if given_first else (ctx[2], ctx[1])
        p = Fraction(ab, (a if given_first else b) + ab)
        text = (
            f"The Venn diagram shows information about {total} {ctx[0]}. One of those who {given} is chosen at random. "
            f"Work out the probability that they also {other}."
        )
        return Draft(instruction=text, prompt="", answer=frac(p), answer_value=p, data={"ctx": ctx_i, "regions": (a, ab, b, n), "given_first": given_first})


# --------------------------------------------------------------------------
# Sample space
# --------------------------------------------------------------------------


@register
class SampleSpace(Generator):
    id = "probability.sample_space.two_events"
    title = "Sample-space diagrams"
    strand = STRAND
    topic = "Sample-space diagrams"
    has_diagram = True
    levels = {1: "Two dice: total equal to a number", 2: "Two dice: total greater than a number", 3: "Two spinners: product"}

    def build(self, level: int, rng: random.Random) -> Draft:
        if level < 3:
            first, second, op = tuple(range(1, 7)), tuple(range(1, 7)), "+"
        else:
            first, second, op = tuple(range(1, rng.choice([4, 5]) + 1)), tuple(range(1, rng.choice([4, 5, 6]) + 1)), "×"
        results = [a + b if op == "+" else a * b for a in first for b in second]
        if level == 1:
            k = rng.randint(3, 11)
            count = results.count(k)
            ask = f"the total is {k}"
        elif level == 2:
            k = rng.randint(5, 10)
            count = sum(r > k for r in results)
            ask = f"the total is greater than {k}"
        else:
            k = rng.choice(sorted(set(results))[1:-1])
            kind = rng.choice(["greater", "even"])
            if kind == "even":
                count, ask = sum(r % 2 == 0 for r in results), "the product is even"
            else:
                count, ask = sum(r > k for r in results), f"the product is greater than {k}"
        p = Fraction(count, len(results))
        what = "Two fair six-sided dice are rolled and the scores are added." if level < 3 else (
            f"Two fair spinners, numbered 1 to {len(first)} and 1 to {len(second)}, are spun and the scores are multiplied."
        )
        text = f"{what} The sample-space diagram shows every outcome. Work out the probability that {ask}."
        return Draft(instruction=text, prompt="", answer=frac(p), answer_value=p, data={"first": first, "second": second, "op": op, "count": count})

    def draw(self, q: Question) -> Diagram:
        first, second, op = q.data["first"], q.data["second"], q.data["op"]
        rows = [(op,) + tuple(str(b) for b in second)]
        for a in first:
            rows.append((str(a),) + tuple(str(a + b if op == "+" else a * b) for b in second))
        scene = Scene("table", (Table("grid", tuple(rows), header_column=True),))
        return Diagram((scene,), (Part("answer", "", L.number(q.answer_value), q.answer, None),))
