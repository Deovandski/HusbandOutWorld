// Stroke practice (reusable component): writing practice for a script drawn as lines across a dot grid, like
// hiragana and katakana drills. Pick a character (or a word), draw it with a finger, a pen or the mouse, and it is
// rated out of 100 on its shape, stroke order and direction, pen lifts, and the markers (circles) that go after the
// character. Made for Vraki Writing Practice (#151); the drawing surface follows Deovandski/Deovandski's
// DrawingPad.astro (Pointer Events, pen and touch).
//
// Usage: <StrokePractice> (src/components/StrokePractice.astro) writes
//   <div class="stroke-practice" data-stroke-practice data-save="hoow-vraki-writing" data-font="Vraki">
//     … a picker (<select class="stroke-practice__pick">, option values are the text to write), Trace / From memory,
//       the canvas, Undo / Clear / Show me / Check, the result …
//     <div class="stroke-practice__strings" hidden><span data-k="check">Check</span>…</div>   (every word it shows)
//     <script type="application/json" class="stroke-practice__data">{"grid": …, "glyphs": {"A": …}}</script>
//   </div>
// and the page loads this script and site/css/stroke-practice.css. Several on one page work.
//
// The data (content/vraki-strokes.json): for each character its width `w` (font units, 1000 per em), its `lines`
// (in drawing order, points on the 3 x 3 dot grid: x = column, y = row; a line may pass a point twice), its
// `circles` (markers drawn after the character is finished; upper case only, lower case uses the upper-case lines
// without them), `dots` (taps) and `digit` (circles only). The guide is the typeface itself (data-font), drawn
// unaltered in the canvas, so what you trace is the real letter.
// Rating: shape (how much of the letter your line covers, and how much of your line is on it), stroke order and
// direction (left to right, the dots in order where a letter's line never doubles back), one continuous line (pen
// lifts beyond the line's own breaks and the circles cost points), and circles (in the right places, after the
// character). A tip names the first thing to fix and a red ring marks where.
// Save: data-save keeps the best rating per character and the mode, in this browser only; never sent. It fires
// `fasttab:summary` ("{n} characters mastered", 80 or more) for a FastTab around it.
// Accessible: every control is a button, select or radio with a name; the canvas has a label; the rating is read out
// (aria-live). Reduced motion: "Show me" draws the whole path at once instead of animating it.
// Theme: --stroke-ink (#39c5bb), --stroke-guide, --stroke-grid, --stroke-bg, --stroke-good, --stroke-bad.
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  function clamp(v) { return Math.max(0, Math.min(1, v)); }
  function dist(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }
  function segDist(p, a, b) {
    var dx = b.x - a.x, dy = b.y - a.y, l = dx * dx + dy * dy;
    var t = l ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / l)) : 0;
    return Math.hypot(p.x - (a.x + t * dx), p.y - (a.y + t * dy));
  }
  function resample(pts, step) {
    if (!pts.length) return [];
    var out = [pts[0]];
    for (var i = 1; i < pts.length; i++) {
      var a = pts[i - 1], b = pts[i], d = dist(a, b), n = Math.floor(d / step);
      for (var k = 1; k <= n; k++) out.push({ x: a.x + (b.x - a.x) * k * step / d, y: a.y + (b.y - a.y) * k * step / d });
      if (d % step) out.push(b);
    }
    return out;
  }
  function pathLen(pts) { var l = 0; for (var i = 1; i < pts.length; i++) l += dist(pts[i - 1], pts[i]); return l; }
  function bbox(pts) {
    var b = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity };
    pts.forEach(function (p) { b.x0 = Math.min(b.x0, p.x); b.y0 = Math.min(b.y0, p.y); b.x1 = Math.max(b.x1, p.x); b.y1 = Math.max(b.y1, p.y); });
    b.diag = Math.hypot(b.x1 - b.x0, b.y1 - b.y0);
    b.cx = (b.x0 + b.x1) / 2; b.cy = (b.y0 + b.y1) / 2;
    return b;
  }

  Array.prototype.forEach.call(document.querySelectorAll('[data-stroke-practice]'), function (root) {
    var $ = function (s) { return root.querySelector(s); };
    var data = JSON.parse($('.stroke-practice__data').textContent);
    var G = data.grid, GL = data.glyphs;
    var KEY = root.getAttribute('data-save') || '';
    var FONT = root.getAttribute('data-font') || 'serif';
    var canvas = $('.stroke-practice__canvas'), ctx = canvas.getContext('2d');
    var pick = $('.stroke-practice__pick'), result = $('.stroke-practice__result');
    var scoreEl = $('.stroke-practice__score'), ratingEl = $('.stroke-practice__rating');
    var partsEl = $('.stroke-practice__parts'), tipEl = $('.stroke-practice__tip');
    var css = getComputedStyle(root);
    function color(name, fb) { return (css.getPropertyValue(name) || '').trim() || fb; }

    function msg(k, v) {
      var el = root.querySelector('.stroke-practice__strings [data-k="' + k + '"]');
      var s = el ? el.textContent : k;
      return s.replace(/\{(\w+)\}/g, function (m, n) { return v && n in v ? v[n] : m; });
    }
    function load() { if (!KEY) return {}; try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
    function store(s) { if (!KEY) return; try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* private mode */ } }
    function summary() {
      var b = load().best || {}, n = 0;
      Object.keys(b).forEach(function (k) { if (b[k] >= 80) n++; });
      root.dispatchEvent(new CustomEvent('fasttab:summary', { bubbles: true, detail: n ? msg('summary', { n: n }) : '' }));
    }

    // ---- the target: characters laid out left to right, in font units (y up)
    var X = function (gx) { return G.x0 + G.dx * gx; }, Y = function (gy) { return G.y0 - G.dy * gy; };
    var TOP = 820, BOTTOM = -300, PAD = 140;
    var target = null;
    function layout(text) {
      var ox = 0, chars = [], pieces = [], circles = [], dots = [], digitsOnly = true;
      text.split('').forEach(function (ch, ci) {
        var up = ch.toUpperCase(), g = GL[ch] || GL[up];
        if (!g) return;
        var upper = ch !== ch.toLowerCase() && /[A-Z]/.test(ch);
        if (!g.digit) digitsOnly = false;
        chars.push({ ch: ch, ox: ox, w: g.w, upper: upper });
        g.lines.forEach(function (ln) {
          var pts = ln.map(function (p) { return { x: ox + X(p[0]), y: Y(p[1]) }; });
          var last = pieces[pieces.length - 1];
          // a line that starts where the last one ended runs on (one continuous line across a word)
          if (last && dist(last.pts[last.pts.length - 1], pts[0]) < 8) { last.pts = last.pts.concat(pts.slice(1)); last.chars.push(ci); }
          else pieces.push({ pts: pts, chars: [ci] });
        });
        if (upper || g.digit) (g.circles || []).forEach(function (c) { circles.push({ x: ox + X(c[0]), y: Y(c[1]), ci: chars.length - 1 }); });
        (g.dots || []).forEach(function (d) { dots.push({ x: ox + X(d[0]), y: Y(d[1]) }); });
        ox += g.w;
      });
      // pen lifts the rules allow: one per piece, plus one after each upper-case letter that the line runs on from
      var breaks = 0;
      pieces.forEach(function (pc) {
        pc.strict = (function () {
          var seen = {};
          for (var i = 0; i < pc.pts.length; i++) { var k = Math.round(pc.pts[i].x / 20) + ',' + Math.round(pc.pts[i].y / 20); if (seen[k]) return false; seen[k] = 1; }
          return true;
        })();
        pc.chars.slice(0, -1).forEach(function (ci) { if (chars[ci].upper) breaks++; });
      });
      return { text: text, width: ox, chars: chars, pieces: pieces, circles: circles, dots: dots, digitsOnly: digitsOnly && chars.length > 0,
               lower: chars.every(function (c) { return !c.upper; }), allowed: pieces.length + breaks };
    }

    // ---- the canvas
    var strokes = [], drawing = null, scale = 1, checked = null, demo = 0;
    function size() {
      var w = canvas.parentElement.clientWidth || 320;
      var units = target.width + PAD * 2;
      scale = Math.min(w / units, 0.34);
      var cssW = Math.round(units * scale), cssH = Math.round((TOP - BOTTOM) * scale);
      var dpr = window.devicePixelRatio || 1;
      canvas.style.width = cssW + 'px';
      canvas.style.height = cssH + 'px';
      canvas.width = Math.round(cssW * dpr);
      canvas.height = Math.round(cssH * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      render();
    }
    function px(p) { return { x: (p.x + PAD) * scale, y: (TOP - p.y) * scale }; }
    function unit(e) {
      var r = canvas.getBoundingClientRect();
      return { x: (e.clientX - r.left) / scale - PAD, y: TOP - (e.clientY - r.top) / scale };
    }
    function line(pts, colour, width) {
      if (pts.length < 2) {
        if (pts.length === 1) { var q = px(pts[0]); ctx.fillStyle = colour; ctx.beginPath(); ctx.arc(q.x, q.y, width / 1.6, 0, 7); ctx.fill(); }
        return;
      }
      ctx.strokeStyle = colour; ctx.lineWidth = width; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      ctx.beginPath();
      pts.forEach(function (p, i) { var q = px(p); if (i) ctx.lineTo(q.x, q.y); else ctx.moveTo(q.x, q.y); });
      ctx.stroke();
    }
    function showGuide() { return root.querySelector('.stroke-practice__mode input:checked').value === 'trace' || checked; }
    function render(partial) {
      var w = canvas.width / (window.devicePixelRatio || 1), h = canvas.height / (window.devicePixelRatio || 1);
      ctx.clearRect(0, 0, w, h);
      ctx.fillStyle = color('--stroke-bg', '#0f1720');
      ctx.fillRect(0, 0, w, h);
      // the dot grid of every character
      ctx.fillStyle = color('--stroke-grid', 'rgba(255,255,255,.35)');
      target.chars.forEach(function (c) {
        for (var gx = 0; gx < 3; gx++) for (var gy = 0; gy < 3; gy++) {
          var q = px({ x: c.ox + X(gx), y: Y(gy) });
          ctx.beginPath(); ctx.arc(q.x, q.y, Math.max(2, 14 * scale), 0, 7); ctx.fill();
        }
      });
      if (showGuide()) {
        ctx.fillStyle = color('--stroke-guide', 'rgba(255,255,255,.18)');
        ctx.font = Math.round(1000 * scale) + 'px "' + FONT + '"';
        ctx.textBaseline = 'alphabetic';
        ctx.textAlign = 'left';
        if ('direction' in ctx) ctx.direction = 'ltr';  // Vraki runs left to right, even on a right-to-left page
        var x0 = px({ x: 0, y: 0 });
        ctx.fillText(target.text, x0.x, x0.y);
        // where to start, and which way
        var first = target.pieces[0] && target.pieces[0].pts;
        if (first && !checked) {
          var s = px(first[0]);
          ctx.fillStyle = color('--stroke-good', '#22c55e');
          ctx.beginPath(); ctx.arc(s.x, s.y, Math.max(4, 26 * scale), 0, 7); ctx.fill();
        }
      }
      if (partial) partial();
      var ink = color('--stroke-ink', '#39c5bb'), wid = Math.max(3, 30 * scale);
      strokes.forEach(function (st) { line(st, ink, wid); });
      if (drawing) line(drawing, ink, wid);
      if (checked && checked.mark) {
        var m = px(checked.mark);
        ctx.strokeStyle = color('--stroke-bad', '#ef4444'); ctx.lineWidth = Math.max(2, 14 * scale);
        ctx.beginPath(); ctx.arc(m.x, m.y, Math.max(10, 90 * scale), 0, 7); ctx.stroke();
      }
    }

    // ---- drawing
    canvas.addEventListener('pointerdown', function (e) {
      if (e.button !== undefined && e.button > 0) return;
      e.preventDefault();
      stopDemo();
      if (checked) { checked = null; result.hidden = true; }
      canvas.setPointerCapture(e.pointerId);
      drawing = [unit(e)];
      render();
    });
    canvas.addEventListener('pointermove', function (e) {
      if (!drawing) return;
      var p = unit(e), last = drawing[drawing.length - 1];
      if (dist(p, last) * scale >= 1.5) { drawing.push(p); render(); }
    });
    function lift() { if (drawing) { strokes.push(drawing); drawing = null; render(); } }
    canvas.addEventListener('pointerup', lift);
    canvas.addEventListener('pointercancel', lift);

    // ---- rating
    function classify(st) {
      var b = bbox(st), len = pathLen(st);
      if (b.diag < 55 && len < 90) return 'dot';
      if (b.diag > 60 && b.diag < 340 && dist(st[0], st[st.length - 1]) < Math.max(70, b.diag * 0.6) && len > b.diag * 1.8) return 'circle';
      return 'line';
    }
    // A hand drifts: line the drawing up with the target (a little scale and shift, never as far as another dot),
    // so the rating is about the shape, not a few millimetres. Digits are only about where the circle is, so not them.
    function fitted() {
      var T = target;
      if (T.digitsOnly || !strokes.length) return strokes;
      var all = [];
      strokes.forEach(function (st) { all = all.concat(st); });
      var ref = [];
      T.pieces.forEach(function (pc) { ref = ref.concat(pc.pts); });
      T.circles.forEach(function (c) { ref.push({ x: c.x - 76, y: c.y - 76 }, { x: c.x + 76, y: c.y + 76 }); });
      T.dots.forEach(function (d) { ref.push(d); });
      var u = bbox(all), r = bbox(ref);
      var lim = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
      var sx = u.x1 - u.x0 > 40 ? lim((r.x1 - r.x0) / (u.x1 - u.x0), 0.85, 1.18) : 1;
      var sy = u.y1 - u.y0 > 40 ? lim((r.y1 - r.y0) / (u.y1 - u.y0), 0.85, 1.18) : 1;
      var dx = lim(r.cx - u.cx * sx, -120 - u.cx * (sx - 1), 120 - u.cx * (sx - 1));
      var dy = lim(r.cy - u.cy * sy, -120 - u.cy * (sy - 1), 120 - u.cy * (sy - 1));
      return strokes.map(function (st) { return st.map(function (p) { return { x: p.x * sx + dx, y: p.y * sy + dy }; }); });
    }
    function rate() {
      var T = target, tol = 72;
      var strokes = fitted();
      var kinds = strokes.map(classify);
      if (T.digitsOnly) kinds = kinds.map(function (k, i) { return pathLen(strokes[i]) > 40 ? 'circle' : 'dot'; });
      var main = [], mainIdx = [];
      strokes.forEach(function (st, i) {
        if (kinds[i] === 'line') {
          resample(st, 14).forEach(function (p) { main.push(p); mainIdx.push(i); });
        }
      });
      var ref = [];
      T.pieces.forEach(function (pc) { ref = ref.concat(resample(pc.pts, 14)); });
      var parts = {}, tip = '', mark = null;
      if (!strokes.length) return { score: 0, parts: {}, tip: 'tipEmpty' };

      // shape
      var shape = 1;
      if (ref.length) {
        var covered = 0, firstMiss = null;
        ref.forEach(function (r) {
          var ok = main.some(function (p) { return dist(p, r) < tol; });
          if (ok) covered++; else if (!firstMiss) firstMiss = r;
        });
        var segs = [];
        T.pieces.forEach(function (pc) { for (var i = 1; i < pc.pts.length; i++) segs.push([pc.pts[i - 1], pc.pts[i]]); });
        var onIt = main.filter(function (p) { return segs.some(function (s) { return segDist(p, s[0], s[1]) < tol; }); }).length;
        var R = covered / ref.length, P = main.length ? onIt / main.length : 0;
        var f1 = R + P ? 2 * R * P / (R + P) : 0;
        shape = clamp((f1 - 0.35) / 0.6);
        if (shape < 0.75 && firstMiss) mark = firstMiss;
      }
      if (T.dots.length) {
        var dotHits = T.dots.filter(function (d) {
          return strokes.some(function (st, i) { var b = bbox(st); return kinds[i] !== 'line' && Math.hypot(b.cx - d.x, b.cy - d.y) < 95; });
        }).length;
        shape = T.pieces.length ? 0.6 * shape + 0.4 * dotHits / T.dots.length : dotHits / T.dots.length;
      }
      if (T.pieces.length || T.dots.length) parts.shape = shape;

      // stroke order and direction
      var reversed = false;
      if (T.pieces.length && main.length) {
        var start = T.pieces[0].pts[0], endP = T.pieces[T.pieces.length - 1].pts.slice(-1)[0];
        var u0 = main[0], u1 = main[main.length - 1];
        reversed = dist(u0, endP) < dist(u0, start) && dist(u1, start) < dist(u1, endP);
        var dir = (dist(u0, start) < 220 ? 0.5 : 0) + (dist(u1, endP) < 220 ? 0.5 : 0);
        var kSum = 0, kN = 0, firstWrong = null;
        T.pieces.forEach(function (pc) {
          if (!pc.strict) return;
          var times = [];
          pc.pts.forEach(function (v) {
            for (var i = 0; i < main.length; i++) if (dist(main[i], v) < tol * 1.1) { times.push({ v: v, t: i }); return; }
          });
          var good = 0, all = 0;
          for (var a = 0; a < times.length; a++) for (var b = a + 1; b < times.length; b++) {
            all++;
            if (times[a].t <= times[b].t) good++;
            else if (!firstWrong) firstWrong = times[b].v;
          }
          if (all) { kSum += good / all; kN++; }
        });
        var order = 0.6 * (kN ? kSum / kN : 1) + 0.4 * dir;
        if (reversed) order = 0;
        if ('shape' in parts && parts.shape < 0.3) order *= parts.shape / 0.3;  // no order to speak of without the shape
        parts.order = order;
        if (order < 0.8 && firstWrong && !mark) mark = firstWrong;
      }

      // one continuous line
      if (T.pieces.length) {
        var lineStrokes = {};
        mainIdx.forEach(function (i) { lineStrokes[i] = 1; });
        var U = Object.keys(lineStrokes).length;
        parts.line = U === 0 ? 0 : U <= T.allowed ? 1 : clamp(1 - 0.25 * (U - T.allowed));
      }

      // circles: in place, and after their character
      var extraCircles = 0, early = 0, matched = 0;
      var circleStrokes = [];
      strokes.forEach(function (st, i) { if (kinds[i] === 'circle') circleStrokes.push({ i: i, b: bbox(st), used: false }); });
      if (T.circles.length) {
        T.circles.forEach(function (c) {
          var hit = null;
          circleStrokes.forEach(function (cs) { if (!cs.used && !hit && Math.hypot(cs.b.cx - c.x, cs.b.cy - c.y) < 115) hit = cs; });
          if (!hit) { if (!mark) mark = c; return; }
          hit.used = true;
          matched++;
          if (!T.digitsOnly) {
            var ch = T.chars[c.ci], doneAt = -1;
            for (var k = 0; k < main.length; k++) if (main[k].x >= ch.ox + ch.w - 160) { doneAt = mainIdx[k]; break; }
            if (doneAt < 0 || hit.i < doneAt) { early++; if (!mark) mark = c; }
          }
        });
        extraCircles = circleStrokes.filter(function (cs) { return !cs.used; }).length;
        parts.circles = clamp((matched - 0.5 * early - 0.25 * extraCircles) / T.circles.length);
      } else if (!T.digitsOnly) {
        extraCircles = circleStrokes.length;
      }

      var W = T.digitsOnly ? { circles: 1 }
            : T.circles.length ? { shape: 0.45, order: 0.25, line: 0.15, circles: 0.15 }
            : T.dots.length || T.pieces.length > 1 ? { shape: 0.6, order: 0.2, line: 0.2 }
            : { shape: 0.5, order: 0.3, line: 0.2 };
      var score = 0, wsum = 0;
      Object.keys(W).forEach(function (k) { if (k in parts) { score += W[k] * parts[k]; wsum += W[k]; } });
      score = wsum ? score / wsum : 0;
      if (!T.circles.length && extraCircles) score = Math.max(0, score - 0.1 * Math.min(3, extraCircles));
      if (T.digitsOnly) {
        var extra = strokes.length - matched;
        if (extra > 0) score = clamp(score - 0.15 * extra);
      }
      // the rules come first, as in kana practice: a backwards letter, early circles or a broken line can't rate well
      if (reversed) score = Math.min(score, 0.45);
      if (early) score = Math.min(score, 0.7);
      if ('line' in parts && parts.line < 1) score = Math.min(score, 0.55 + 0.25 * parts.line);

      if (!main.length && T.pieces.length) tip = 'tipEmpty';
      else if (reversed) tip = 'tipBackwards';
      else if ('shape' in parts && parts.shape < 0.4) tip = 'tipShape';
      else if (early) tip = 'tipCirclesAfter';
      else if (T.circles.length && matched < T.circles.length) tip = T.digitsOnly ? 'tipDigit' : 'tipCircles';
      else if (!T.circles.length && extraCircles && !T.digitsOnly) tip = 'tipNoCircles';
      else if ('line' in parts && parts.line < 1) tip = 'tipOneLine';
      else if ('order' in parts && parts.order < 0.8) tip = 'tipOrder';
      else if ('shape' in parts && parts.shape < 0.75) tip = 'tipShape';
      else tip = score >= 0.95 ? 'tipPerfect' : 'tipGood';
      return { score: Math.round(score * 100), parts: parts, tip: tip, mark: mark };
    }

    function check() {
      stopDemo();
      var r = rate();
      checked = r;
      result.hidden = false;
      scoreEl.textContent = msg('outOf', { n: r.score });
      ratingEl.textContent = msg(r.score >= 95 ? 'rateTop' : r.score >= 80 ? 'rateHigh' : r.score >= 60 ? 'rateMid' : r.score >= 40 ? 'rateLow' : 'rateBad');
      partsEl.innerHTML = '';
      ['shape', 'order', 'line', 'circles'].forEach(function (k) {
        if (!(k in r.parts)) return;
        var li = document.createElement('li');
        li.textContent = msg('part_' + k, { n: Math.round(r.parts[k] * 100) });
        partsEl.appendChild(li);
      });
      tipEl.textContent = msg(r.tip);
      if (strokes.length) {
        var s = load();
        s.best = s.best || {};
        var key = target.text;
        if (!(s.best[key] >= r.score)) s.best[key] = r.score;
        store(s);
        summary();
      }
      render();
    }

    // ---- "Show me": the line in order, then the circles
    function stopDemo() { if (demo) { cancelAnimationFrame(demo); demo = 0; } }
    function show() {
      stopDemo();
      strokes = []; drawing = null; checked = null; result.hidden = true;
      var path = [];
      target.pieces.forEach(function (pc) { path.push(resample(pc.pts, 10)); });
      var circ = target.circles.map(function (c) {
        var pts = [];
        for (var a = 0; a <= 24; a++) pts.push({ x: c.x + 76 * Math.cos(Math.PI / 2 - a * Math.PI / 12), y: c.y + 76 * Math.sin(Math.PI / 2 - a * Math.PI / 12) });
        return pts;
      });
      var dots = target.dots.map(function (d) { return [d]; });
      // the order: each piece of line; a character's circles right after the line leaves that character
      var seq = [];
      path.forEach(function (p) { seq.push(p); });
      target.circles.forEach(function (c, i) {
        var ch = target.chars[c.ci], at = seq.length;
        for (var k = 0; k < seq.length; k++) if (seq[k].some(function (q) { return q.x >= ch.ox + ch.w - 20; })) { at = k + 1; break; }
        seq.splice(at, 0, circ[i]);
      });
      seq = seq.concat(dots);
      var guide = color('--stroke-good', '#22c55e'), wid = Math.max(3, 26 * scale);
      if (reduce.matches) {
        render(function () { seq.forEach(function (s) { line(s, guide, wid); }); });
        return;
      }
      var i = 0, k = 0;
      function frame() {
        render(function () {
          for (var a = 0; a < i; a++) line(seq[a], guide, wid);
          if (seq[i]) line(seq[i].slice(0, k + 1), guide, wid);
        });
        k += 3;
        if (seq[i] && k >= seq[i].length) { i++; k = 0; }
        demo = i < seq.length ? requestAnimationFrame(frame) : 0;
      }
      demo = requestAnimationFrame(frame);
    }

    function choose(text) {
      stopDemo();
      target = layout(text);
      strokes = []; drawing = null; checked = null; result.hidden = true;
      canvas.setAttribute('aria-label', msg('canvasLabel', { what: pick.options[pick.selectedIndex].textContent }));
      size();
    }

    Array.prototype.forEach.call(pick.querySelectorAll('optgroup[data-k]'), function (og) { og.label = msg(og.getAttribute('data-k')); });
    pick.addEventListener('change', function () { choose(pick.value); });
    $('.stroke-practice__next').addEventListener('click', function () {
      pick.selectedIndex = (pick.selectedIndex + 1) % pick.options.length;
      choose(pick.value);
    });
    $('.stroke-practice__undo').addEventListener('click', function () { stopDemo(); strokes.pop(); checked = null; result.hidden = true; render(); });
    $('.stroke-practice__clear').addEventListener('click', function () { stopDemo(); strokes = []; checked = null; result.hidden = true; render(); });
    $('.stroke-practice__show').addEventListener('click', show);
    $('.stroke-practice__check').addEventListener('click', check);
    Array.prototype.forEach.call(root.querySelectorAll('.stroke-practice__mode input'), function (r) {
      r.addEventListener('change', function () {
        var s = load(); s.mode = r.value; store(s);
        checked = null; result.hidden = true; render();
      });
    });
    var saved = load();
    if (saved.mode) {
      var m = root.querySelector('.stroke-practice__mode input[value="' + saved.mode + '"]');
      if (m) m.checked = true;
    }
    window.addEventListener('resize', function () { if (target) size(); });
    if (document.fonts && document.fonts.load) document.fonts.load('100px "' + FONT + '"').then(function () { if (target) render(); });
    choose(pick.value);
    summary();
  });
})();
