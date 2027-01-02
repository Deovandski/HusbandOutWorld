// #HusbandOutWorld website: mode switch, reading settings, search. (Pictures: site/js/photo-viewer.js.)
(function () {
  'use strict';
  var root = document.documentElement;
  var KEY = 'hoow';
  var BASE = root.dataset.base || '';  // e.g. "/HusbandOutWorld" on a GitHub project page
  var LANG = root.dataset.lang || '';   // "" on English pages, "ja", "pt", ... on translated ones
  var LP = LANG ? '/' + LANG : '';      // the language's address prefix

  function load() { try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { return {}; } }
  function save(patch) {
    var s = load();
    for (var k in patch) s[k] = patch[k];
    try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* private mode: settings last for this page only */ }
  }

  // ---------- Public / Behind The Scenes
  var sw = document.querySelector('.mode-switch');
  var dialog = document.getElementById('spoiler-dialog');
  function setMode(mode) {
    root.dataset.mode = mode;
    save({ mode: mode });
    if (sw) sw.setAttribute('aria-checked', mode === 'bts' ? 'true' : 'false');
    document.dispatchEvent(new CustomEvent('modechange'));
  }
  // askBts('room', href): the same question with The Writers' Room's own line and button; yes also opens href, if any
  var goTo = '';
  function yes() { setMode('bts'); if (goTo) location.href = goTo; }
  function askBts(about, href) {
    goTo = href || '';
    if (!dialog || typeof dialog.showModal !== 'function') {
      if (window.confirm('Ready for spoilers? Behind The Scenes shows the author\'s full notes.')) yes();
      return;
    }
    dialog.querySelectorAll('[data-ask]').forEach(function (el) { el.hidden = el.dataset.ask !== (about || 'mode'); });
    dialog.returnValue = '';
    dialog.showModal();
  }
  if (dialog) dialog.addEventListener('close', function () { if (dialog.returnValue === 'ok') yes(); });
  if (sw) {
    sw.setAttribute('aria-checked', root.dataset.mode === 'bts' ? 'true' : 'false');
    sw.addEventListener('click', function () { root.dataset.mode === 'bts' ? setMode('public') : askBts(); });
  }
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-go-bts]');
    if (t) { e.preventDefault(); askBts(t.dataset.goBts); }
    // The Writers' Room's link in the header shows in Public too, and asks before it switches. Opened in a new tab
    // instead (Ctrl, middle button), the page asks by itself, below.
    var door = e.target.closest('a[data-ask-bts]');
    if (door && root.dataset.mode !== 'bts' && !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.altKey) { e.preventDefault(); askBts('room', door.href); }
  });
  if (document.querySelector('[data-ask-on-open]') && root.dataset.mode !== 'bts') askBts('room');
  // a link ending in ?mode=bts (e.g. from the Blog) opens its page and offers Behind The Scenes
  if (/(^|[?&])mode=bts(&|$)/.test(location.search.slice(1)) && root.dataset.mode !== 'bts') {
    try { history.replaceState(null, '', location.pathname + location.hash); } catch (e) { /* old browsers */ }
    askBts();
  }

  // ---------- reading settings
  var sd = document.getElementById('settings-dialog');
  var sb = document.querySelector('.settings-btn');
  if (sb && sd) sb.addEventListener('click', function () { sd.showModal(); });
  // ---------- language: the same page in another language (the choice is remembered)
  // The whole address, because at a domain root a path like //example.org/ would lead to another site.
  function langHref(code) {
    var path = location.pathname.slice(BASE.length);
    // Go by the address, not the page: offline, a translated address can show its English copy (#514).
    var first = path.split('/')[1];
    if (first && (first === LANG || (root.dataset.langs || '').split(' ').indexOf(first) >= 0)) path = path.slice(first.length + 1);
    return location.origin + BASE + (code === 'en' ? '' : '/' + encodeURIComponent(code)) + path + location.search + location.hash;
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-lang-switch]');
    if (a) { e.preventDefault(); save({ lang: a.dataset.langSwitch }); location.href = langHref(a.dataset.langSwitch); }
  });
  if (sd) {
    var s = load();
    sd.querySelectorAll('[data-setting]').forEach(function (el) {
      var k = el.dataset.setting;
      if (k === 'lang') {
        el.value = LANG || 'en';
        el.addEventListener('change', function () { save({ lang: el.value }); location.href = langHref(el.value); });
        return;
      }
      if (k === 'vraki' && LANG) { el.checked = false; el.disabled = true; return; }  // the Vraki script spells English letters
      if (k === 'theme') el.value = root.dataset.theme || 'dark';
      if (k === 'size') el.value = s.size || 18;
      if (k === 'vraki') el.checked = root.classList.contains('vraki');
      el.addEventListener('input', function () {
        if (k === 'theme') { root.dataset.theme = el.value; save({ theme: el.value }); }
        if (k === 'size') { root.style.setProperty('--fs', el.value + 'px'); save({ size: +el.value }); }
        if (k === 'vraki') { root.classList.toggle('vraki', el.checked); save({ vraki: el.checked }); }
      });
    });
  }

  // ---------- current nav item: marked at build time (src/components/NavMenu.astro, #155)

  // ---------- photo viewer: site/js/photo-viewer.js (every picture opens bigger)

  // ---------- list filter (glossary)
  document.querySelectorAll('input[data-filter]').forEach(function (inp) {
    inp.addEventListener('input', function () {
      var q = inp.value.trim().toLowerCase();
      document.querySelectorAll(inp.dataset.filter).forEach(function (li) {
        li.style.display = !q || li.textContent.toLowerCase().indexOf(q) >= 0 ? '' : 'none';
      });
    });
  });

  // ---------- search
  var box = document.getElementById('search-page-input');
  var list = document.getElementById('search-results');
  if (box && list) {
    var data = null;
    var q0 = new URLSearchParams(location.search).get('q') || '';
    box.value = q0;
    // Its words are in the page (.search-words), so the translations reach them.
    var word = function (k) { var el = document.querySelector('.search-words [data-k="' + k + '"]'); return el ? el.textContent : ''; };
    var get = function (name) { return fetch(BASE + '/data/' + name, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); };
    var loading = null, failed = false;
    var getIndex = function () {   // the index in this page's language, or the English one
      if (loading) return;
      failed = false;
      loading = (LANG ? get('search.' + LANG + '.json').catch(function () { return get('search.json'); }) : get('search.json'))
        .then(function (d) { data = d; }, function () { failed = true; loading = null; }).then(run);
    };
    getIndex();
    box.addEventListener('input', function () { getIndex(); run(); });
    document.addEventListener('modechange', run);
    function esc(s) { return String(s || '').replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
    // About 220 letters of the text around the first word found in it ('' when none is).
    function preview(text, words) {
      var low = text.toLowerCase(), at = -1;
      words.forEach(function (w) { var i = low.indexOf(w); if (i >= 0 && (at < 0 || i < at)) at = i; });
      if (at < 0) return '';
      var from = at < 160 ? 0 : text.lastIndexOf(' ', at - 60) + 1 || at - 60;
      return (from ? '…' : '') + text.slice(from, from + 220) + (from + 220 < text.length ? '…' : '');
    }
    function run() {
      if (!data) {
        list.innerHTML = '';
        if (failed) { var no = document.createElement('li'); no.className = 'muted'; no.textContent = word('failed'); list.appendChild(no); }
        return;
      }
      var q = box.value.trim().toLowerCase();
      var bts = root.dataset.mode === 'bts';
      list.innerHTML = '';
      if (q.length < (/[^\u0000-\u2fff]/.test(q) ? 1 : 2)) return;   // one Chinese, Japanese or Korean character can be a word
      var words = q.split(/\s+/);
      var hits = [];
      data.forEach(function (it) {
        if (it.b && !bts) return;
        var title = ((it.t || '') + (it.e ? ' ' + it.e : '')).toLowerCase();   // e: its English title, on a translated page
        var text = ((it.x || '') + ' ' + (bts ? it.xb || '' : '')).toLowerCase();
        var score = 0;
        for (var i = 0; i < words.length; i++) {
          var w = words[i];
          if (title.indexOf(w) >= 0) score += (it.t || '').toLowerCase() === q || (it.e || '').toLowerCase() === q ? 20 : 6;
          else if (text.indexOf(w) >= 0) score += 1;
          else return;
        }
        hits.push([score, it]);
      });
      hits.sort(function (a, b) { return b[0] - a[0]; });
      hits.slice(0, 60).forEach(function (h) {
        var it = h[1];
        var li = document.createElement('li');
        var snippet = preview(it.x || '', words) || (bts && preview(it.xb || '', words)) || (it.x || (bts ? it.xb : '') || '').slice(0, 220);
        li.innerHTML = '<a href="' + esc(BASE + LP + it.u) + '">' + esc(it.t) + '</a> <span class="sr-sec">' + esc(it.s) + '</span>' +
          (it.b ? '<span class="sr-bts">' + esc(word('bts')) + '</span>' : '') + '<br><span class="muted">' + esc(snippet) + '</span>';
        list.appendChild(li);
      });
      if (!hits.length) { var li = document.createElement('li'); li.className = 'muted'; li.textContent = word(bts ? 'none' : 'nonePublic'); list.appendChild(li); }
    }
  }
})();

// ---------- Vraki scribe (Vraki Language page): English in, Vraki typeface out
(function () {
  var inp = document.getElementById('scribe-in'), out = document.getElementById('scribe-out');
  if (!inp || !out) return;
  function write() { out.textContent = inp.value || ' '; }
  inp.addEventListener('input', write);
  write();
})();
