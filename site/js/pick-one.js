// PickOne (reusable component): a row of buttons where one is pressed, and only what belongs to it shows. For a switch
// between two versions of a text, tabs, or a picture and its thumbnails. HTML: pick_html() in tools/pick_one.py.
//
//   <div class="pick" role="group" aria-label="Which version to read" data-pick="version">
//     <button type="button" data-value="short" aria-pressed="true">Short version</button>
//     <button type="button" data-value="raw" aria-pressed="false">Raw notes</button>
//   </div>
//   <div data-pick-show="version:short">…</div>
//   <div data-pick-show="version:raw" hidden>…</div>
//
// - Several rows with the same data-pick name stay in step: pressing one changes them all, everywhere on the page, and
//   the row that was pressed stays where it is on the screen.
// - What a button shows can hold another picker's parts.
// - The page is written with the first choice showing, so nothing jumps when this script runs.
// It saves nothing and sends nothing. Styles are the page's own (.pick button[aria-pressed="true"]).
(function () {
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-pick] > button[data-value]');
    if (!btn) return;
    var name = btn.parentNode.dataset.pick, value = btn.dataset.value, top = btn.getBoundingClientRect().top;
    document.querySelectorAll('[data-pick="' + name + '"] > button').forEach(function (b) {
      b.setAttribute('aria-pressed', b.dataset.value === value ? 'true' : 'false');
    });
    document.querySelectorAll('[data-pick-show^="' + name + ':"]').forEach(function (part) {
      part.hidden = part.dataset.pickShow !== name + ':' + value;
    });
    window.scrollBy(0, btn.getBoundingClientRect().top - top);
  });
})();
