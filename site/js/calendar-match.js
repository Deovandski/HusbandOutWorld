// Calendar match (reusable component): a calendar with its own months beside the Gregorian one. A converter that works
// both ways, the months of both laid over each other, and every day of the year with its match under it. Made for the
// Vraki Calendar page, from the author's workbook sheet "Gregorian Calendar Comparison".
//
// Usage: calendar_match_html(uid, months, weekdays, rest=…, epoch=…, eras=…, words=…) in tools/calendar_match.py writes
//   <div class="calendar-match" data-calendar-match data-epoch="2019,1093" data-rest="4" data-eras="A.G.|B.G.">
//     the converter: [data-cx-earth] (a date), [data-cx-year], [data-cx-era], [data-cx-month], [data-cx-day], [data-cx-today]
//     what it comes to: [data-cx-say="earth"], [data-cx-say="vraki"], and [data-cx-leap] on a leap year's February 28 and 29
//     the band of months, a [data-cx-name] in each, with [data-cx-mark] on the picked day; the table of months
//     <section data-cx-grid="0" data-days="85"> … a <th data-cx-weekday> per weekday, an empty <tbody> … </section> per month
//   </div>
// and the page loads this script and site/css/calendar-match.css. Several on one page work. Whatever needs the script
// is [data-cx-live], hidden until it runs. The names and words are in the markup, so the translations reach them; the
// Gregorian dates are written in the page's language by the browser.
//
// Options (data attributes):
//   data-epoch="2019,1093"    the Gregorian year that lines up, day by day, with that year of the other calendar
//   data-rest="4"             the weekday columns that are the weekend (0 is the first), shaded
//   data-eras="A.G.|B.G."     how a year is written: 1039 is "1039 A.G.", -855 is "855 B.G."
// From outside: el.calendarMatch.pick(year, doy) (doy counts from 1), el.calendarMatch.today()
// The steps are the ones at the top of tools/castle_mood.py, also in site/js/castle-mood.js (change all three): both
//   years start on January 1 and count 365 days, and February 29 is February 28's day. "Today" is today's UTC date, as
//   on the Bahyum-meter, so the two always agree.
// In a FastTab it writes today's date in both calendars on the closed header ("fasttab:summary").
// Privacy: it reads the device's date and nothing else. Nothing is saved and nothing is sent.
// Theme: --calendar-match-line, --calendar-match-head, --calendar-match-accent, --calendar-match-muted,
//   --calendar-match-earth (the Gregorian dates), --calendar-match-rest, --calendar-match-m0 to -m3 (the months).
// Accessible: every day is a button that says both dates; what the converter comes to is a status that is read out; the
//   band is a picture of the table under it. Nothing animates.
(function () {
  'use strict';
  function all(scope, sel) { return Array.prototype.slice.call(scope.querySelectorAll(sel)); }
  function utc(y, m, d) { var t = new Date(Date.UTC(2000, 0, 1)); t.setUTCFullYear(y, m, d); return t; }   // Date.UTC reads the years 0 to 99 as 1900 to 1999
  function isLeap(y) { return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0; }

  function init(root) {
    if (root.calendarMatch) return;
    var epoch = (root.getAttribute('data-epoch') || '2019,1093').split(',').map(Number);
    var eras = (root.getAttribute('data-eras') || 'A.G.|B.G.').split('|');
    var rest = (root.getAttribute('data-rest') || '').split(',').filter(Boolean).map(Number);
    var lang = document.documentElement.lang || 'en';
    var f = {};
    ['earth', 'year', 'era', 'month', 'day', 'today', 'leap', 'mark'].forEach(function (k) { f[k] = root.querySelector('[data-cx-' + k + ']'); });
    var sayEarth = root.querySelector('[data-cx-say="earth"]'), sayVraki = root.querySelector('[data-cx-say="vraki"]');
    var grids = all(root, '[data-cx-grid]');
    var months = grids.map(function (g) {
      return { name: g.querySelector('[data-cx-month-name]').textContent.trim(), days: parseInt(g.getAttribute('data-days'), 10) };
    });
    var weekdays = all(grids[0], '[data-cx-weekday]').map(function (th) { return th.textContent.trim(); });
    var now = null;   // {year, doy, leapDay}: the picked day

    function format(options) {
      options.timeZone = 'UTC';
      options.calendar = 'gregory';
      try { var i = new Intl.DateTimeFormat(lang, options); return function (d) { return i.format(d); }; }
      catch (x) { return function (d) { return d.toISOString().slice(0, 10); }; }
    }
    var long = format({ month: 'long', day: 'numeric' }), short = format({ month: 'short', day: 'numeric' });
    var full = format({ weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' });
    var monthShort = format({ month: 'short' }), monthNarrow = format({ month: 'narrow' });

    // the steps
    function earthOf(v) {
      var y = epoch[0] + v.year - epoch[1];
      if (v.leapDay) return utc(y, 1, 29);
      return utc(y, 0, v.doy + (isLeap(y) && v.doy >= 60 ? 1 : 0));
    }
    function vrakiOf(date) {
      var y = date.getUTCFullYear(), doy = Math.round((date - utc(y, 0, 1)) / 86400000) + 1, leap = isLeap(y);
      return { year: epoch[1] + y - epoch[0], doy: leap && doy >= 60 ? doy - 1 : doy, leapDay: leap && doy === 60 };
    }
    function split(doy) {
      for (var i = 0; i < months.length; i++) { if (doy <= months[i].days) return { month: i, day: doy }; doy -= months[i].days; }
      return null;
    }
    function join(month, day) {
      for (var i = 0; i < month; i++) day += months[i].days;
      return day;
    }
    function era(y) { return '\u2066' + Math.abs(y) + ' ' + (eras[y < 0 ? 1 : 0] || '') + '\u2069'; }   // kept in reading order in a right-to-left line
    function vrakiWords(v) {
      var s = split(v.doy);
      return era(v.year) + ' ' + months[s.month].name + ' ' + s.day;
    }

    // every day of the year, drawn once: a year is a whole number of weeks, so it is the same every year
    var buttons = [];
    grids.forEach(function (grid, m) {
      var body = grid.querySelector('tbody'), tr = null;
      for (var d = 1; d <= months[m].days; d++) {
        var doy = join(m, d), col = (doy - 1) % weekdays.length;
        if (!tr || col === 0) {
          tr = document.createElement('tr');
          body.appendChild(tr);
          for (var k = 0; d === 1 && k < col; k++) tr.appendChild(document.createElement('td'));
        }
        var td = document.createElement('td'), b = document.createElement('button'), date = utc(2019, 0, doy);
        if (rest.indexOf(col) >= 0) td.setAttribute('data-rest', '');
        b.type = 'button';
        b.className = 'calendar-match__day';
        b.setAttribute('data-doy', doy);
        b.setAttribute('aria-label', months[m].name + ' ' + d + ', ' + weekdays[col] + ' = ' + long(date));
        b.innerHTML = '<strong></strong><span></span>';
        b.firstChild.textContent = d;
        b.lastChild.textContent = short(date);
        td.appendChild(b);
        tr.appendChild(td);
        buttons[doy] = b;
      }
    });
    all(root, '[data-cx-date]').forEach(function (t) {
      var p = t.getAttribute('datetime').split('-');
      t.textContent = long(utc(2019, p[0] - 1, +p[1]));
    });

    // the names in the band always fit: a name is as long as its language makes it, so each row is measured. A row that is
    // too wide takes its next shorter names ("Jan", "J", "1"), and then smaller letters, the same size along the row.
    var band = root.querySelector('.calendar-match__band');
    var rows = all(band, '.calendar-match__row').map(function (row) {
      var cells = all(row, '[data-cx-name]'), earth = cells[0].hasAttribute('data-cx-earth-month');
      var forms = (earth ? [monthShort, monthNarrow, null] : [null]).map(function (name) {
        return cells.map(function (c, i) { return !earth ? c.textContent : name ? name(utc(2019, i, 1)) : String(i + 1); });
      });
      return { el: row, cells: cells, forms: forms };
    });
    function room(row, form) {   // how much of its size a row can keep: 1 is all of it
      row.el.style.fontSize = '';
      row.cells.forEach(function (c, i) { c.textContent = form[i]; });
      return row.cells.reduce(function (least, c) {
        return Math.min(least, (c.parentNode.clientWidth - 4) / Math.max(1, c.getBoundingClientRect().width));
      }, 1);
    }
    function fit() {
      if (!band.clientWidth) return;   // in a closed FastTab
      rows.forEach(function (row) {
        var k = 0;
        for (var i = 0; i < row.forms.length && k < 0.9; i++) k = room(row, row.forms[i]);
        if (k < 1) row.el.style.fontSize = Math.floor(k * 100) + '%';
      });
    }
    if (window.ResizeObserver) new ResizeObserver(function () { requestAnimationFrame(fit); }).observe(band);
    fit();

    // from: the field being typed in, which is left alone
    function pick(v, from) {
      if (now && buttons[now.doy]) buttons[now.doy].removeAttribute('aria-pressed');
      now = v;
      var s = split(v.doy), date = earthOf(v), y = date.getUTCFullYear();
      if (from !== f.earth) f.earth.value = ('000' + y).slice(-4) + date.toISOString().slice(-20, -14);
      if (from !== f.year) f.year.value = Math.abs(v.year);
      f.era.value = v.year < 0 ? '1' : '0';
      f.month.value = s.month;
      if (from !== f.day) f.day.value = s.day;
      f.day.max = months[s.month].days;
      sayEarth.textContent = full(date);
      sayVraki.textContent = weekdays[(v.doy - 1) % weekdays.length] + ', ' + vrakiWords(v);
      f.leap.hidden = !(isLeap(y) && v.doy === 59);
      f.mark.hidden = false;
      f.mark.style.insetInlineStart = ((v.doy - 0.5) / 365 * 100).toFixed(3) + '%';
      buttons[v.doy].setAttribute('aria-pressed', 'true');
    }
    var low = epoch[1] + 1 - epoch[0], high = epoch[1] + 9999 - epoch[0];   // the years a date field can hold
    function fromEarth() {
      if (f.earth.valueAsDate) pick(vrakiOf(f.earth.valueAsDate), f.earth);
    }
    function fromVraki(e) {
      var year = parseInt(f.year.value, 10), day = parseInt(f.day.value, 10), month = parseInt(f.month.value, 10);
      if (isNaN(year) || isNaN(day)) return;   // still typing
      if (f.era.value === '1') year = -Math.abs(year);
      var fits = { year: Math.min(high, Math.max(low, year)), doy: join(month, Math.min(months[month].days, Math.max(1, day))) };
      pick(fits, e && e.type === 'input' ? e.target : null);
    }
    function today() {
      var d = new Date();
      return vrakiOf(utc(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()));
    }
    f.earth.addEventListener('input', fromEarth);
    [f.year, f.era, f.month, f.day].forEach(function (el) { el.addEventListener('input', fromVraki); el.addEventListener('change', fromVraki); });
    f.today.addEventListener('click', function () { pick(today()); });
    root.addEventListener('click', function (e) {
      var b = e.target.closest('.calendar-match__day');
      if (b) pick({ year: now.year, doy: parseInt(b.getAttribute('data-doy'), 10) });
    });

    all(root, '[data-cx-live]').forEach(function (el) { el.hidden = false; });
    root.calendarMatch = { pick: function (year, doy) { pick({ year: year, doy: doy }); }, today: function () { pick(today()); } };
    pick(today());
    root.dispatchEvent(new CustomEvent('fasttab:summary', { bubbles: true, detail: long(earthOf(now)) + ' = ' + vrakiWords(now) }));
  }

  function boot() { all(document, '[data-calendar-match]').forEach(init); }
  window.CalendarMatch = { init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
