// Tree grid (reusable component): a grid whose rows are grouped under a title row that opens and closes them (a tree),
// with tabs above it when there is more than one grid. Made for the Story Chronology (#202): a tab per volume, a
// group per chapter, a row per sub.
//
// Usage: tree_grid_html(uid, tabs, current=…, label=…, legend=…, words=…, open=…) in tools/chronology.py writes
//   <div class="tree-grid" id="chrono" data-tree-grid data-current="vol-2">
//     <div class="tree-grid__bar" hidden>
//       <div class="tree-grid__tabs" role="tablist"><button role="tab" data-tab="vol-1">Vol 1</button> …</div>
//       <div class="tree-grid__tools"><button data-tree-grid-all="open">Expand all</button> …</div></div>
//     <ul class="tree-grid__legend"><li class="tree-grid__key" data-kind="dark">…</li></ul>
//     <section class="tree-grid__panel" data-tab="vol-1"><h3 class="tree-grid__title">…</h3>
//       <div class="tree-grid__scroll"><table class="tree-grid__table"><thead>…</thead>
//         <tbody class="tree-grid__group"><tr class="tree-grid__parent"><th colspan="7">
//             <span class="tree-grid__head"><span data-tree-grid-toggle>… Prologue</span><span class="tree-grid__sum">2 subs</span></span></th></tr>
//           <tr class="tree-grid__row" data-kind="dark"><td>1</td> …</tr></tbody> …</table></div></section> …
//     <section class="tree-grid__panel" data-tab="calendar"><h3 …>…</h3><div class="tree-grid__free">any markup</div></section>
//   </div>
// and the page loads this script and site/css/tree-grid.css. Several on one page work.
//
// Options (data attributes on the .tree-grid):
//   data-current="<tab id>"   the tab shown first (default: the first one)
//   data-start="closed"       every group starts closed (default: open)
// Rows: data-kind="dark" | "muted" shades a row like the legend entry of the same kind. A cell can hold a
//   <button class="tree-grid__cell-btn" …> with its own data attributes, for another script to act on (the Story
//   Chronology's Time cells open the Time Keeper this way); this script doesn't touch them.
// From outside: el.treeGrid.show('<tab id>'), el.treeGrid.setAll(true | false), and a bubbling "tree-grid:tab" event
//   (detail: the tab id) when the reader changes tab.
// Theme: --tree-grid-line, --tree-grid-head, --tree-grid-accent, --tree-grid-muted, --tree-grid-dark,
//   --tree-grid-dark-ink, --tree-grid-shade (see tree-grid.css).
// Accessible: the tabs are a tablist (Left/Right/Home/End move between them); each group's title is a button that
//   says expanded or collapsed; on a narrow screen each row becomes a small card with its column names. Without
//   JavaScript every grid is shown, one after the other, fully open. Reduced motion: the chevron doesn't animate.
(function () {
  function init(root) {
    if (root.treeGrid) return;
    var bar = root.querySelector(':scope > .tree-grid__bar');
    var tabs = Array.prototype.slice.call(root.querySelectorAll(':scope > .tree-grid__bar [role="tab"]'));
    var panels = Array.prototype.slice.call(root.querySelectorAll(':scope > .tree-grid__panel'));
    var rtl = getComputedStyle(root).direction === 'rtl';

    function groups(scope) {
      return Array.prototype.slice.call((scope || root).querySelectorAll('.tree-grid__group'));
    }
    function setGroup(g, open) {
      if (open) g.removeAttribute('data-closed'); else g.setAttribute('data-closed', '');
      var b = g.querySelector('.tree-grid__toggle');
      if (b) b.setAttribute('aria-expanded', open ? 'true' : 'false');
    }
    function current() {
      return panels.filter(function (p) { return !p.hidden; })[0] || panels[0];
    }
    function show(id, focus) {
      var hit = panels.filter(function (p) { return p.getAttribute('data-tab') === id; })[0] || panels[0];
      if (!hit) return;
      panels.forEach(function (p) { p.hidden = p !== hit; });
      tabs.forEach(function (t) {
        var on = t.getAttribute('data-tab') === hit.getAttribute('data-tab');
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        if (on && focus) t.focus();
      });
      root.setAttribute('data-current', hit.getAttribute('data-tab'));
      // a tab without a grid (ready-made markup) has nothing to expand, and no shaded rows to explain
      var tree = !!hit.querySelector('.tree-grid__group');
      Array.prototype.slice.call(root.querySelectorAll(':scope > .tree-grid__bar .tree-grid__tools, :scope > .tree-grid__legend'))
        .forEach(function (el) { el.hidden = !tree; });
    }
    function setAll(open) {
      groups(current()).forEach(function (g) { setGroup(g, open); });
    }

    // each group's title becomes a real button
    groups().forEach(function (g, i) {
      var span = g.querySelector('[data-tree-grid-toggle]');
      if (!span) return;
      var b = document.createElement('button');
      b.type = 'button';
      b.className = span.className;
      while (span.firstChild) b.appendChild(span.firstChild);
      span.parentNode.replaceChild(b, span);
      var rows = Array.prototype.slice.call(g.querySelectorAll('.tree-grid__row'));
      rows.forEach(function (r, n) { if (!r.id) r.id = root.id + '-r' + i + '-' + n; });
      b.setAttribute('aria-controls', rows.map(function (r) { return r.id; }).join(' '));
      b.addEventListener('click', function () { setGroup(g, g.hasAttribute('data-closed')); });
      setGroup(g, root.getAttribute('data-start') !== 'closed');
    });

    // every cell learns its column's name, for the card layout on a narrow screen (the names are already translated)
    Array.prototype.slice.call(root.querySelectorAll('.tree-grid__table')).forEach(function (table) {
      var heads = Array.prototype.slice.call(table.querySelectorAll('thead th')).map(function (th) { return th.textContent.trim(); });
      Array.prototype.slice.call(table.querySelectorAll('.tree-grid__row')).forEach(function (tr) {
        var col = 0;
        Array.prototype.slice.call(tr.children).forEach(function (td) {
          td.setAttribute('data-label', heads[col] || '');
          col += td.colSpan || 1;
        });
      });
    });

    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () {
        show(t.getAttribute('data-tab'));
        root.dispatchEvent(new CustomEvent('tree-grid:tab', { bubbles: true, detail: t.getAttribute('data-tab') }));
      });
      t.addEventListener('keydown', function (e) {
        var step = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (rtl) step = -step;
        var to = e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : step ? (i + step + tabs.length) % tabs.length : -1;
        if (to < 0) return;
        e.preventDefault();
        show(tabs[to].getAttribute('data-tab'), true);
        root.dispatchEvent(new CustomEvent('tree-grid:tab', { bubbles: true, detail: tabs[to].getAttribute('data-tab') }));
      });
    });
    Array.prototype.slice.call(root.querySelectorAll('[data-tree-grid-all]')).forEach(function (b) {
      b.addEventListener('click', function () { setAll(b.getAttribute('data-tree-grid-all') === 'open'); });
    });

    if (tabs.length) show(root.getAttribute('data-current') || '');
    if (bar) bar.hidden = false;
    root.classList.add('tree-grid--ready');
    root.treeGrid = { show: show, setAll: setAll };
  }

  function boot() {
    Array.prototype.slice.call(document.querySelectorAll('[data-tree-grid]')).forEach(init);
  }
  window.TreeGrid = { init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
