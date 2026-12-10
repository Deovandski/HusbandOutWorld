// Year calendar (reusable component): one year of a calendar that has its own months and its own week, with what is
// written on each day. Pick a year, press a day, read what happened; lines that only name a year are listed above the
// months, the way an all-day row sits on top of a calendar. Made for the Vraki Calendar (#204): four months, five-day
// weeks, the story's subs, the birthdays and every other date in the author's notes.
//
// Usage: year_calendar_html(uid, year, months, weekdays, items, years, kinds=…, rest=…, eras=…, words=…) in
// tools/vraki_calendar.py writes
//   <div class="year-calendar" id="vraki-calendar" data-year-calendar data-year="1039" data-eras="A.G.|B.G." data-rest="4">
//     <div class="year-calendar__bar" hidden> ‹ <strong data-yc-year>1039 A.G.</strong> › <select data-yc-jump>…</select></div>
//     <ul class="year-calendar__legend" hidden>…</ul>
//     <section data-yc-yearbox><ul class="year-calendar__years"><li class="year-calendar__item" data-kind="year" data-y="680">…</li></ul></section>
//     <div class="year-calendar__months" data-yc-months hidden>
//       <section data-yc-month="1" data-days="85" data-earth="01-01"><h3><span data-yc-month-name>Asa</span></h3>
//         <table class="year-calendar__grid"><thead>… a <th> per weekday …</thead><tbody data-cols="5"></tbody></table></section> …</div>
//     <section data-yc-list> … <ol class="year-calendar__items">
//       <li class="year-calendar__item" data-kind="story" data-y="1039" data-m="2" data-d="14">…</li>
//       <li class="year-calendar__item" data-kind="birthday" data-y="1023" data-m="1" data-d="33" data-repeat>…</li> …</ol></section>
//   </div>
// and the page loads this script and site/css/year-calendar.css. Several on one page work.
//
// Options (data attributes):
//   data-year="1039"          the year shown first
//   data-eras="A.G.|B.G."     how a year is written: 1039 is "1039 A.G.", -855 is "855 B.G." (0 is "0 A.G.")
//   data-rest="4"             the weekday columns that are the weekend (0 is the first), shaded
//   on a month: data-days (how long it is) and data-earth="MM-DD" (the Earth date of its first day; later days count
//     on from it, shown in the page's language when a day is pressed)
//   on an item: data-y, data-m, data-d (year, month number, day); data-repeat shows it every year from data-y on
//     (a birthday), or every year of the first era (year 0 on) when it has no data-y; data-kind picks its dot
// Loading it into another page: <div data-year-calendar-src><a href="/lore/calendar/">Open the calendar</a></div>
//   fetches that page the first time the div is on screen and puts its calendar there (the link stays if it can't).
// From outside: el.yearCalendar.show(year), el.yearCalendar.pick(month, day), el.yearCalendar.whole(), and a bubbling
//   "year-calendar:day" event (detail: {year, month, day}) when a day is pressed.
// Theme: --year-calendar-line, --year-calendar-head, --year-calendar-accent, --year-calendar-muted,
//   --year-calendar-rest, and a colour per kind: --year-calendar-story, -birthday, -lore, -said (see year-calendar.css).
// Accessible: every day is a button that says its month, day, weekday and how much is written on it; the list under
//   the months is the same things as text, and is all there is without JavaScript. Nothing animates.
(function () {
  function all(scope, sel) { return Array.prototype.slice.call(scope.querySelectorAll(sel)); }

  function init(root) {
    if (root.yearCalendar) return;
    var eras = (root.getAttribute('data-eras') || 'A.G.|B.G.').split('|');
    var rest = (root.getAttribute('data-rest') || '').split(',').filter(Boolean).map(Number);
    var months = all(root, '[data-yc-month]');
    var items = all(root, '.year-calendar__items > .year-calendar__item');
    var yearItems = all(root, '.year-calendar__years > .year-calendar__item');
    var bar = root.querySelector('.year-calendar__bar');
    var elYear = root.querySelector('[data-yc-year]');
    var jump = root.querySelector('[data-yc-jump]');
    var yearbox = root.querySelector('[data-yc-yearbox]');
    var list = root.querySelector('[data-yc-list]');
    var title = root.querySelector('[data-yc-title]');
    var tAll = root.querySelector('[data-yc-title-all]');
    var tYear = root.querySelector('[data-yc-title-year]');
    var tDay = root.querySelector('[data-yc-title-day]');
    var earth = root.querySelector('[data-yc-earth]');
    var earthDate = root.querySelector('[data-yc-earth-date]');
    var tools = root.querySelector('[data-yc-tools]');
    var noneDay = root.querySelector('[data-yc-none="day"]');
    var noneYear = root.querySelector('[data-yc-none="year"]');
    var countWord = (root.querySelector('[data-yc-word="count"]') || {}).textContent || '';
    var lang = document.documentElement.lang || 'en';
    var year = parseInt(root.getAttribute('data-year') || '0', 10);
    var picked = null;   // {m, d}

    function era(y) { return y >= 0 ? y + ' ' + eras[0] : (-y).toLocaleString('en-US') + ' ' + (eras[1] || ''); }
    function num(el, a) { var v = el.getAttribute(a); return v === null || v === '' ? null : parseInt(v, 10); }
    function inYear(li) {
      var y = num(li, 'data-y');
      if (li.hasAttribute('data-repeat')) return y === null ? year >= 0 : y <= year;
      return y === year;
    }
    function weekdayName(month, col) {
      var th = month.querySelectorAll('thead th')[col];
      var full = th && th.querySelector('[data-yc-weekday]');
      return full ? full.textContent.trim() : '';
    }
    function monthName(month) {
      var n = month.querySelector('[data-yc-month-name]');
      return n ? n.textContent.trim() : '';
    }
    function earthFor(month, d) {
      var e = (month.getAttribute('data-earth') || '').split('-');
      if (e.length !== 2) return '';
      var date = new Date(Date.UTC(2019, parseInt(e[0], 10) - 1, parseInt(e[1], 10) + d - 1));   // 2019: a 365-day year
      try { return new Intl.DateTimeFormat(lang, { month: 'long', day: 'numeric', timeZone: 'UTC' }).format(date); }
      catch (x) { return date.toISOString().slice(5, 10); }
    }

    // the month grids: the same every year (a year is a whole number of weeks), drawn once
    var before = 0;
    months.forEach(function (month) {
      var body = month.querySelector('tbody');
      var cols = parseInt(body.getAttribute('data-cols') || '5', 10);
      var days = parseInt(month.getAttribute('data-days') || '0', 10);
      var m = parseInt(month.getAttribute('data-yc-month'), 10);
      var tr = null;
      var lead = before % cols;
      for (var k = 0; k < lead; k++) { if (!tr) { tr = document.createElement('tr'); body.appendChild(tr); } tr.appendChild(document.createElement('td')); }
      for (var d = 1; d <= days; d++) {
        var col = (before + d - 1) % cols;
        if (col === 0 || !tr) { tr = document.createElement('tr'); body.appendChild(tr); }
        var td = document.createElement('td');
        if (rest.indexOf(col) >= 0) td.setAttribute('data-rest', '');
        var b = document.createElement('button');
        b.type = 'button';
        b.className = 'year-calendar__day';
        b.setAttribute('data-m', m);
        b.setAttribute('data-d', d);
        b.setAttribute('data-col', col);
        b.innerHTML = '<span class="year-calendar__n">' + d + '</span><span class="year-calendar__dots" aria-hidden="true"></span>';
        td.appendChild(b);
        tr.appendChild(td);
      }
      before += days;
    });
    // the two-letter weekday heads follow the weekday's name in the page's language
    all(root, '.year-calendar__ab').forEach(function (ab) {
      var full = ab.parentNode.querySelector('[data-yc-weekday]');
      if (full && full.textContent.trim()) ab.textContent = Array.from(full.textContent.trim()).slice(0, 2).join('');
    });
    var dayButtons = all(root, '.year-calendar__day');

    function draw() {
      if (elYear) elYear.textContent = era(year);
      if (jump) {
        var has = all(jump, 'option').some(function (o) { return parseInt(o.value, 10) === year; });
        jump.value = has ? String(year) : '';
        if (!has) jump.selectedIndex = -1;
      }
      var shownYears = 0;
      yearItems.forEach(function (li) { var on = num(li, 'data-y') === year; li.hidden = !on; if (on) shownYears++; });
      if (yearbox) yearbox.hidden = !shownYears;
      var byDay = {};
      var shown = 0, inThisYear = 0;
      items.forEach(function (li) {
        var on = inYear(li);
        if (on) {
          inThisYear++;
          var key = li.getAttribute('data-m') + '-' + li.getAttribute('data-d');
          (byDay[key] = byDay[key] || []).push(li.getAttribute('data-kind'));
        }
        if (on && picked) on = num(li, 'data-m') === picked.m && num(li, 'data-d') === picked.d;
        li.hidden = !on;
        if (on) shown++;
      });
      dayButtons.forEach(function (b) {
        var m = b.getAttribute('data-m'), d = b.getAttribute('data-d');
        var kinds = byDay[m + '-' + d] || [];
        var dots = b.querySelector('.year-calendar__dots');
        var seen = {}, htmlDots = '';
        kinds.forEach(function (k) { if (!seen[k]) { seen[k] = 1; htmlDots += '<span class="year-calendar__dot" data-kind="' + k + '"></span>'; } });
        dots.innerHTML = htmlDots;
        b.classList.toggle('has-items', kinds.length > 0);
        var on = picked && String(picked.m) === m && String(picked.d) === d;
        if (on) b.setAttribute('aria-pressed', 'true'); else b.removeAttribute('aria-pressed');
        var month = b.closest('[data-yc-month]');
        b.setAttribute('aria-label', monthName(month) + ' ' + d + ', ' + weekdayName(month, parseInt(b.getAttribute('data-col'), 10)) +
          (kinds.length ? ': ' + kinds.length + ' ' + countWord : ''));
      });
      if (tAll) tAll.hidden = true;
      if (tYear) tYear.hidden = !!picked;
      if (tDay) {
        tDay.hidden = !picked;
        if (picked) {
          var mo = months[picked.m - 1];
          var btn = root.querySelector('.year-calendar__day[data-m="' + picked.m + '"][data-d="' + picked.d + '"]');
          tDay.textContent = monthName(mo) + ' ' + picked.d + ', ' + weekdayName(mo, parseInt(btn.getAttribute('data-col'), 10)) + ' · ' + era(year);
          var e = earthFor(mo, picked.d);
          if (earth) earth.hidden = !e;
          if (earthDate) earthDate.textContent = e;
        } else if (earth) earth.hidden = true;
      }
      if (tools) tools.hidden = !picked;
      if (noneDay) noneDay.hidden = !(picked && !shown);
      if (noneYear) noneYear.hidden = !(!picked && !inThisYear);
    }
    function show(y) { year = y; picked = null; root.setAttribute('data-year', y); draw(); }
    function pick(m, d, quiet) {
      picked = { m: m, d: d };
      draw();
      root.dispatchEvent(new CustomEvent('year-calendar:day', { bubbles: true, detail: { year: year, month: m, day: d } }));
      if (!quiet && title) { title.focus({ preventScroll: true }); list.scrollIntoView({ block: 'nearest' }); }
    }
    function whole() { picked = null; draw(); }

    dayButtons.forEach(function (b) {
      b.addEventListener('click', function () { pick(parseInt(b.getAttribute('data-m'), 10), parseInt(b.getAttribute('data-d'), 10)); });
    });
    all(root, '[data-yc-step]').forEach(function (b) {
      b.addEventListener('click', function () { show(year + parseInt(b.getAttribute('data-yc-step'), 10)); });
    });
    if (jump) jump.addEventListener('change', function () { if (jump.value !== '') show(parseInt(jump.value, 10)); });
    var w = root.querySelector('[data-yc-whole]');
    if (w) w.addEventListener('click', whole);

    all(root, '.year-calendar__bar, .year-calendar__legend, [data-yc-months]').forEach(function (el) { el.hidden = false; });
    root.classList.add('year-calendar--ready');
    root.yearCalendar = { show: show, pick: function (m, d) { pick(m, d, true); }, whole: whole };
    draw();
  }

  // a placeholder that fetches the calendar from its own page the first time it is on screen
  function lazy(box) {
    var a = box.querySelector('a[href]');
    if (!a || box.getAttribute('data-year-calendar-src') === 'done') return;
    function load() {
      if (box.getAttribute('data-year-calendar-src') === 'done') return;
      box.setAttribute('data-year-calendar-src', 'done');
      fetch(a.href, { credentials: 'same-origin' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
        .then(function (text) {
          var doc = new DOMParser().parseFromString(text, 'text/html');
          var cal = doc.querySelector('[data-year-calendar]');
          if (!cal) return;
          var node = document.importNode(cal, true);
          box.insertBefore(node, box.firstChild);
          init(node);
        }).catch(function () { box.setAttribute('data-year-calendar-src', ''); });
    }
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        if (entries.some(function (e) { return e.isIntersecting; })) { io.disconnect(); load(); }
      });
      io.observe(box);
    } else load();
  }

  function boot() {
    all(document, '[data-year-calendar]').forEach(init);
    all(document, '[data-year-calendar-src]').forEach(lazy);
  }
  window.YearCalendar = { init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
