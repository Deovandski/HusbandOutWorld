// LineChart (reusable component): draws a line chart from the table inside it. HTML from line_chart_html() in
// tools/line_chart.py (usage and options there), styles in site/css/line-chart.css.
//
// For each [data-line-chart] on the page:
// - reads the rows of its table (<tr data-date> with <td data-v>, an empty cell is a gap), data-measures (how many values
//   each line has) and data-marks ("date:line:number", numbered dots);
// - draws the lines to the size of the box, again whenever that size changes (ResizeObserver; nothing while it's hidden);
// - shows the nearest date's numbers above the chart while a pointer is over it, or with ← → Home End when it has the
//   focus, and today's again afterwards;
// - switches between the measures ([data-lc-measure]), each with a scale of its own that starts at zero.
// Dates are written in the page's language. Times run left to right in every language. It saves and sends nothing.
(function () {
  var NS = 'http://www.w3.org/2000/svg';
  var lang = document.documentElement.lang || 'en';

  function el(name, attrs, text) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }
  function day(iso) {
    try { return new Date(iso + 'T12:00:00Z').toLocaleDateString(lang, { year: 'numeric', month: 'short', day: 'numeric', timeZone: 'UTC' }); }
    catch (e) { return iso; }
  }
  function num(v) { return v.toLocaleString('en-US'); }
  function short(v) { return v >= 1000 ? num(v / 1000) + 'k' : String(v); }
  // a round step that gives three to five lines
  function step(max) {
    var p = Math.pow(10, Math.floor(Math.log(max) / Math.LN10));
    return [p / 5, p / 4, p / 2, p, p * 2].filter(function (s) { return max / s <= 4.5; })[0] || p * 2;
  }

  document.querySelectorAll('[data-line-chart]').forEach(function (root) {
    var plot = root.querySelector('.line-chart__plot');
    var measures = +root.dataset.measures || 1, measure = 0;
    var rows = Array.prototype.map.call(root.querySelectorAll('tr[data-date]'), function (tr) {
      return { iso: tr.dataset.date, t: Date.parse(tr.dataset.date + 'T12:00:00Z'),
        v: Array.prototype.map.call(tr.querySelectorAll('td'), function (td) { return td.dataset.v ? +td.dataset.v : null; }) };
    });
    if (!plot || rows.length < 2) return;
    var lines = rows[0].v.length / measures, last = rows.length - 1, at = last, X, Y, hover = null, width = 0;
    var marks = (root.dataset.marks || '').split(' ').filter(Boolean).map(function (m) { return m.split(':'); });
    var date = root.querySelector('[data-lc-date]');

    root.querySelectorAll('tbody time').forEach(function (t) { t.textContent = day(t.dateTime); });

    function value(row, line) { return row.v[line * measures + measure]; }
    function read(k) {   // the numbers above the chart
      date.textContent = day(rows[k].iso);
      date.dateTime = rows[k].iso;
      for (var i = 0; i < lines; i++) {
        var v = value(rows[k], i), b = root.querySelector('[data-lc-value="' + i + '"]');
        b.textContent = v == null ? '' : num(v);
        b.closest('li').classList.toggle('is-empty', v == null);
      }
    }
    function point(k) {
      at = k;
      var x = X(rows[k].t);
      hover.setAttribute('visibility', 'visible');
      hover.firstChild.setAttribute('x1', x);
      hover.firstChild.setAttribute('x2', x);
      for (var i = 0; i < lines; i++) {
        var c = hover.children[i + 1], v = value(rows[k], i);
        c.setAttribute('visibility', v == null ? 'hidden' : 'inherit');
        if (v != null) { c.setAttribute('cx', x); c.setAttribute('cy', Y(v)); }
      }
      read(k);
    }
    function rest() { if (hover) hover.setAttribute('visibility', 'hidden'); at = last; read(last); }

    function draw() {
      var W = plot.clientWidth;
      if (!W) return;
      width = W;
      var H = W < 600 ? 280 : 360, l = 48, r = 16, t = 22, b = 30, max = 0;
      rows.forEach(function (row) { for (var i = 0; i < lines; i++) max = Math.max(max, value(row, i) || 0); });
      var gap = step(max), top = max * 1.07;
      var y0 = new Date(rows[0].t).getUTCFullYear(), y1 = new Date(rows[last].t).getUTCFullYear();
      var from = Date.UTC(y0, 0, 1), to = Math.max(Date.UTC(y1 + 1, 0, 1), rows[last].t);
      X = function (d) { return l + (d - from) / (to - from) * (W - l - r); };
      Y = function (v) { return H - b - v / top * (H - t - b); };
      var svg = el('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, 'aria-hidden': 'true' });
      for (var v = 0; v <= top; v += gap) {
        svg.append(el('line', { 'class': 'line-chart__grid', x1: l, x2: W - r, y1: Y(v), y2: Y(v) }),
          el('text', { x: l - 8, y: Y(v) + 5, 'text-anchor': 'end' }, short(v)));
      }
      var every = Math.ceil((y1 - y0 + 1) / Math.max(2, Math.floor((W - l) / 85)));
      for (var y = y0; y <= y1 + 1; y += every) {
        svg.append(el('text', { x: X(Date.UTC(y, 0, 1)), y: H - 6, 'text-anchor': y === y0 ? 'start' : y > y1 ? 'end' : 'middle' }, y));
      }
      for (var i = lines - 1; i >= 0; i--) {
        var d = rows.filter(function (row) { return value(row, i) != null; })
          .map(function (row) { return X(row.t).toFixed(1) + ' ' + Y(value(row, i)).toFixed(1); }).join('L');
        svg.append(el('path', { 'class': 'line-chart__line line-chart__line--' + (i + 1), d: 'M' + d }));
      }
      marks.forEach(function (m) {
        var row = rows.filter(function (q) { return q.iso === m[0]; })[0], line = +m[1];
        if (!row || value(row, line) == null) return;
        var x = X(row.t), yy = Y(value(row, line));
        // the number goes above its dot, or below it where the line comes down from above
        var before = rows.slice(0, rows.indexOf(row)).filter(function (q) { return value(q, line) != null; }).pop();
        var under = !before || Y(value(before, line)) > yy;
        svg.append(el('circle', { 'class': 'line-chart__dot line-chart__dot--' + (line + 1), cx: x, cy: yy, r: 5 }),
          el('text', { 'class': 'line-chart__mark', x: under ? x + 10 : x - 10, y: under ? yy + 18 : yy - 9, 'text-anchor': 'middle' }, m[2]));
      });
      hover = el('g', { visibility: 'hidden' });
      hover.append(el('line', { 'class': 'line-chart__cross', y1: t, y2: H - b }));
      for (i = 0; i < lines; i++) hover.append(el('circle', { 'class': 'line-chart__dot line-chart__dot--' + (i + 1) + ' is-hover', r: 5 }));
      svg.append(hover);
      plot.replaceChildren(svg);
      rest();
    }

    function near(e) {
      var x = e.clientX - plot.getBoundingClientRect().left, k = 0;
      rows.forEach(function (row, i) { if (Math.abs(X(row.t) - x) < Math.abs(X(rows[k].t) - x)) k = i; });
      point(k);
    }
    plot.addEventListener('pointermove', function (e) { if (hover) near(e); });
    plot.addEventListener('pointerdown', function (e) { if (hover) near(e); });
    plot.addEventListener('pointerleave', rest);
    plot.addEventListener('blur', rest);
    plot.addEventListener('keydown', function (e) {
      var to = { ArrowLeft: at - 1, ArrowRight: at + 1, Home: 0, End: last }[e.key];
      if (to == null || !hover) return;
      e.preventDefault();
      point(Math.min(last, Math.max(0, to)));
    });
    root.querySelectorAll('[data-lc-measure]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        measure = +btn.dataset.lcMeasure;
        root.querySelectorAll('[data-lc-measure]').forEach(function (o) { o.setAttribute('aria-pressed', o === btn ? 'true' : 'false'); });
        root.querySelectorAll('[data-lc-unit]').forEach(function (u) { u.hidden = +u.dataset.lcUnit !== measure; });
        draw();
      });
    });
    read(last);
    new ResizeObserver(function () { if (plot.clientWidth !== width) draw(); }).observe(plot);
  });
})();
