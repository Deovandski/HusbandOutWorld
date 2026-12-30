// Quiz card (reusable component): a multiple-choice quiz with a score card and a helper on the side. A game is a
// round of questions (10 by default), each with a few answers (4 by default). The helper (any picture or sprite)
// gives one freebie per game, narrowing the answers down to two, chats now and then, and after some answers shares
// a fun fact. The best score is saved in this browser. Ported from Deovandski/Deovandski
// (src/components/reusable/PhotoQuiz.astro, the Traveler tab's "Where in the World Was Deo?", #290) for #151, with
// the picture made optional so text questions work too.
//
// Usage: <QuizCard> (src/components/QuizCard.astro) writes
//   <div class="quiz-card" data-quiz-card data-rounds="10" data-choices="4" data-save="hoow-trivia" data-track-seen>
//     … the board, the score card, the helper button (its sprite inside) …
//     <div class="quiz-card__strings" hidden><span data-k="score">Score</span>…</div>   (every word it shows)
//     <ol class="quiz-card__bank" hidden>
//       <li data-answer="eiri" data-kind="character" data-img="/media/….webp" data-alt="…"></li>       (picture: answers
//                                                                    come from the pool below, the same kind)
//       <li data-more="/lore/fauna/#bagarisa"><p>Question?</p><ul><li data-right>Yes</li><li>No</li>…</ul></li>
//                                                                   (text: its own answers, one marked data-right)
//     </ol>
//     <ul class="quiz-card__answers" hidden><li data-key="eiri" data-kind="character" data-group="eiri">Eiri</li>…</ul>
//     <ul class="quiz-card__facts" hidden><li data-key="eiri">…</li></ul>
//     <ul class="quiz-card__chatter" hidden><li>Take your time.</li></ul>
//   </div>
// and the page loads this script and site/css/quiz-card.css. Several on one page work.
//
// Options (data attributes on .quiz-card):
//   data-rounds      questions per game (10). data-choices  answers per picture question (4).
//   data-save        local storage key for the best score ('' or none saves nothing). Only the score (and, with
//                    data-track-seen, which questions you've already had) is kept, in this browser; never sent.
//   data-track-seen  draw questions you haven't seen yet first, until you've seen them all. Each question's
//                    data-id says which one it is (without it, its place in the list).
// Picture questions ask the string "ask_<kind>"; wrong answers are the same kind as the right one, from other groups.
// Words: every word it shows is in the page (strings, answers, facts, chatter), so the translations reach them.
// The helper: while it talks, the helper button's first child gets data-awake="true" (sprites wake up).
// Summary: after loading and after each game it fires `fasttab:summary` ("Best {n} / {total}") for a FastTab around it.
// Accessible: answers are buttons, feedback and the helper's words are read out (aria-live), pictures have alt text.
// Theme: --quiz-accent, --quiz-good, --quiz-bad, --quiz-text, --quiz-muted, --quiz-card (see quiz-card.css).
(function () {
  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }

  Array.prototype.forEach.call(document.querySelectorAll('[data-quiz-card]'), function (root) {
    var $ = function (sel) { return root.querySelector(sel); };
    var ROUNDS = +root.getAttribute('data-rounds') || 10;
    var CHOICES = +root.getAttribute('data-choices') || 4;
    var KEY = root.getAttribute('data-save') || '';
    var TRACK = root.hasAttribute('data-track-seen');

    function msg(k, v) {
      var el = root.querySelector('.quiz-card__strings [data-k="' + k + '"]');
      var s = el ? el.textContent : k;
      return s.replace(/\{(\w+)\}/g, function (m, n) { return v && n in v ? v[n] : m; });
    }
    function load() { if (!KEY) return {}; try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
    function store(s) { if (!KEY) return; try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* private mode: lasts this visit */ } }

    var bank = Array.prototype.map.call(root.querySelectorAll('.quiz-card__bank > li'), function (li, i) {
      i = li.getAttribute('data-id') || i;
      if (li.hasAttribute('data-answer')) {
        return { i: i, answer: li.getAttribute('data-answer'), kind: li.getAttribute('data-kind') || '',
                 img: li.getAttribute('data-img') || '', alt: li.getAttribute('data-alt') || '', more: li.getAttribute('data-more') || '' };
      }
      var p = li.querySelector('p');
      return { i: i, text: p ? p.innerHTML : '', more: li.getAttribute('data-more') || '',
               options: Array.prototype.map.call(li.querySelectorAll('ul > li'), function (o) { return { html: o.innerHTML, right: o.hasAttribute('data-right') }; }) };
    });
    var answers = {};
    var byKind = {};
    Array.prototype.forEach.call(root.querySelectorAll('.quiz-card__answers > li'), function (li) {
      var a = { key: li.getAttribute('data-key'), kind: li.getAttribute('data-kind') || '', group: li.getAttribute('data-group') || li.getAttribute('data-key'), html: li.innerHTML };
      answers[a.key] = a;
      (byKind[a.kind] = byKind[a.kind] || []).push(a);
    });
    var facts = {};
    Array.prototype.forEach.call(root.querySelectorAll('.quiz-card__facts > li'), function (li) {
      (facts[li.getAttribute('data-key')] = facts[li.getAttribute('data-key')] || []).push(li.innerHTML);
    });
    var chatter = Array.prototype.map.call(root.querySelectorAll('.quiz-card__chatter > li'), function (li) { return li.innerHTML; });

    var roundEl = $('.quiz-card__round'), fig = $('.quiz-card__pic'), img = fig && fig.querySelector('img');
    var qEl = $('.quiz-card__q'), choicesEl = $('.quiz-card__choices'), feedback = $('.quiz-card__feedback');
    var moreEl = $('.quiz-card__more'), nextBtn = $('.quiz-card__next'), scoreEl = $('.quiz-card__score-n');
    var bestEl = $('.quiz-card__best'), helper = $('.quiz-card__helper'), hintEl = $('.quiz-card__hint');
    var bubble = $('.quiz-card__bubble'), board = $('.quiz-card__board'), end = $('.quiz-card__end');
    var endText = $('.quiz-card__end-text'), endVerdict = $('.quiz-card__end-verdict'), againBtn = $('.quiz-card__again');
    var sprite = helper && helper.firstElementChild;

    var game = null, sleepTimer = 0;

    function summary() {
      var s = load();
      root.dispatchEvent(new CustomEvent('fasttab:summary', { bubbles: true, detail: s.best ? msg('summary', { n: s.best, total: ROUNDS }) : '' }));
      if (bestEl) bestEl.textContent = s.best ? msg('best', { n: s.best }) : '';
    }
    function say(html) {
      if (!bubble) return;
      bubble.innerHTML = html;
      bubble.hidden = !html;
      if (sprite) sprite.setAttribute('data-awake', 'true');
      clearTimeout(sleepTimer);
      sleepTimer = setTimeout(function () { if (sprite) sprite.removeAttribute('data-awake'); }, 3200);
    }

    function draw() {
      var s = load(), seen = TRACK && Array.isArray(s.seen) ? s.seen : [];
      var fresh = bank.filter(function (q) { return seen.indexOf(q.i) < 0; });
      var pool = shuffle(fresh.length >= ROUNDS ? fresh : bank.slice());
      if (fresh.length < ROUNDS && fresh.length) pool = shuffle(fresh).concat(shuffle(bank.filter(function (q) { return seen.indexOf(q.i) >= 0; })));
      // picture questions: mix the kinds and never the same answer twice in a game
      var out = [], used = {};
      var kinds = {};
      pool.forEach(function (q) { (kinds[q.kind || ''] = kinds[q.kind || ''] || []).push(q); });
      var order = shuffle(Object.keys(kinds));
      while (out.length < Math.min(ROUNDS, bank.length) && order.length) {
        order = order.filter(function (k) { return kinds[k].length; });
        for (var i = 0; i < order.length && out.length < ROUNDS; i++) {
          var q = kinds[order[i]].shift();
          if (!q) continue;
          if (q.answer && used[q.answer]) continue;
          if (q.answer) used[q.answer] = true;
          out.push(q);
        }
      }
      return out;
    }
    function choicesFor(q) {
      if (q.options) return shuffle(q.options.map(function (o) { return { html: o.html, right: o.right }; }));
      var right = answers[q.answer];
      var others = shuffle((byKind[q.kind] || []).filter(function (a) { return a.group !== right.group; }));
      var picked = [], groups = {};
      for (var i = 0; i < others.length && picked.length < CHOICES - 1; i++) {
        if (groups[others[i].group]) continue;
        groups[others[i].group] = true;
        picked.push({ html: others[i].html, right: false });
      }
      picked.push({ html: right.html, right: true });
      return shuffle(picked);
    }

    function start() {
      game = { qs: draw(), n: 0, score: 0, freebie: true };
      end.hidden = true;
      board.hidden = false;
      if (hintEl) hintEl.textContent = msg('hintLeft');
      if (helper) helper.disabled = false;
      scoreEl.textContent = 0;
      show();
    }
    function show() {
      var q = game.qs[game.n];
      game.answered = false;
      roundEl.textContent = msg('round', { n: game.n + 1, total: game.qs.length });
      if (fig) {
        fig.hidden = !q.img;
        if (q.img) { img.src = q.img; img.alt = q.alt || msg('alt', { n: game.n + 1 }); }
      }
      qEl.innerHTML = q.options ? q.text : msg('ask_' + q.kind);
      feedback.textContent = '';
      feedback.className = 'quiz-card__feedback';
      moreEl.hidden = true;
      nextBtn.hidden = true;
      choicesEl.innerHTML = '';
      game.choices = choicesFor(q);
      game.choices.forEach(function (c, i) {
        var b = document.createElement('button');
        b.type = 'button';
        b.className = 'quiz-card__choice';
        b.innerHTML = c.html;
        b.addEventListener('click', function () { answer(i); });
        c.btn = b;
        choicesEl.appendChild(b);
      });
      if (helper) helper.disabled = !game.freebie;
      if (chatter.length && game.n > 0 && Math.random() < 0.3) say(pick(chatter));
    }
    function answer(i) {
      if (game.answered) return;
      game.answered = true;
      var q = game.qs[game.n], c = game.choices[i], right = game.choices.filter(function (x) { return x.right; })[0];
      game.choices.forEach(function (x) {
        x.btn.disabled = true;
        if (x.right) x.btn.classList.add('is-right');
      });
      var name = right.btn.textContent;
      if (c.right) { game.score++; feedback.textContent = msg('right', { answer: name }); feedback.classList.add('is-good'); }
      else { c.btn.classList.add('is-wrong'); feedback.textContent = msg('wrong', { answer: name }); feedback.classList.add('is-bad'); }
      scoreEl.textContent = game.score;
      if (q.more) { moreEl.hidden = false; var a = moreEl.querySelector('a'); a.href = q.more; }
      var f = q.answer && facts[q.answer];
      if (f && Math.random() < 0.6) say(pick(f));
      if (helper) helper.disabled = true;
      var last = game.n === game.qs.length - 1;
      nextBtn.textContent = msg(last ? 'finish' : 'next');
      nextBtn.hidden = false;
      nextBtn.focus({ preventScroll: true });
      if (TRACK) {
        var s = load();
        // Only questions still in the bank count (saves from before 2026-12-22 held their positions instead).
        s.seen = (Array.isArray(s.seen) ? s.seen : []).filter(function (id) { return bank.some(function (b) { return b.i === id; }); });
        if (s.seen.indexOf(q.i) < 0) s.seen.push(q.i);
        if (s.seen.length >= bank.length) s.seen = [];
        store(s);
      }
    }
    function next() {
      if (game.n < game.qs.length - 1) { game.n++; show(); qEl.focus({ preventScroll: true }); return; }
      board.hidden = true;
      end.hidden = false;
      var total = game.qs.length, sc = game.score, s = load();
      endText.textContent = msg('end', { score: sc, total: total });
      endVerdict.textContent = msg(sc === total ? 'endTop' : sc >= total * 0.7 ? 'endHigh' : sc >= total * 0.4 ? 'endMid' : 'endLow');
      s.played = (s.played || 0) + 1;
      if (!s.best || sc > s.best) s.best = sc;
      store(s);
      summary();
      againBtn.focus({ preventScroll: true });
    }
    function freebie() {
      if (!game || !game.freebie || game.answered) return;
      game.freebie = false;
      var wrong = shuffle(game.choices.filter(function (c) { return !c.right; }));
      wrong.slice(0, Math.max(0, game.choices.length - 2)).forEach(function (c) { c.btn.disabled = true; c.btn.classList.add('is-out'); });
      if (hintEl) hintEl.textContent = msg('hintUsed');
      helper.disabled = true;
      say(msg('freebie'));
      var first = game.choices.filter(function (c) { return !c.btn.disabled; })[0];
      if (first) first.btn.focus({ preventScroll: true });
    }

    nextBtn.addEventListener('click', next);
    againBtn.addEventListener('click', start);
    if (helper) helper.addEventListener('click', freebie);
    summary();
    if (bank.length) start();
  });
})();
