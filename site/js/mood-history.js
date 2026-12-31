// MoodHistory (reusable component): the castle's mood on each of the past days, up to today, as a graph with a stripe for
// each status. HTML from src/components/MoodHistory.astro (usage and options there), styles in site/css/mood-history.css.
//
// For each [data-mood-history="<days>"] on the page:
// - asks Today's Bahyum-meter (site/js/castle-mood.js, on the same page) for the mood and the dates of each day;
// - draws them to the size of the box, again whenever that size changes (ResizeObserver; nothing while it's hidden);
// - shows the nearest day's status and dates above the graph while a pointer is over it, or with ← → Home End when it has
//   the focus, and today's again afterwards;
// - writes the same days as a list under it, the newest first;
// - moves on by itself when the day changes, at midnight UTC.
// The line draws itself once, when it's first seen, and today's dot pulses; not with reduced motion. Days run left to
// right in every language. It saves and sends nothing.
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg', DAY = 86400000;

  function el(name, attrs, text) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }
  // a smooth line through the points that never swings past one (monotone cubic)
  function curve(p) {
    var n = p.length, s = [], m = [], d = 'M' + p[0].x.toFixed(1) + ' ' + p[0].y.toFixed(1), i, h;
    for (i = 0; i < n - 1; i++) s.push((p[i + 1].y - p[i].y) / (p[i + 1].x - p[i].x));
    for (i = 0; i < n; i++) {
      var a = s[i - 1], b = s[i];
      m.push(a === undefined ? b : b === undefined ? a : a * b <= 0 ? 0 : 2 * a * b / (a + b));
    }
    for (i = 0; i < n - 1; i++) {
      h = (p[i + 1].x - p[i].x) / 3;
      d += 'C' + [p[i].x + h, p[i].y + h * m[i], p[i + 1].x - h, p[i + 1].y - h * m[i + 1], p[i + 1].x, p[i + 1].y]
        .map(function (v) { return v.toFixed(1); }).join(' ');
    }
    return d;
  }

  function setup(root) {
    if (root.moodHistory) return;
    var count = Math.max(2, +root.getAttribute('data-mood-history') || 21);
    var plot = root.querySelector('.mood-history__plot'), body = root.querySelector('tbody');
    var elName = root.querySelector('[data-mh-name]'), elVraki = root.querySelector('[data-mh-vraki]'), elEarth = root.querySelector('[data-mh-earth]');
    var bands = Array.prototype.map.call(root.querySelectorAll('.mood-history__bands li'), function (li) {
      return { name: li.textContent.trim(), color: li.getAttribute('data-color') };
    });
    var days = [], at = 0, width = 0, hover = null, today = 0;
    root.moodHistory = true;

    function read(k) {   // the day above the graph
      var d = days[k];
      at = k;
      elName.textContent = d.name;
      elName.setAttribute('data-status', d.band);
      elVraki.textContent = d.said;
      elEarth.textContent = d.earth;
      elEarth.dateTime = d.iso;
    }
    function point(k) {
      read(k);
      if (!hover) return;
      hover.setAttribute('visibility', 'visible');
      hover.firstChild.setAttribute('x1', days[k].x);
      hover.firstChild.setAttribute('x2', days[k].x);
      hover.lastChild.setAttribute('cx', days[k].x);
      hover.lastChild.setAttribute('cy', days[k].y);
      hover.lastChild.setAttribute('fill', bands[days[k].band - 1].color);
    }
    function rest() { if (hover) hover.setAttribute('visibility', 'hidden'); read(days.length - 1); }

    function gather() {
      var now = new Date();
      today = Math.floor(now.getTime() / DAY);
      days = [];
      for (var i = count - 1; i >= 0; i--) {
        var date = new Date((today - i) * DAY), m = window.CastleMood.mood(date);
        if (!m) return false;
        days.push({ iso: date.toISOString().slice(0, 10), mood: m.mood, band: m.band, name: m.name, said: m.said, vraki: m.vraki,
          earth: window.CastleMood.earth(date), short: window.CastleMood.earth(date, true) });
      }
      body.replaceChildren.apply(body, days.slice().reverse().map(function (d) {
        var tr = document.createElement('tr'), th = document.createElement('th'), key = document.createElement('i');
        th.scope = 'row';
        th.textContent = d.said;
        tr.append(th, document.createElement('td'), document.createElement('td'));
        tr.children[1].textContent = d.earth;
        key.style.background = bands[d.band - 1].color;
        tr.children[2].append(key, d.name);
        return tr;
      }));
      return true;
    }

    function draw() {
      var W = plot.clientWidth;
      if (!W) return;
      width = W;
      var n = bands.length, H = W < 600 ? 270 : 330, t = 8, b = 44, r = 16, row = (H - t - b) / n;
      var svg = el('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, 'aria-hidden': 'true' });
      plot.replaceChildren(svg);
      // the statuses, the worst at the top: their names set how much room is left for the days
      var names = bands.map(function (band, i) {
        var y = H - b - (i + 1) * row;
        svg.append(el('rect', { x: 0, y: y + 1, width: W, height: row - 2, rx: 4, fill: band.color, 'class': 'mood-history__band' }),
          el('rect', { x: 0, y: y + 1, width: 5, height: row - 2, rx: 2, fill: band.color }));
        var name = el('text', { x: 13, y: y + row / 2 + 5 }, band.name);
        svg.append(name);
        return name.getComputedTextLength();
      });
      var l = 13 + Math.max.apply(null, names) + 18;
      days.forEach(function (d, i) {
        d.x = l + i / (days.length - 1) * (W - l - r);
        d.y = H - b - d.mood * (H - t - b);
      });
      // a line and both dates at the start of each Vraki week, as far apart as the words need
      var end = Infinity;
      days.slice().reverse().forEach(function (d) {
        if ((d.vraki.doy - 1) % 5) return;
        svg.append(el('line', { 'class': 'mood-history__week', x1: d.x, x2: d.x, y1: t, y2: H - b }));
        var a = el('text', { 'class': 'mood-history__when', y: H - b + 18, 'text-anchor': 'middle' }, d.vraki.name + ' ' + d.vraki.day);
        var e = el('text', { 'class': 'mood-history__when', y: H - b + 35, 'text-anchor': 'middle' }, d.short);
        svg.append(a, e);
        var half = Math.max(a.getComputedTextLength(), e.getComputedTextLength()) / 2, x = Math.min(d.x, W - half);
        if (x + half + 6 > end || x < half) { a.remove(); e.remove(); return; }
        a.setAttribute('x', x);
        e.setAttribute('x', x);
        end = x - half;
      });
      svg.append(el('path', { 'class': 'mood-history__line', d: curve(days), pathLength: 1 }));
      days.forEach(function (d, i) {
        var last = i === days.length - 1, color = bands[d.band - 1].color;
        if (last) svg.append(el('circle', { 'class': 'mood-history__pulse', cx: d.x, cy: d.y, r: 7, fill: color }));
        var dot = el('circle', { 'class': 'mood-history__dot', cx: d.x, cy: d.y, r: last ? 7 : 4.5, fill: color });
        dot.style.setProperty('--mh-at', (i / (days.length - 1)).toFixed(3));
        svg.append(dot);
      });
      hover = el('g', { visibility: 'hidden' });
      hover.append(el('line', { 'class': 'mood-history__cross', y1: t, y2: H - b }), el('circle', { 'class': 'mood-history__dot is-hover', r: 7 }));
      svg.append(hover);
      rest();
    }

    function near(e) {
      if (!hover) return;
      var x = e.clientX - plot.getBoundingClientRect().left, k = 0;
      days.forEach(function (d, i) { if (Math.abs(d.x - x) < Math.abs(days[k].x - x)) k = i; });
      point(k);
    }

    if (!plot || !body || !bands.length || !gather()) return;
    root.hidden = false;
    read(days.length - 1);
    plot.addEventListener('pointermove', near);
    plot.addEventListener('pointerdown', near);
    plot.addEventListener('pointerleave', rest);
    plot.addEventListener('blur', rest);
    plot.addEventListener('keydown', function (e) {
      var to = { ArrowLeft: at - 1, ArrowRight: at + 1, Home: 0, End: days.length - 1 }[e.key];
      if (to == null) return;
      e.preventDefault();
      point(Math.min(days.length - 1, Math.max(0, to)));
    });
    new ResizeObserver(function () { if (plot.clientWidth !== width) draw(); }).observe(plot);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { draw(); });   // the names' widths
    new IntersectionObserver(function (seen, me) {
      if (!seen.some(function (s) { return s.isIntersecting; })) return;
      root.classList.add('is-seen');
      me.disconnect();
    }, { threshold: .3 }).observe(plot);
    setInterval(function () {
      if (Math.floor(Date.now() / DAY) !== today && gather()) draw();
    }, 60000);
  }

  function begin() {
    if (!window.CastleMood || !window.CastleMood.mood()) return;   // the meter isn't on the page yet
    document.querySelectorAll('[data-mood-history]').forEach(setup);
  }
  document.addEventListener('castle-mood:ready', begin);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', begin);
  else begin();
})();
