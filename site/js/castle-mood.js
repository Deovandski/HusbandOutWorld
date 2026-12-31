// Today's Bahyum-meter (reusable component, issue #464; called Today's Castle Mood until 2026-12-23, and its files,
// classes and addresses still are, because other sites load them): the mood meter of Bahyum's Moody Castle, a small green wood
// sign with a black metal pointer in the bottom left corner of the page. Pressing it opens a bigger sign with today's
// status (Good Mood, Restless, Moody, Bad Mood or Furious), today's Vraki date and today's date on Earth. Made like the Time Keeper (site/js/time-keeper.js), from the lore: "a tracker is
// updated daily with how moody the castle is", "Today's Bahyum-meter" (World Lore › Land › Bahyum › Moody Castle).
//
// The same meter for everyone, everywhere: it goes by today's UTC date turned into a Vraki date, never the reader's
// clock or time zone, so it changes at midnight UTC. The steps (UTC date to Vraki date, then the mood) are at the top
// of tools/castle_mood.py, which the build uses for the same numbers; /data/castle-mood.json has them as data, with
// worked examples for checking a port.
//
// Usage: castle_mood_html(months, weekdays, colors=…, epoch=(2019, 1093), about=…, words=…) in tools/castle_mood.py writes
//   <div class="castle-mood" data-castle-mood-root data-epoch="2019,1093">
//     <button class="castle-mood__btn" aria-expanded="false" aria-controls="castle-mood-panel"> the small sign </button>
//     <div class="castle-mood__panel" id="castle-mood-panel" role="dialog" hidden>
//       … <div class="castle-mood__board"><h2>Today's Bahyum-meter</h2><svg class="castle-mood__dial">…</svg></div>
//       <p class="castle-mood__say"><a class="castle-mood__status" data-cm-name href="…" title="What each mood means"></a> <span data-cm-date></span></p>   (a <strong> without about)
//       <p class="castle-mood__earth" hidden><time data-cm-earth></time> <span translate="no">(UTC)</span></p>   (today's date on Earth, in the page's language; hidden while follow() shows another day)
//       <div data-cm-words hidden><span data-w="date">{weekday}, {year} A.G. {month} {day}</span></div>   (a div, not a <template>: translations skip those)
//       <ol class="castle-mood__names" hidden><li>Good Mood</li> …</ol>   (the bands' names, calmest first)
//       <ol class="castle-mood__months" hidden><li data-days="85">Asa</li> …</ol>
//       <ol class="castle-mood__weekdays" hidden><li>Freeday</li> …</ol>
//     </div></div>
// and the page loads this script and site/css/castle-mood.css. One per page. The months, weekdays and words are in
// the markup, so the website's translations reach them.
//
// ON ANOTHER SITE (no build step needed; the same way as the Time Keeper): the build publishes the finished meter as
// one piece of HTML, so a site copies two files (or reads them where they are) and writes one tag:
//
//   <link rel="stylesheet" href="castle-mood.css">
//   <div data-castle-mood-src="castle-mood.html"></div>
//   <script src="castle-mood.js"></script>
//
// The files: /data/castle-mood.html, /js/castle-mood.js and /css/castle-mood.css on www.husbandoutworld.com
// (/data/castle-mood-example.html shows it running; /data/castle-mood.<code>.html in each of the website's languages).
// The statuses' letterings are in /fonts/castle-mood/: copy that folder too, to ../fonts/castle-mood/ from the stylesheet.
// Only load it from a site you trust: its HTML goes into the page as it is. Options on the tag:
//   data-place="inline"              the sign sits where the tag is, in the page's flow, not in the corner
//   data-panel="above"               the panel opens right above the sign, not in the corner or under it
// A page drawn by script calls CastleMood.mountAll(container) after adding the tag, or CastleMood.load(el, url),
// which returns a promise; the tag then gets the event "castle-mood:ready".
//
// Options (data attributes on the .castle-mood):
//   data-epoch="2019,1093"           the Earth year that lines up day by day with that Vraki year (A.G.)
//   data-place="inline", data-panel="above"    as above
// Set by the script: data-band="1" to "5" on the .castle-mood, and data-status on the status, which picks its lettering
//   in castle-mood.css. A status with a link goes to "#status-<n>" on that page, and any [data-cm-row="<n>"] on the page
//   that is today's gets the class is-today and shows its [data-cm-today] (the page is build() in tools/castle_mood.py).
// From anywhere on the page:
//   window.CastleMood.vraki(date)    a Date (its UTC day) as {year, month, name, day, doy, weekday}
//   window.CastleMood.mood(date)     {mood (0 calmest to 1 worst), band (1 to the number of bands), name, vraki, said (its Vraki date in words)}
//   window.CastleMood.earth(date, short)    a Date's UTC day in words, in the page's language (short: the month and the day only)
//   window.CastleMood.open(), .close()
//   window.CastleMood.follow({year: 1039, doy: 100})    a site with a calendar of its own (a map's, a game's): the sign
//                                    shows the mood of that Vraki day (doy counts from 1) until the next follow().
//                                    follow(null) goes back to today's.
// Privacy: it reads the device's date and nothing else. Nothing is saved and nothing is sent.
// Theme: --castle-mood-bg, --castle-mood-ink, --castle-mood-line, --castle-mood-accent, --castle-mood-muted,
//   --castle-mood-link, --castle-mood-size (the small sign's width), --castle-mood-gap (its distance from the corner),
//   --castle-mood-wood (the board's green), --castle-mood-paint (the letters on it). See castle-mood.css.
// Each status's lettering uses a font from site/fonts/castle-mood/ (all SIL OFL 1.1), downloaded only when that status
//   is on screen; without it a system font stands in.
// Accessible: the sign is a button that says expanded or collapsed and names today's band; the panel is a labelled
//   dialog that takes focus, closes with Escape or a press outside it and hands focus back. Reduced motion: the
//   pointer doesn't swing, it is simply where it belongs, and its section doesn't flash.
(function () {
  'use strict';
  var current = null;
  var LENGTH = 365, WEEK = 5;
  var own = null;   // follow(): the page's own Vraki day; null is today's

  function lowbias32(x) {
    x = x >>> 0;
    x ^= x >>> 16; x = Math.imul(x, 0x7feb352d) >>> 0;
    x ^= x >>> 15; x = Math.imul(x, 0x846ca68b) >>> 0;
    x ^= x >>> 16;
    return x >>> 0;
  }
  // a UTC day as a Vraki date (the steps: the top of tools/castle_mood.py)
  function vraki(date, months, weekdays, epoch) {
    var d = date || new Date();
    var y = d.getUTCFullYear();
    var doy = Math.round((Date.UTC(y, d.getUTCMonth(), d.getUTCDate()) - Date.UTC(y, 0, 1)) / 86400000) + 1;
    var leap = (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
    if (leap && doy >= 60) doy -= 1;   // February 29 is February 28's day
    return dated(epoch[1] + (y - epoch[0]), doy, months, weekdays);
  }
  // a day of a Vraki year (1 to 365) with its month and weekday
  function dated(year, doy, months, weekdays) {
    var left = doy;
    for (var i = 0; i < months.length; i++) {
      if (left <= months[i].days) {
        return { year: year, month: i + 1, name: months[i].name, day: left, doy: doy,
                 weekday: weekdays.length ? weekdays[(doy - 1) % weekdays.length] : '' };
      }
      left -= months[i].days;
    }
    return null;
  }
  // a date on Earth in words, in UTC like the Vraki date, in the page's language (Thai's own calendar and Arabic's own
  // digits are left out, so the year and the digits match the Vraki date's)
  function earth(date, short) {
    var form = { month: short ? 'short' : 'long', day: 'numeric', timeZone: 'UTC', calendar: 'gregory', numberingSystem: 'latn' };
    if (!short) form.year = 'numeric';
    try { return new Intl.DateTimeFormat(document.documentElement.lang || 'en', form).format(date); }
    catch (e) { return date.toISOString().slice(short ? 5 : 0, 10); }
  }
  function mood(v, bands) {
    var day = v.year * LENGTH + (v.doy - 1);
    var k = Math.floor(day / WEEK), f = (day - k * WEEK) / WEEK;
    var a = lowbias32(k) / 4294967296, b = lowbias32(k + 1) / 4294967296;
    var m = a + (b - a) * f * f * (3 - 2 * f);
    return { mood: m, band: Math.min(bands, Math.floor(m * bands) + 1), vraki: v };
  }

  function setup(root) {
    if (root.castleMood) return root.castleMood;
    if (current) return null;   // one per page
    var btn = root.querySelector('.castle-mood__btn');
    var panel = root.querySelector('.castle-mood__panel');
    if (!btn || !panel) return null;
    var months = Array.prototype.map.call(root.querySelectorAll('.castle-mood__months li'), function (li) {
      return { name: li.textContent.trim(), days: parseInt(li.getAttribute('data-days'), 10) };
    });
    var weekdays = Array.prototype.map.call(root.querySelectorAll('.castle-mood__weekdays li'), function (li) { return li.textContent.trim(); });
    var epoch = (root.getAttribute('data-epoch') || '2019,1093').split(',').map(Number);
    var bands = root.querySelector('.castle-mood__bands') ? root.querySelector('.castle-mood__bands').children.length : 5;
    var tpl = root.querySelector('[data-cm-words]');
    function word(name, fallback) {
      var el = tpl && (tpl.content || tpl).querySelector('[data-w="' + name + '"]');
      return el ? el.textContent : fallback;
    }
    var label = btn.getAttribute('aria-label') || '';
    var names = Array.prototype.map.call(root.querySelectorAll('.castle-mood__names li'), function (li) { return li.textContent.trim(); });
    var elName = root.querySelector('[data-cm-name]');
    var elDate = root.querySelector('[data-cm-date]');
    var elEarth = root.querySelector('[data-cm-earth]');
    var about = elName && elName.getAttribute('href');   // the page that explains the statuses
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var opener = null, shown = null, timer = null;

    function fill(s, map) { return s.replace(/\{(\w+)\}/g, function (all, k) { return k in map ? map[k] : all; }); }
    function said(v) {   // a Vraki date in words
      return fill(word('date', '{weekday}, {year} A.G. {month} {day}'), { weekday: v.weekday, year: v.year, month: v.name, day: v.day });
    }
    function today() {
      var v = own ? dated(own.year, own.doy, months, weekdays) : vraki(new Date(), months, weekdays, epoch);
      return v ? mood(v, bands) : null;
    }
    // data-panel="above": the panel opens right above the sign, wherever it sits, and never past the window's edges
    function place() {
      if (root.getAttribute('data-panel') !== 'above' || panel.hidden) return;
      var r = btn.getBoundingClientRect(), gap = 8, full = document.documentElement.clientWidth;
      var room = r.top - 2 * gap, over = room < 280;   // too little room above it: use the window's height
      var s = panel.style;
      s.position = 'fixed'; s.top = 'auto'; s.right = 'auto';
      s.bottom = (over ? gap : window.innerHeight - r.top + gap) + 'px';
      s.maxHeight = (over ? window.innerHeight - 2 * gap : room) + 'px';
      s.left = '0px';
      s.left = Math.max(gap, Math.min(r.left, full - panel.offsetWidth - gap)) + 'px';
    }
    function follows(on) {   // only while the panel is open
      var f = on ? 'addEventListener' : 'removeEventListener';
      window[f]('resize', place); window[f]('scroll', place, true);
    }
    function draw(swing) {
      var t = today();
      if (!t) return;
      var key = t.vraki.year + ':' + t.vraki.doy;
      var angle = -90 + 180 * t.mood;
      Array.prototype.forEach.call(root.querySelectorAll('.castle-mood__pointer'), function (p) {
        if (swing && !reduce) {
          p.style.transition = 'none';
          p.style.transform = 'rotate(-90deg)';
          void p.getBoundingClientRect();
          p.style.transition = '';
        }
        p.style.transform = 'rotate(' + angle.toFixed(2) + 'deg)';
      });
      Array.prototype.forEach.call(root.querySelectorAll('[data-cm-band]'), function (b) {
        b.classList.toggle('is-now', +b.getAttribute('data-cm-band') === t.band);
      });
      var name = names[t.band - 1] || '';
      if (elName) {
        elName.textContent = name; elName.hidden = !name;
        elName.setAttribute('data-status', t.band);
        if (about) elName.setAttribute('href', about + '#status-' + t.band);
      }
      Array.prototype.forEach.call(document.querySelectorAll('[data-cm-row]'), function (row) {   // today's row on that page
        var now = +row.getAttribute('data-cm-row') === t.band, tag = row.querySelector('[data-cm-today]');
        row.classList.toggle('is-today', now);
        if (tag) tag.hidden = !now;
      });
      if (elDate) elDate.textContent = said(t.vraki);
      if (elEarth) {   // today's date on Earth, only while the line above it is today's
        var now = new Date();
        elEarth.textContent = earth(now);
        elEarth.setAttribute('datetime', now.toISOString().slice(0, 10));
        elEarth.parentNode.hidden = !!own;
      }
      btn.setAttribute('aria-label', name ? label + ': ' + name : label);
      root.setAttribute('data-band', t.band);
      shown = key;
    }
    function open(from) {
      opener = from || document.activeElement;
      panel.hidden = false;
      btn.setAttribute('aria-expanded', 'true');
      draw(true);
      place();
      follows(true);
      var c = panel.querySelector('.castle-mood__close');
      if (c) c.focus({ preventScroll: true });
    }
    function close(refocus) {
      if (panel.hidden) return;
      panel.hidden = true;
      btn.setAttribute('aria-expanded', 'false');
      follows(false);
      if (refocus !== false && opener && opener.focus && document.contains(opener)) opener.focus({ preventScroll: true });
      opener = null;
    }
    btn.addEventListener('click', function () { if (panel.hidden) open(btn); else close(); });
    var x = panel.querySelector('.castle-mood__close');
    if (x) x.addEventListener('click', function () { close(); });
    if (about) elName.addEventListener('click', function () { close(false); });   // already on that page: out of the way of the row it goes to
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !panel.hidden) { e.stopPropagation(); close(); }
    });
    document.addEventListener('click', function (e) {
      if (!panel.hidden && !root.contains(e.target)) close(false);
    });
    // the day changes at midnight UTC: look once a minute (a page left open overnight moves on by itself)
    function look() {
      var t = today();
      if (t && t.vraki.year + ':' + t.vraki.doy !== shown) draw(false);
    }
    timer = setInterval(look, 60000);

    if (root.getAttribute('data-place') === 'inline') root.classList.add('castle-mood--inline');
    draw(false);
    root.classList.add('castle-mood--ready');
    current = root.castleMood = {
      open: function () { open(); }, close: close, look: look,
      vraki: function (date) { return vraki(date || new Date(), months, weekdays, epoch); },
      mood: function (date) {
        var v = vraki(date || new Date(), months, weekdays, epoch);
        if (!v) return null;
        var r = mood(v, bands);
        r.name = names[r.band - 1] || null;
        r.said = said(v);
        return r;
      }
    };
    return current;
  }

  // ---- a meter published as one piece of HTML, loaded into a tag (see "ON ANOTHER SITE" at the top)
  function load(el, url) {
    if (el.castleMoodLoading) return el.castleMoodLoading;
    el.castleMoodLoading = fetch(url).then(function (r) {
      if (!r.ok) throw new Error('Castle Mood: ' + url + ' answered ' + r.status);
      return r.text();
    }).then(function (text) {
      var found = new DOMParser().parseFromString(text, 'text/html').querySelector('[data-castle-mood-root]');
      if (!found) throw new Error('Castle Mood: no meter in ' + url);
      if (current) throw new Error('Castle Mood: this page already has one');
      var root = document.importNode(found, true);
      ['data-place', 'data-panel'].forEach(function (a) { if (el.hasAttribute(a)) root.setAttribute(a, el.getAttribute(a)); });
      el.textContent = '';
      el.appendChild(root);
      el.castleMood = setup(root);
      el.dispatchEvent(new CustomEvent('castle-mood:ready', { bubbles: true }));
      return el.castleMood;
    });
    el.castleMoodLoading.catch(function () { el.castleMoodLoading = null; });
    return el.castleMoodLoading;
  }
  function mountAll(container) {
    var within = container || document;
    var root = within.querySelector('[data-castle-mood-root]');
    if (root) setup(root);
    var el = within.querySelector('[data-castle-mood-src]');
    if (el && !current && !el.castleMood) load(el, el.getAttribute('data-castle-mood-src')).catch(function (e) { if (window.console) console.warn(e.message); });
  }
  window.CastleMood = {
    open: function () { if (current) current.open(); },
    close: function () { if (current) current.close(); },
    vraki: function (date) { return current ? current.vraki(date) : null; },
    mood: function (date) { return current ? current.mood(date) : null; },
    earth: function (date, short) { return earth(date || new Date(), short); },
    follow: function (day) {
      own = day && day.year >= 0 && day.doy >= 1 && day.doy <= LENGTH ? { year: Math.floor(day.year), doy: Math.floor(day.doy) } : null;
      if (current) current.look();
    },
    setup: setup, load: load, mountAll: mountAll
  };

  function begin() { mountAll(document); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', begin);
  else begin();
})();
