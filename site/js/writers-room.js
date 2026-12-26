// The Writers' Room (/writers-room/): the course's "Copy the sheet" button. Its words are in the button, so they are
// translated. (The switches are pick-one.js, the graph is line-chart.js, the question at the door is in app.js.)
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
