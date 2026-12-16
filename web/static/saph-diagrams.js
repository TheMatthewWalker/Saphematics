/*
 * Saphematics lesson-mode diagrams.
 *
 * Draws a diagram that the Python engine described (Diagram.to_json()) with
 * JSXGraph, and lets the teacher:
 *   - reveal the answers one at a time (each side, angle, branch, cell...),
 *   - click a side or an angle to highlight it,
 *   - turn the figure (buttons or drag) when the scene allows it.
 *
 * Label placement mirrors src/saphematics_engine/diagrams/svg.py, so the board
 * and the printed worksheet look the same.
 *
 *   const player = SaphDiagrams.create(element, diagramJson, {
 *     theme: "board" | "paper",
 *     charts: { question: [svg|null, ...], answers: [svg|null, ...] },
 *     onChange: (player) => {},
 *   });
 *   player.next(); player.back(); player.toggle(partId); player.revealAll();
 *   player.hideAll(); player.turn(15); player.resetTurn(); player.destroy();
 *
 * Needs JXG (jsxgraphcore.js) on the page.
 */
(function (global) {
  "use strict";

  const THEMES = {
    paper: {
      ink: "#1d2433", faint: "#cfc8b8", accent: "#c2412d", answer: "#1f6f8b",
      shape: "#1f6f8b", image: "#c2412d", font: "Atkinson Hyperlegible, Helvetica, Arial, sans-serif",
    },
    board: {
      ink: "#f4f1e8", faint: "rgba(244,241,232,0.16)", accent: "#f2c14e", answer: "#8fd3f4",
      shape: "#8fd3f4", image: "#f2c14e", font: "Atkinson Hyperlegible, Helvetica, Arial, sans-serif",
    },
  };
  const FIGURE_SIZE = 320; // px, longest side, as in style.py
  const GRID_UNIT = 26;
  const FONT = 15;
  const reduceMotion = () => global.matchMedia && global.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function create(root, diagram, options) {
    options = options || {};
    const theme = THEMES[options.theme || "board"];
    const parts = diagram.parts || [];
    const revealed = new Set();
    const order = []; // reveal history, for back()
    const scenes = [];
    let turnDeg = 0;

    root.classList.add("saph-diagram", "saph-" + (options.theme || "board"));
    root.innerHTML = "";

    function partById(id) { return parts.find((p) => p.id === id); }

    function labelFor(label, part) {
      if (!part) return { text: label || "", answer: false };
      const p = partById(part);
      if (revealed.has(part)) return { text: p.answer, answer: true };
      return { text: label || p.label, answer: false };
    }

    diagram.scenes.forEach((scene, i) => {
      const box = document.createElement("div");
      box.className = "saph-scene saph-" + scene.kind;
      root.appendChild(box);
      const entry = { scene, box, index: i, update: () => {} };
      if (scene.kind === "figure") buildFigure(entry);
      else if (scene.kind === "table") buildTable(entry);
      else buildChart(entry);
      scenes.push(entry);
    });

    // ------------------------------------------------------------------
    // Figures (JSXGraph)
    // ------------------------------------------------------------------
    function buildFigure(entry) {
      const scene = entry.scene;
      const els = scene.elements;
      const pts = {};
      els.forEach((e) => { if (e.type === "point") pts[e.id] = e; });
      const named = Object.values(pts).filter((p) => !p.part);
      const ref = named.length ? named : Object.values(pts);
      const cx = ref.reduce((s, p) => s + p.x, 0) / (ref.length || 1);
      const cy = ref.reduce((s, p) => s + p.y, 0) / (ref.length || 1);

      // Bounding box in maths units, and pixels per unit.
      let x0, x1, y0, y1, k;
      if (scene.grid) {
        const g = scene.grid;
        [x0, x1, y0, y1] = [g.xmin, g.xmax, g.ymin, g.ymax];
        k = GRID_UNIT;
      } else {
        const xs = [], ys = [];
        Object.values(pts).forEach((p) => { xs.push(p.x); ys.push(p.y); });
        els.filter((e) => e.type === "circle").forEach((c) => {
          const o = pts[c.centre];
          xs.push(o.x - c.radius, o.x + c.radius); ys.push(o.y - c.radius, o.y + c.radius);
        });
        [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
        k = (FIGURE_SIZE * (scene.size || 1)) / Math.max(x1 - x0, y1 - y0, 1e-9);
        if (scene.rotatable) { // room to turn: a circle round the centre
          let r = 0;
          xs.forEach((x, i) => { r = Math.max(r, Math.hypot(x - cx, ys[i] - cy)); });
          [x0, x1, y0, y1] = [cx - r, cx + r, cy - r, cy + r];
          k = (FIGURE_SIZE * (scene.size || 1)) / (2 * r);
        }
      }
      const pad = (scene.grid ? 34 : 46) / k;
      const div = document.createElement("div");
      div.className = "saph-board";
      const avail = Math.max(240, Math.min(root.clientWidth || 560, 640));
      let widthPx = (x1 - x0) * k + 2 * pad * k;
      let heightPx = (y1 - y0) * k + 2 * pad * k;
      const shrink = Math.min(1, avail / widthPx);
      widthPx *= shrink; heightPx *= shrink;
      div.style.width = widthPx + "px";
      div.style.height = heightPx + "px";
      div.id = "saph-board-" + Math.random().toString(36).slice(2);
      entry.box.appendChild(div);
      const board = JXG.JSXGraph.initBoard(div.id, {
        boundingbox: [x0 - pad, y1 + pad, x1 + pad, y0 - pad],
        keepaspectratio: true, axis: false, grid: false, showCopyright: false, showNavigation: false,
        pan: { enabled: false }, zoom: { enabled: false, wheel: false }, registerEvents: true,
        defaultAxes: {},
      });
      entry.board = board;
      const px = () => 1 / board.unitX; // one screen pixel in maths units
      const fixed = { fixed: true, highlight: false, withLabel: false };

      const rot = (p) => {
        if (!scene.rotatable || !turnDeg) return [p.x, p.y];
        const t = (turnDeg * Math.PI) / 180, c = Math.cos(t), s = Math.sin(t);
        const dx = p.x - cx, dy = p.y - cy;
        return [cx + dx * c - dy * s, cy + dx * s + dy * c];
      };
      const P = (id) => rot(pts[id]);
      const visibleFor = (part) => !part || revealed.has(part);

      const text = (xy, content, opts) => board.create("text", [() => xy()[0], () => xy()[1], content], Object.assign({
        anchorX: "middle", anchorY: "middle", fontSize: FONT, fixed: true, highlight: false,
        cssStyle: "font-family:" + theme.font + ";user-select:none;", display: "internal",
      }, opts || {}));

      // Grid and axes
      if (scene.grid) {
        const g = scene.grid;
        for (let x = g.xmin; x <= g.xmax; x++) board.create("segment", [[x, g.ymin], [x, g.ymax]], Object.assign({ strokeColor: theme.faint, strokeWidth: 1 }, fixed));
        for (let y = g.ymin; y <= g.ymax; y++) board.create("segment", [[g.xmin, y], [g.xmax, y]], Object.assign({ strokeColor: theme.faint, strokeWidth: 1 }, fixed));
        if (g.axes) {
          const small = { fontSize: 11, strokeColor: theme.ink };
          if (g.ymin <= 0 && 0 <= g.ymax) {
            board.create("segment", [[g.xmin, 0], [g.xmax, 0]], Object.assign({ strokeColor: theme.ink, strokeWidth: 1.4 }, fixed));
            text(() => [g.xmax + 8 * px(), 0], "x", { anchorX: "left", strokeColor: theme.ink, cssStyle: "font-style:italic" });
            for (let x = g.xmin; x <= g.xmax; x++) if (x && x % g.step === 0) text(() => [x, -11 * px()], String(x).replace("-", "−"), small);
          }
          if (g.xmin <= 0 && 0 <= g.xmax) {
            board.create("segment", [[0, g.ymin], [0, g.ymax]], Object.assign({ strokeColor: theme.ink, strokeWidth: 1.4 }, fixed));
            text(() => [0, g.ymax + 10 * px()], "y", { strokeColor: theme.ink, cssStyle: "font-style:italic" });
            for (let y = g.ymin; y <= g.ymax; y++) if (y && y % g.step === 0) text(() => [-6 * px(), y], String(y).replace("-", "−"), Object.assign({ anchorX: "right" }, small));
          }
        }
      }

      // Several elements can sit under the pointer: labels win over angles,
      // angles over sides, so a click does what the teacher aimed at.
      const want = (rank, action) => {
        if (!entry.pending || rank > entry.pendingRank) { entry.pending = action; entry.pendingRank = rank; }
      };
      function onSelect(el, apply, rank) {
        let on = false;
        el.on("down", () => want(rank, () => { on = !on; apply(on); }));
      }

      // Polygons
      els.filter((e) => e.type === "polygon").forEach((poly) => {
        const fill = { shape: theme.shape, image: theme.image, none: "none" }[poly.fill];
        const colour = poly.part ? theme.answer : theme.ink;
        const curve = board.create("curve", [[], []], {
          strokeColor: colour, strokeWidth: 1.8, fillColor: fill, fillOpacity: fill === "none" ? 0 : 0.16, highlight: false, fixed: true,
          visible: () => visibleFor(poly.part),
        });
        curve.updateDataArray = function () {
          const xy = poly.points.map(P).concat([P(poly.points[0])]);
          this.dataX = xy.map((q) => q[0]); this.dataY = xy.map((q) => q[1]);
        };
        if (poly.label) {
          text(() => {
            const xy = poly.points.map(P);
            return [xy.reduce((s, q) => s + q[0], 0) / xy.length, xy.reduce((s, q) => s + q[1], 0) / xy.length];
          }, poly.label, { strokeColor: colour, cssStyle: "font-weight:bold", visible: () => visibleFor(poly.part) });
        }
      });

      // Circles
      els.filter((e) => e.type === "circle").forEach((c) => {
        const curve = board.create("curve", [[], []], { strokeColor: theme.ink, strokeWidth: 1.8, highlight: false, fixed: true });
        curve.updateDataArray = function () {
          const [ox, oy] = P(c.centre);
          const n = 120;
          this.dataX = []; this.dataY = [];
          for (let i = 0; i <= n; i++) { const t = (2 * Math.PI * i) / n; this.dataX.push(ox + c.radius * Math.cos(t)); this.dataY.push(oy + c.radius * Math.sin(t)); }
        };
      });

      // Curves (graphs)
      els.filter((e) => e.type === "curve").forEach((cv) => {
        board.create("curve", [cv.points.map((q) => q[0]), cv.points.map((q) => q[1])], {
          strokeColor: cv.part ? theme.answer : theme.ink, strokeWidth: 2.2, highlight: false, fixed: true, visible: () => visibleFor(cv.part),
        });
      });

      // Segments
      els.filter((e) => e.type === "segment").forEach((s) => {
        const colour = { faint: theme.faint, answer: theme.answer }[s.style] || theme.ink;
        const width = s.style === "faint" || s.style === "north" ? 1.2 : 1.8;
        const line = board.create("curve", [[], []], {
          strokeColor: colour, strokeWidth: width, dash: s.dashed ? 2 : 0, highlight: false, fixed: true,
          visible: () => s.style !== "answer" || visibleFor(s.part),
        });
        line.updateDataArray = function () {
          const a = P(s.a), b = P(s.b);
          const n = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
          const u = [(b[0] - a[0]) / n, (b[1] - a[1]) / n];
          const X = [a[0], b[0]], Y = [a[1], b[1]];
          const add = (pts2) => { X.push(NaN); Y.push(NaN); pts2.forEach((q) => { X.push(q[0]); Y.push(q[1]); }); };
          const m = [a[0] + (b[0] - a[0]) * s.mark_at, a[1] + (b[1] - a[1]) * s.mark_at];
          const p1 = px();
          for (let i = 0; i < s.ticks; i++) {
            const off = (i - (s.ticks - 1) / 2) * 5 * p1, t = [m[0] + u[0] * off, m[1] + u[1] * off];
            add([[t[0] - 6 * p1 * u[1], t[1] + 6 * p1 * u[0]], [t[0] + 6 * p1 * u[1], t[1] - 6 * p1 * u[0]]]);
          }
          for (let i = 0; i < s.arrows; i++) {
            const off = ((i - (s.arrows - 1) / 2) * 7 + 4) * p1, t = [m[0] + u[0] * off, m[1] + u[1] * off];
            add([[t[0] - 7 * p1 * u[0] - 5 * p1 * u[1], t[1] - 7 * p1 * u[1] + 5 * p1 * u[0]], t, [t[0] - 7 * p1 * u[0] + 5 * p1 * u[1], t[1] - 7 * p1 * u[1] - 5 * p1 * u[0]]]);
          }
          if (s.style === "north") add([[b[0] - 7 * p1 * u[0] - 4 * p1 * u[1], b[1] - 7 * p1 * u[1] + 4 * p1 * u[0]], b, [b[0] - 7 * p1 * u[0] + 4 * p1 * u[1], b[1] - 7 * p1 * u[1] - 4 * p1 * u[0]]]);
          this.dataX = X; this.dataY = Y;
        };
        if (s.style === "north") text(() => { const b = P(s.b); return [b[0], b[1] + 10 * px()]; }, "N", { strokeColor: theme.ink, cssStyle: "font-weight:bold", fontSize: 13 });
        if (s.style !== "faint" && s.style !== "north") {
          onSelect(line, (on) => line.setAttribute({ strokeColor: on ? theme.accent : colour, strokeWidth: on ? 4 : width }), 1);
        }
        const content = () => labelFor(s.label, s.part).text;
        if (s.label || s.part) {
          const t = text(() => {
            const a = P(s.a), b = P(s.b), c = rot({ x: cx, y: cy });
            const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
            const n = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
            const nx = -(b[1] - a[1]) / n, ny = (b[0] - a[0]) / n;
            let side = s.label_side;
            if (!side) side = (m[0] - c[0]) * nx + (m[1] - c[1]) * ny >= 0 ? 1 : -1;
            const gap = (14 + 4 * content().length * Math.abs((b[1] - a[1]) / n)) * px();
            return [m[0] + side * nx * gap, m[1] + side * ny * gap];
          }, content, { strokeColor: () => (labelFor(s.label, s.part).answer ? theme.answer : theme.ink) });
          if (s.part) t.on("down", () => want(3, () => toggle(s.part)));
        }
      });

      // Angles
      els.filter((e) => e.type === "angle").forEach((a) => {
        const geom = () => {
          const v = P(a.vertex), p = P(a.a), q = P(a.c);
          const t1 = Math.atan2(p[1] - v[1], p[0] - v[0]);
          const t2 = Math.atan2(q[1] - v[1], q[0] - v[0]);
          let sweep = (t2 - t1) % (2 * Math.PI); if (sweep < 0) sweep += 2 * Math.PI;
          const deg = (sweep * 180) / Math.PI;
          const r = a.right ? 11 : deg >= 40 ? 22 : Math.min((22 * 40) / Math.max(deg, 1), 2.4 * 22);
          return { v, t1, sweep, r };
        };
        const sector = board.create("curve", [[], []], { strokeColor: "none", fillColor: theme.accent, fillOpacity: 0, highlight: false, fixed: true });
        const arc = board.create("curve", [[], []], { strokeColor: theme.ink, strokeWidth: 1.4, highlight: false, fixed: true });
        const fillPath = function (closed) {
          return function () {
            const { v, t1, sweep, r } = geom(), rr = r * px();
            const X = [], Y = [];
            if (a.right) {
              const u1 = [Math.cos(t1), Math.sin(t1)], u2 = [Math.cos(t1 + sweep), Math.sin(t1 + sweep)];
              [[u1[0], u1[1]], [u1[0] + u2[0], u1[1] + u2[1]], [u2[0], u2[1]]].forEach((q) => { X.push(v[0] + rr * q[0]); Y.push(v[1] + rr * q[1]); });
            } else {
              const steps = Math.max(Math.floor((sweep * 180) / Math.PI / 4), 2);
              for (let i = 0; i <= steps; i++) { const t = t1 + (sweep * i) / steps; X.push(v[0] + rr * Math.cos(t)); Y.push(v[1] + rr * Math.sin(t)); }
            }
            if (closed) { X.unshift(v[0]); Y.unshift(v[1]); X.push(v[0]); Y.push(v[1]); }
            this.dataX = X; this.dataY = Y;
          };
        };
        sector.updateDataArray = fillPath(true);
        arc.updateDataArray = fillPath(false);
        const mark = (on) => { sector.setAttribute({ fillOpacity: on ? 0.35 : 0 }); arc.setAttribute({ strokeColor: on ? theme.accent : theme.ink, strokeWidth: on ? 2.6 : 1.4 }); };
        onSelect(arc, mark, 2);
        onSelect(sector, mark, 2);
        const content = () => labelFor(a.label, a.part).text;
        if (a.label || a.part) {
          const t = text(() => {
            const { v, t1, sweep, r } = geom();
            const rl = (a.right ? 2.2 * r : r + 9 + 3.5 * content().length) * px();
            const tm = t1 + sweep / 2;
            return [v[0] + rl * Math.cos(tm), v[1] + rl * Math.sin(tm)];
          }, content, { strokeColor: () => (labelFor(a.label, a.part).answer ? theme.answer : theme.ink) });
          if (a.part) t.on("down", () => want(3, () => toggle(a.part)));
        }
      });

      // Points: dots and names
      Object.values(pts).forEach((p) => {
        const colour = p.part ? theme.answer : theme.ink;
        if (p.dot || p.part) {
          board.create("point", [() => P(p.id)[0], () => P(p.id)[1]], {
            fixed: true, highlight: false, withLabel: false, size: 3, strokeColor: colour, fillColor: colour, name: "",
            visible: () => visibleFor(p.part),
          });
        }
        if (!p.label) return;
        text(() => {
          const xy = P(p.id), c = rot({ x: cx, y: cy });
          let dx = xy[0] - c[0], dy = xy[1] - c[1], n = Math.hypot(dx, dy);
          if (n < 1e-6 || scene.grid) { dx = 1; dy = 1; n = Math.SQRT2; }
          let gap = 13 + 3 * p.label.length;
          const mark = els.find((e) => e.type === "angle" && e.vertex === p.id);
          if (mark) {
            const v = xy, a = P(mark.a), q = P(mark.c);
            const t1 = Math.atan2(a[1] - v[1], a[0] - v[0]);
            let sweep = (Math.atan2(q[1] - v[1], q[0] - v[0]) - t1) % (2 * Math.PI); if (sweep < 0) sweep += 2 * Math.PI;
            const tm = t1 + sweep / 2 + Math.PI;
            dx = Math.cos(tm); dy = Math.sin(tm); n = 1; gap = 15 + 3 * p.label.length;
          }
          return [xy[0] + (dx / n) * gap * px(), xy[1] + (dy / n) * gap * px()];
        }, p.label, { strokeColor: colour, fontSize: 14, cssStyle: p.part ? "" : "font-weight:bold", visible: () => visibleFor(p.part) });
      });

      // Free text (Venn regions, tree outcomes)
      els.filter((e) => e.type === "text").forEach((t) => {
        const el = text(() => rot(t), () => labelFor(t.text, t.part).text, {
          fontSize: t.size === "small" ? 12 : FONT, strokeColor: () => (labelFor(t.text, t.part).answer ? theme.answer : theme.ink),
        });
        if (t.part) el.on("down", () => want(3, () => toggle(t.part)));
      });

      // Turn by dragging; a click without a drag selects / reveals.
      if (scene.rotatable) div.classList.add("saph-turnable");
      let drag = null;
      div.addEventListener("pointerdown", (ev) => {
        const r = div.getBoundingClientRect();
        const sc = new JXG.Coords(JXG.COORDS_BY_USER, [cx, cy], board).scrCoords;
        drag = { x: ev.clientX, y: ev.clientY, c: [r.left + sc[1], r.top + sc[2]], start: turnDeg, moved: false };
      });
      global.addEventListener("pointermove", (ev) => {
        if (!drag || !scene.rotatable) return;
        if (!drag.moved && Math.hypot(ev.clientX - drag.x, ev.clientY - drag.y) < 5) return;
        drag.moved = true;
        const a0 = Math.atan2(-(drag.y - drag.c[1]), drag.x - drag.c[0]);
        const a1 = Math.atan2(-(ev.clientY - drag.c[1]), ev.clientX - drag.c[0]);
        setTurn(drag.start + ((a1 - a0) * 180) / Math.PI);
      });
      global.addEventListener("pointerup", () => {
        if (drag && !drag.moved && entry.pending) entry.pending();
        entry.pending = null;
        entry.pendingRank = 0;
        drag = null;
      });
      entry.update = () => board.update();
      board.update();
    }

    // ------------------------------------------------------------------
    // Tables and charts
    // ------------------------------------------------------------------
    function buildTable(entry) {
      const table = entry.scene.elements.find((e) => e.type === "table");
      const el = document.createElement("table");
      el.className = "saph-table";
      entry.box.appendChild(el);
      entry.update = () => {
        el.innerHTML = "";
        table.rows.forEach((row, ri) => {
          const tr = el.insertRow();
          row.forEach((cell, ci) => {
            const head = ri === 0 || (table.header_column && ci === 0);
            const td = document.createElement(head ? "th" : "td");
            if (cell.startsWith("@")) {
              const id = cell.slice(1), shown = labelFor("", id);
              td.textContent = shown.text;
              td.className = "saph-cell" + (shown.answer ? " saph-revealed" : "");
              td.tabIndex = 0;
              td.onclick = () => toggle(id);
            } else td.textContent = cell;
            tr.appendChild(td);
          });
        });
      };
    }

    function chartParts(scene) {
      const labels = (scene.chart && scene.chart.angle_labels) || [];
      return labels.filter((l) => l && l.startsWith("@")).map((l) => l.slice(1));
    }

    function buildChart(entry) {
      const charts = options.charts || {};
      entry.update = () => {
        const own = chartParts(entry.scene);
        const done = own.length ? own.every((id) => revealed.has(id)) : revealed.size === parts.length && parts.length > 0;
        const svg = (done ? charts.answers : charts.question || charts.answers || [])[entry.index] || (charts.answers || [])[entry.index];
        entry.box.innerHTML = svg || "";
      };
    }

    // ------------------------------------------------------------------
    // State
    // ------------------------------------------------------------------
    function sceneParts(scene) {
      const ids = new Set();
      scene.elements.forEach((e) => {
        if (e.part) ids.add(e.part);
        if (e.type === "table") e.rows.forEach((r) => r.forEach((c) => { if (c.startsWith("@")) ids.add(c.slice(1)); }));
      });
      chartParts(scene).forEach((id) => ids.add(id));
      return ids;
    }

    function refresh() {
      scenes.forEach((s) => {
        if (s.scene.answer_only) {
          const own = [...sceneParts(s.scene)];
          const show = s.scene.kind === "chart" ? own.length > 0 && own.every((id) => revealed.has(id)) : own.some((id) => revealed.has(id));
          s.box.hidden = !show;
        }
        s.update();
      });
      if (options.onChange) options.onChange(api);
    }

    function toggle(id) {
      if (revealed.has(id)) { revealed.delete(id); order.splice(order.indexOf(id), 1); }
      else { revealed.add(id); order.push(id); }
      refresh();
    }

    function setTurn(deg) {
      turnDeg = deg;
      scenes.forEach((s) => { if (s.board && s.scene.rotatable) s.board.update(); });
    }

    function animateTurn(target) {
      if (reduceMotion()) return setTurn(target);
      const from = turnDeg, t0 = performance.now(), ms = 280;
      const step = (now) => {
        const f = Math.min(1, (now - t0) / ms), e = 1 - Math.pow(1 - f, 3);
        setTurn(from + (target - from) * e);
        if (f < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }

    const api = {
      parts,
      get revealed() { return new Set(revealed); },
      get turnable() { return diagram.scenes.some((s) => s.rotatable); },
      next() { const p = parts.find((q) => !revealed.has(q.id)); if (p) toggle(p.id); return p; },
      back() { const id = order[order.length - 1]; if (id) toggle(id); },
      toggle,
      revealAll() { parts.forEach((p) => { if (!revealed.has(p.id)) { revealed.add(p.id); order.push(p.id); } }); refresh(); },
      hideAll() { revealed.clear(); order.length = 0; refresh(); },
      turn(deg) { animateTurn(turnDeg + deg); },
      resetTurn() { animateTurn(0); },
      destroy() { scenes.forEach((s) => s.board && JXG.JSXGraph.freeBoard(s.board)); root.innerHTML = ""; },
    };
    refresh();
    return api;
  }

  global.SaphDiagrams = { create, THEMES };
})(window);
