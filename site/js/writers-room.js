// The Writers' Room (/writers-room/): the course's "Copy the sheet" button. Its words are in the button, so they are
// translated. (The switches are pick-one.js, the graph is line-chart.js, the question at the door is in app.js.)
// The Bahyum-meter shows the day of the map with the year slider, once a second at most, so that it stays calm while the year plays.
(function () {
  var btn = document.querySelector('[data-room-copy]'), sheet = document.querySelector('[data-room-sheet]');
  if (!btn || !sheet) return;
  function say(k) { btn.querySelectorAll('[data-k]').forEach(function (s) { s.hidden = s.dataset.k !== k; }); }
  btn.addEventListener('click', function () {
    var text = Array.prototype.map.call(sheet.children, function (p) { return p.textContent; }).join('\n');
    var wait = navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject();
    wait.then(function () { say('copied'); }, function () { getSelection().selectAllChildren(sheet); say('failed'); })
      .then(function () { setTimeout(function () { say('copy'); }, 2500); });
  });
})();
(function () {
  var map = document.querySelector('[data-season-map]'), meter = window.CastleMood, wait = 0;
  var slide = map && map.querySelector('[data-season-day]');
  if (!meter || !slide || map.querySelector('.season-map__tools').hidden) return;   // without its controls the map has no day
  // in Public the page doesn't show the map, and the meter shows today
  function tell() { meter.follow(map.offsetParent ? { year: +map.dataset.year, doy: +slide.value + 1 } : null); }
  tell();
  new MutationObserver(tell).observe(document.documentElement, { attributes: true, attributeFilter: ['data-mode'] });
  map.addEventListener('season-map:day', function () {
    if (!wait) wait = setTimeout(function () { wait = 0; tell(); }, 1000);
  });
})();
