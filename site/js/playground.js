// The Playground page (#151): "Delete my saves" clears the games' saves in this browser (the keys in
// data-keys, listed in "saves" in content/site.json and named in PRIVACY.md), after a confirm. The site's own
// settings stay. Then it reloads (with #saves-deleted, so it can say so), and every game starts fresh.
(function () {
  var btn = document.querySelector('.playground-delete');
  if (!btn) return;
  var done = document.querySelector('.playground-deleted');
  var ask = document.querySelector('.playground-confirm');
  if (location.hash === '#saves-deleted') {
    if (done) done.hidden = false;
    history.replaceState(history.state, '', location.pathname + location.search);
  }
  btn.addEventListener('click', function () {
    if (!window.confirm(ask ? ask.textContent : 'Delete your saves?')) return;
    (btn.getAttribute('data-keys') || '').split(/\s+/).forEach(function (k) {
      if (!k) return;
      try { localStorage.removeItem(k); } catch (e) { /* private mode: nothing was saved */ }
    });
    location.hash = 'saves-deleted';
    location.reload();
  });
})();
