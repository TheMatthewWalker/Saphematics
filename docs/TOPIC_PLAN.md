# Topic and difficulty plan (Years 7 to 11)

This is the plan for the question bank: which topics exist, how difficulty
rises inside each one, and how we stop a harder level from turning into a
different topic. The full list of built question types, with a real example
at every level, is in [TOPIC_CATALOGUE.md](TOPIC_CATALOGUE.md).

## 1. How difficulty works

**One method, one question type.** Each question type (a "generator") tests
exactly one method. When a harder version needs a *different* method, it is a
separate question type, not a higher level. This is the same rule as the
original addition split:

| Looks like one topic | Is really two methods, so two question types |
| --- | --- |
| Addition | Without carrying / with carrying |
| Adding fractions | Same denominator / one denominator a multiple of the other / different denominators |
| Expanding brackets | Single bracket / double brackets / triple brackets |
| Factorising | Common factor / quadratic / difference of two squares |
| Index laws | Multiply / divide / power of a power / zero and negative / fractional |
| Equations | One-step / two-step / unknown on both sides / brackets |
| Area | One question type per shape |
| Probability | Single event / independent (AND) / without replacement |

**What a level is allowed to change.** Inside one question type, a higher
level may only:

1. use bigger or longer numbers (2-digit to 3-digit);
2. move to the next kind of number the method already covers (whole numbers,
   then decimals, then negatives or fractions as *answers*);
3. add steps of the *same* method (three terms instead of two);
4. ask the same relationship backwards (find a length from the area).

A level never introduces a method the pupil has not been taught for that
question type. Where a level uses an earlier topic (for example an angle
question where the angles are written as `2x + 10`), that earlier topic is a
named prerequisite and the level description says so.

**How many levels.** Every question type uses the shared 1 to 5 scale, but
has only as many levels as there are real steps: from 1 (exact trig values)
to 5 (rounding to significant figures). A teacher can still ask for "levels 2
to 4" across several topics; each question type clamps to its nearest level.

## 2. Topic map

Built: 192 question types, 539 levels, of which 38 types (88 levels) are
diagram questions drawn by the drawing layer (see "Diagrams" in
[ARCHITECTURE.md](ARCHITECTURE.md)). "Later" topics are planned but not built yet.

| Strand | Topic | Years | Tier | Status |
| --- | --- | --- | --- | --- |
| Number | Place value, ordering integers and decimals | 7 | KS3 | Built |
| Number | Addition and subtraction (carry / borrow) | 7 | KS3 | Built |
| Number | Times tables, short and long multiplication, short and long division, remainders | 7 | KS3 | Built |
| Number | Order of operations (BIDMAS) | 7 | KS3 | Built |
| Number | Negative numbers | 7 | KS3 | Built |
| Number | Factors, multiples, primes, prime factorisation, HCF, LCM | 7 to 8 | KS3 | Built |
| Number | Squares, cubes, roots | 7 to 8 | KS3 | Built |
| Number | Index laws (numbers), zero and negative indices | 8 to 10 | F/H | Built |
| Number | Fractional indices | 10 to 11 | H | Built |
| Number | Fractions (simplify, equivalent, mixed, four operations, of an amount) | 7 to 9 | KS3 | Built |
| Number | Decimals (four operations, ×/÷ by powers of 10) | 7 to 8 | KS3 | Built |
| Number | Fractions, decimals, percentages conversions | 7 to 9 | KS3 | Built |
| Number | Recurring decimals to fractions | 10 to 11 | H | Built |
| Number | Rounding (10/100/1000, d.p., s.f.), estimation | 7 to 9 | KS3/F | Built |
| Number | Error intervals and truncation | 10 to 11 | F/H | Built |
| Number | Standard form (convert, calculate) | 9 to 10 | F/H | Built |
| Number | Surds (simplify, add, multiply, rationalise) | 10 to 11 | H | Built |
| Number | Upper and lower bounds in calculations | 11 | H | Later (next batch) |
| Algebra | Collecting like terms, simplifying products, substitution | 7 | KS3 | Built |
| Algebra | Expanding single, double, triple brackets | 7 to 11 | KS3/F/H | Built |
| Algebra | Factorising (common factor, quadratics, difference of two squares) | 8 to 11 | F/H | Built |
| Algebra | Index laws with letters | 8 to 10 | F | Built |
| Algebra | Linear equations (one-step, two-step, both sides, brackets) | 7 to 9 | KS3 | Built |
| Algebra | Inequalities (solve, double, integer solutions) | 9 to 10 | F | Built |
| Algebra | Changing the subject | 9 to 11 | F/H | Built |
| Algebra | Simultaneous linear equations | 10 | F/H | Built |
| Algebra | Quadratic equations (factorising, formula, completing the square) | 10 to 11 | F/H | Built |
| Algebra | Algebraic fractions | 11 | H | Built |
| Algebra | Sequences (arithmetic, geometric, linear and quadratic nth term) | 7 to 11 | KS3/F/H | Built |
| Algebra | Straight-line graphs (gradient, y = mx + c, equation of a line, parallel, perpendicular, midpoint) | 8 to 11 | F/H | Built |
| Algebra | Functions (evaluate, composite, inverse) | 11 | H | Built |
| Algebra | Iteration, quadratic and non-linear simultaneous equations, quadratic inequalities | 11 | H | Later (next batch) |
| Algebra | Gradient and equation of a line from its graph; table of values and graph (straight line, quadratic) | 8 to 11 | F/H | Built (diagrams) |
| Algebra | Real-life graphs, sketching cubic and reciprocal graphs, gradients and areas under curves, transformations of graphs | 9 to 11 | F/H | Later (diagrams) |
| Ratio | Simplifying ratios, 1 : n, sharing | 7 to 9 | KS3/F | Built |
| Ratio | Percentages (of amount, increase/decrease, express as, change, reverse) | 7 to 10 | KS3/F | Built |
| Ratio | Simple and compound interest, depreciation | 9 to 10 | F | Built |
| Ratio | Unitary method, direct and inverse proportion equations | 8 to 11 | F/H | Built |
| Ratio | Compound measures (speed, density, pressure) | 9 to 10 | F | Built |
| Ratio | Best buys, exchange rates, growth and decay over time | 8 to 10 | F | Later (next batch) |
| Geometry | Angle facts (line, point, triangle, quadrilateral) | 7 to 8 | KS3 | Built |
| Geometry | Polygon angles | 8 to 9 | KS3/F | Built |
| Geometry | Area and perimeter (rectangle, triangle, parallelogram, trapezium) | 7 to 8 | KS3 | Built |
| Geometry | Circles (circumference, area, arcs, sectors) | 8 to 10 | KS3/F/H | Built |
| Geometry | Volume and surface area (cuboid, prism, cylinder, pyramid, cone, sphere) | 8 to 11 | F/H | Built |
| Geometry | Pythagoras, distance between points | 9 to 10 | F | Built |
| Geometry | Trigonometry (sides, angles, exact values) | 10 to 11 | F/H | Built |
| Geometry | Metric units, area and volume units | 7 to 9 | KS3 | Built |
| Geometry | Column vectors | 10 to 11 | F/H | Built |
| Geometry | Angles in parallel lines (corresponding, alternate, co-interior) | 7 to 8 | KS3 | Built (diagrams) |
| Geometry | Bearings (from a marked angle, back bearings) | 8 to 10 | F | Built (diagrams) |
| Geometry | Transformations (translation, reflection, rotation, enlargement incl. fractional and negative) | 7 to 11 | KS3/F/H | Built (diagrams) |
| Geometry | Similar triangles: missing sides | 9 to 10 | F/H | Built (diagrams) |
| Geometry | Sine rule, cosine rule, area ½ab sin C | 10 to 11 | H | Built (diagrams) |
| Geometry | Circle theorems (angle at centre, same segment, semicircle, cyclic quadrilateral, tangent and radius, alternate segment) | 10 to 11 | H | Built (diagrams) |
| Geometry | Constructions, loci, congruence proofs, plans and elevations, vector proof | 8 to 11 | KS3/F/H | Later (diagrams) |
| Probability | Single events, missing probability, expected outcomes | 7 to 9 | KS3/F | Built |
| Probability | Independent and dependent (without replacement) events | 9 to 11 | F/H | Built |
| Probability | Tree diagrams (independent, without replacement), Venn diagrams (complete, probability, conditional), sample-space grids | 9 to 11 | F/H | Built (diagrams) |
| Statistics | Mean, median, mode, range | 7 | KS3 | Built |
| Statistics | Mean from a frequency table, estimated mean from grouped data | 8 to 10 | F | Built |
| Statistics | Bar charts, pie charts (read and draw), scatter graphs (correlation), box plots, histograms | 7 to 11 | KS3/F/H | Built (diagrams) |
| Statistics | Line graphs, cumulative frequency, comparing box plots, lines of best fit | 8 to 11 | F/H | Later (diagrams) |

## 3. Boundary check: do levels stay in their topic?

I went through every question type and asked "could a higher level need a
skill from a different topic?". Where the answer was yes, the fix is listed.
Each rule is enforced by an automatic test in `tests/checks_*.py`, run over
thousands of random questions, not just by eye.

| Question type | Risk | What we did | Enforced by test |
| --- | --- | --- | --- |
| Addition without carrying | Old code only checked the units column, so 150 + 160 carried in the tens | Every column built so it cannot carry | No column carries |
| Subtraction with borrowing (level 1) | 1-digit minus 1-digit can never borrow, so the old generator froze | Level 1 is 2-digit minus 1-digit | A borrow happens; answer positive |
| Order of operations | Working could go negative and need the negative-numbers topic | Every intermediate value kept positive; squares only from level 3; division only from level 4 | Answer ≥ 0; no ^ or ÷ below their level |
| Short and long division | Remainders are a separate skill | Exact-answer generators never leave a remainder; remainders have their own type | Divides exactly / remainder between 1 and divisor − 1 |
| Negative numbers, add/subtract | Level 1 could need adding a negative | Each level introduces one sign step: past zero, start negative, + (−), − (−) | Level 3 has + (−); level 4 has − (−) |
| Index laws (numbers) | Dividing could give a zero or negative index | Answer index is always at least 1; zero/negative indices have their own type | Answer index ≥ 1, one base only |
| Adding fractions | "Different denominators" could include easy related ones, or need mixed numbers too early | Related, coprime and shared-factor denominators split; mixed-number answers only at the level that says so | Denominators coprime (levels 1 to 2), share a factor (level 3), never a multiple |
| Simplifying fractions in questions | Question fractions like 2/8 mix in a simplifying step | Question fractions are already in simplest form | Answers in simplest form |
| Rounding | "Round to 1 d.p." might never show the 9-rollover case | Roll-over has its own level, built deliberately | Answer keeps trailing zeros (4.0); level 4 changes 3+ digits |
| Significant figures | Decimals below 1 (leading zeros) are a separate idea | Whole numbers at levels 1 to 2, decimals over 1 at level 3, below 1 at level 4 | Level 1 to 2 inputs whole; level 4 input < 1 |
| Error intervals | 1000 to 1 s.f. has a lower bound of 950, not 500: a different place value | Powers of ten are never used as the rounded value | Every value in the interval rounds back |
| Estimation | A number already at 1 s.f. needs no rounding | Every number is built near, but not at, its rounded value | Every number changes when rounded |
| Linear equations | Fraction answers belong to a later step | Whole-number answers until the level that says "fraction answers" | Integer / negative / non-integer per level |
| Simultaneous equations | "Multiply one equation" could accidentally already match, or need both | Coefficients chosen so level 1 matches, level 2 needs one multiplier, level 3 needs two | Matching / one multiple / no multiple per level |
| Quadratic formula | Some quadratics factorise, so the formula isn't needed | Discriminant is always a non-square | Roots irrational |
| Factorising quadratics | Brackets could still share a factor | Each bracket built with no common factor | Each bracket fully factorised |
| Inequalities | Dividing by a negative is a separate rule | Only level 4 has a negative coefficient | The sign flips at level 4 only |
| Geometric sequences | Halving could produce fractions | Start value chosen so six terms stay whole | Ratio > 1, between 0 and 1, or negative per level |
| Angle facts with algebra | Needs solving equations | Allowed: two-step equations are a stated prerequisite of that level | Solving gives positive angles |
| Area/volume, find a length | Needs rearranging | Only at the "work backwards" level | Given area and length give the hidden length |
| Mode | Two modes would make the answer ambiguous | The mode always appears strictly more often | Exactly one mode |
| Pythagoras / trig to 1 d.p. | Rounding at a halfway point would be ambiguous | Values are irrational; checked at 80 digits | Matches SymPy at 80 digits |
| Parallel-line angles | "Alternate" could be drawn in a corresponding position | Each fact has its own generator and list of angle positions | Measured: alternate angles lie on opposite sides between the lines, co-interior on the same side |
| Sine rule, finding an angle | The ambiguous case gives two answers | The side opposite the unknown angle is always the shorter one | That side is shorter, so the angle is acute and unique |
| Cosine rule | Obtuse angles use a negative cosine | Obtuse angles only at the level that says so | Angle above 90° only at that level |
| Similar triangles | A reflected triangle needs matching by angles | Reflection only at level 3; sides matched by the angle marks | Scale factor whole at level 1, not whole at level 2 |
| Transformations | The image could fall off the grid | The shape's position is chosen from the range that keeps it and its image on the grid | Every image vertex is a grid point on the grid |
| Tree diagrams | "Both" with no "not" branch needs no subtraction | At least one branch on the path is the "1 minus" branch | Brute-force count over every outcome |
| Pie charts | Angles that are not whole numbers | Totals divide 360 | Every angle is a whole number and they add to 360° |
| Bar charts, box plots, histograms | Values between grid lines would be guesses | Every value is placed on a grid line of its level's scale | Every bar, quartile and density sits on a grid line |
| Scatter graphs | "Weak" could look strong, "none" could look correlated | The noise is built with a set spread and is uncorrelated with x | Correlation coefficient above 0.85 (strong), 0.35 to 0.8 (weak), 0 (none) |

## 4. Open questions for you

1. **Level names.** Decided: levels are numbered 1 to 5.
2. **Topic order.** The catalogue groups topics by strand. A default teaching
   order for the topic picker is to be confirmed.
3. **Next batch.** Bounds in calculations, iteration, best buys, exchange
   rates and non-linear simultaneous equations are the remaining text-only
   topics. Everything else left needs diagrams, which belongs with the
   website's drawing layer.
