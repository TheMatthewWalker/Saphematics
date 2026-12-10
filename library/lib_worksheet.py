"""Build a classroom worksheet as a single HTML file.

On screen the page is a classroom display: all questions are shown and the
answers can be revealed one at a time (click, or press Space / Right arrow).
When printed, the same file lays out as an A4 question paper, with an
optional answer sheet on its own page.
"""

import html
import random
from datetime import date

# Exam-style wording for each operation. {a} and {b} are the numbers.
WORDING = {
    "+": [
        "Work out {a} + {b}",
        "Calculate {a} + {b}",
        "Find the sum of {a} and {b}",
        "Work out the total of {a} and {b}",
    ],
    "-": [
        "Work out {a} − {b}",
        "Calculate {a} − {b}",
        "Find the difference between {a} and {b}",
        "Subtract {b} from {a}",
    ],
    "*": [
        "Work out {a} × {b}",
        "Calculate {a} × {b}",
        "Find the product of {a} and {b}",
        "Multiply {a} by {b}",
    ],
    "/": [
        "Work out {a} ÷ {b}",
        "Calculate {a} ÷ {b}",
        "Divide {a} by {b}",
        "How many times does {b} go into {a}?",
    ],
    "/r": [
        "Work out {a} ÷ {b}. Give your answer with a remainder.",
        "Divide {a} by {b}. Give your answer with a remainder.",
        "Calculate {a} ÷ {b}, giving any remainder.",
    ],
}


def make_question(a, op, b, answer, marks=1):
    """Return one question as a dict with exam-style wording."""
    text = random.choice(WORDING[op]).format(a=a, b=b)
    return {"text": text, "answer": answer, "marks": marks}


def _mark_word(n):
    return "mark" if n == 1 else "marks"


def build_html(questions, title, subtitle=""):
    """Return the full worksheet as an HTML string."""
    esc = html.escape
    total = sum(q["marks"] for q in questions)
    today = date.today().strftime("%d %B %Y")

    # Classroom display cards
    cards = []
    for i, q in enumerate(questions, 1):
        cards.append(
            f'<li class="card" data-i="{i - 1}">'
            f'<div class="qnum">{i}</div>'
            f'<div class="qtext">{esc(q["text"])}</div>'
            f'<div class="ans"><span class="ans-label">Answer</span>'
            f'<span class="ans-value">{esc(str(q["answer"]))}</span></div>'
            f'<button class="reveal" type="button">Show answer</button>'
            f"</li>"
        )

    # Printed question paper
    paper_qs = []
    for i, q in enumerate(questions, 1):
        m = q["marks"]
        paper_qs.append(
            f'<div class="pq">'
            f'<div class="pq-num">{i}</div>'
            f'<div class="pq-body">'
            f'<p class="pq-text">{esc(q["text"])}</p>'
            f'<div class="pq-working"></div>'
            f'<div class="pq-answer">'
            f'<span class="dots"></span><span class="pq-mark">({m})</span></div>'
            f'<p class="pq-total">(Total for Question {i} is {m} {_mark_word(m)})</p>'
            f"</div></div>"
        )

    # Printed answer sheet
    rows = "".join(
        f'<tr><td>{i}</td><td>{esc(str(q["answer"]))}</td><td>{q["marks"]}</td></tr>'
        for i, q in enumerate(questions, 1)
    )

    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: Arial, Helvetica, sans-serif; color: #111; background: #f3f4f6; }}
  .print-only {{ display: none; }}

  /* ---------- Classroom display ---------- */
  .toolbar {{ position: sticky; top: 0; z-index: 2; display: flex; flex-wrap: wrap; gap: 10px;
             align-items: center; padding: 12px 24px; background: #1f2937; color: #fff; }}
  .toolbar h1 {{ font-size: 20px; margin: 0 auto 0 0; }}
  .toolbar button {{ font: inherit; font-size: 15px; padding: 8px 14px; border: 0; border-radius: 6px;
                     background: #374151; color: #fff; cursor: pointer; }}
  .toolbar button.primary {{ background: #2563eb; }}
  .toolbar button:hover {{ filter: brightness(1.15); }}
  .toolbar label {{ font-size: 14px; display: flex; gap: 6px; align-items: center; }}
  .progress {{ font-size: 14px; opacity: .8; min-width: 110px; text-align: right; }}
  .hint {{ text-align: center; color: #555; font-size: 14px; margin: 14px 0 0; }}
  .cards {{ list-style: none; margin: 0; padding: 20px 24px 40px; display: grid; gap: 16px;
            grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); }}
  .card {{ position: relative; background: #fff; border: 2px solid #e5e7eb; border-radius: 10px;
           padding: 18px 18px 16px 70px; min-height: 150px; display: flex; flex-direction: column; }}
  .card.current {{ border-color: #2563eb; box-shadow: 0 0 0 3px rgba(37,99,235,.2); }}
  .qnum {{ position: absolute; left: 16px; top: 16px; width: 40px; height: 40px; border-radius: 50%;
           background: #1f2937; color: #fff; font-weight: bold; font-size: 20px;
           display: flex; align-items: center; justify-content: center; }}
  .qtext {{ font-size: 26px; line-height: 1.3; flex: 1; }}
  .ans {{ margin-top: 12px; font-size: 26px; visibility: hidden; }}
  .ans-label {{ font-size: 14px; text-transform: uppercase; letter-spacing: .05em; color: #555; margin-right: 10px; }}
  .ans-value {{ font-weight: bold; color: #15803d; }}
  .card.shown .ans {{ visibility: visible; }}
  .reveal {{ align-self: flex-start; margin-top: 10px; font: inherit; font-size: 14px; padding: 6px 12px;
             border: 1px solid #d1d5db; border-radius: 6px; background: #f9fafb; cursor: pointer; }}

  /* ---------- A4 question paper ---------- */
  @page {{ size: A4; margin: 15mm 15mm 18mm; }}
  @page {{ @bottom-center {{ content: "Page " counter(page); font: 9pt Arial, sans-serif; }} }}
  @media print {{
    body {{ background: #fff; font-size: 11pt; }}
    .screen-only {{ display: none !important; }}
    .print-only {{ display: block; padding: 0 0.5mm; }}
    body:not(.with-answers) .answer-sheet {{ display: none; }}
  }}
  .paper-head {{ border-bottom: 2px solid #000; padding-bottom: 4mm; margin-bottom: 4mm; }}
  .paper-head h1 {{ font-size: 18pt; margin: 0 0 1mm; }}
  .paper-head .sub {{ font-size: 11pt; margin: 0; }}
  .fields {{ display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 6mm; margin: 5mm 0 0; }}
  .fields div {{ border-bottom: 1px solid #000; padding-bottom: 1mm; font-size: 10pt; }}
  .instr {{ border: 1px solid #000; padding: 3mm 4mm; margin-bottom: 6mm; font-size: 10pt; }}
  .instr h2 {{ font-size: 10.5pt; margin: 0 0 1mm; }}
  .instr ul {{ margin: 0 0 2mm; padding-left: 5mm; }}
  .instr ul:last-child {{ margin-bottom: 0; }}
  .paper-qs {{ columns: 2; column-gap: 10mm; }}
  .pq {{ display: flex; gap: 3mm; break-inside: avoid; margin-bottom: 6mm; }}
  .pq-num {{ font-weight: bold; min-width: 7mm; border: 1px solid #000; height: 7mm;
             display: flex; align-items: center; justify-content: center; font-size: 10pt; }}
  .pq-body {{ flex: 1; }}
  .pq-text {{ margin: 1mm 0 0; font-size: 12pt; }}
  .pq-working {{ height: 18mm; }}
  .pq-answer {{ display: flex; align-items: flex-end; gap: 2mm; }}
  .dots {{ flex: 1; border-bottom: 1.5px dotted #000; height: 5mm; margin-left: 20mm; }}
  .pq-mark {{ font-weight: bold; font-size: 10pt; }}
  .pq-total {{ text-align: right; font-weight: bold; font-size: 9pt; margin: 2mm 0 0;
               border-bottom: 1px solid #000; padding-bottom: 2mm; }}
  .end {{ text-align: center; font-weight: bold; margin-top: 4mm; letter-spacing: .1em; }}
  .answer-sheet {{ break-before: page; }}
  .answer-sheet h2 {{ font-size: 14pt; margin: 0 0 4mm; }}
  .answer-sheet table {{ border-collapse: collapse; width: 100%; font-size: 11pt; }}
  .answer-sheet th, .answer-sheet td {{ border: 1px solid #000; padding: 1.5mm 3mm; text-align: left; }}
  .answer-sheet th {{ background: #eee; }}
</style>
</head>
<body>

<!-- Classroom display -->
<div class="screen-only">
  <div class="toolbar">
    <h1>{esc(title)}</h1>
    <span class="progress" id="progress"></span>
    <button type="button" id="prev">&#9664; Hide last</button>
    <button type="button" id="next" class="primary">Reveal next &#9654;</button>
    <button type="button" id="all">Show all</button>
    <button type="button" id="none">Hide all</button>
    <label><input type="checkbox" id="withAnswers"> Print answer sheet</label>
    <button type="button" id="print">Print (A4)</button>
  </div>
  <p class="hint">Click a question to show its answer. Press Space or &rarr; to reveal the next answer, &larr; to hide it again.</p>
  <ol class="cards" id="cards">
    {"".join(cards)}
  </ol>
</div>

<!-- A4 question paper -->
<div class="print-only">
  <div class="paper-head">
    <h1>{esc(title)}</h1>
    <p class="sub">{esc(subtitle)}</p>
    <div class="fields"><div>Name:</div><div>Class:</div><div>Date:</div></div>
  </div>
  <div class="instr">
    <h2>Instructions</h2>
    <ul>
      <li>Use black ink or ball-point pen.</li>
      <li>Answer <b>all</b> questions.</li>
      <li>Answer the questions in the spaces provided &ndash; there may be more space than you need.</li>
      <li>Calculators must <b>not</b> be used.</li>
      <li>You must show all your working out.</li>
    </ul>
    <h2>Information</h2>
    <ul>
      <li>The total mark for this paper is {total}.</li>
      <li>The marks for <b>each</b> question are shown in brackets.</li>
    </ul>
  </div>
  <div class="paper-qs">
    {"".join(paper_qs)}
  </div>
  <p class="end">TOTAL FOR PAPER IS {total} {_mark_word(total).upper()}<br>END OF QUESTIONS</p>

  <div class="answer-sheet">
    <h2>{esc(title)} &ndash; Answers</h2>
    <p class="sub">{esc(subtitle)} &middot; Generated {today}</p>
    <table>
      <thead><tr><th>Question</th><th>Answer</th><th>Mark</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
</div>

<script>
(function () {{
  var cards = Array.prototype.slice.call(document.querySelectorAll(".card"));
  var progress = document.getElementById("progress");

  function shownCount() {{
    return cards.filter(function (c) {{ return c.classList.contains("shown"); }}).length;
  }}
  function update(focus) {{
    cards.forEach(function (c) {{
      c.classList.remove("current");
      c.querySelector(".reveal").textContent = c.classList.contains("shown") ? "Hide answer" : "Show answer";
    }});
    if (focus) {{
      focus.classList.add("current");
      focus.scrollIntoView({{ block: "nearest", behavior: "smooth" }});
    }}
    progress.textContent = shownCount() + " of " + cards.length + " revealed";
  }}
  function toggle(card) {{
    card.classList.toggle("shown");
    update(card.classList.contains("shown") ? card : null);
  }}
  function next() {{
    var c = cards.find(function (c) {{ return !c.classList.contains("shown"); }});
    if (c) {{ c.classList.add("shown"); update(c); }}
  }}
  function prev() {{
    var shown = cards.filter(function (c) {{ return c.classList.contains("shown"); }});
    var c = shown[shown.length - 1];
    if (c) {{ c.classList.remove("shown"); update(shown[shown.length - 2] || null); }}
  }}
  function setAll(on) {{
    cards.forEach(function (c) {{ c.classList.toggle("shown", on); }});
    update(null);
  }}

  cards.forEach(function (c) {{ c.addEventListener("click", function () {{ toggle(c); }}); }});
  document.getElementById("next").onclick = next;
  document.getElementById("prev").onclick = prev;
  document.getElementById("all").onclick = function () {{ setAll(true); }};
  document.getElementById("none").onclick = function () {{ setAll(false); }};
  document.getElementById("print").onclick = function () {{ window.print(); }};
  var withAnswers = document.getElementById("withAnswers");
  withAnswers.onchange = function () {{ document.body.classList.toggle("with-answers", withAnswers.checked); }};

  document.addEventListener("keydown", function (e) {{
    if (e.target.tagName === "INPUT") return;
    if (e.key === " " || e.key === "ArrowRight") {{ e.preventDefault(); next(); }}
    else if (e.key === "ArrowLeft" || e.key === "Backspace") {{ e.preventDefault(); prev(); }}
  }});
  update(null);
}})();
</script>
</body>
</html>
"""
