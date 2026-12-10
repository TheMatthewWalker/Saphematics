# Saphematics
Automated software for generating maths questions.

## Usage

```
python3 program.py
```

Pick a question type, difficulty and number of questions, then choose:

Question types: addition (with/without carrying), subtraction (with/without borrowing),
multiplication (with/without carrying) and division (with/without remainders).
Difficulty sets the size of the numbers: Bronze 1–9, Silver 10–99, Gold 100–999.
For division, the divisor and the answer are in that range (each question is the reverse
of a multiplication at that level). Remainder answers are written like `12 r 3`.


1. **Answer them here** – a quick quiz in the terminal.
2. **Make a worksheet** – saves an HTML file in `worksheets/` and opens it in your browser.
   - **On screen** (classroom display): all questions are shown. Reveal answers one at a time
     with *Reveal next*, Space or →; ← hides the last one. Click any question to show or hide its answer.
   - **Print (A4)**: prints an exam-style question paper with name/class/date lines, instructions,
     answer lines and marks. Tick *Print answer sheet* to add a teacher answer page at the end.
