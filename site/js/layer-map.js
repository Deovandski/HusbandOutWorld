// Layer map (reusable component): a picture with layers to switch on and off, points that open a dialog, zoom, and
// an X/Y picker. Markup: layer_map_html() in tools/world_map.py. Styles: site/css/layer-map.css.
//
//   <div class="layer-map" data-layer-map data-w="4000" data-h="2000"> … </div>
//
// Everything it needs is in the markup:
//   data-layer-switch="id"  a checkbox; unchecked adds the class hide-<id> to the map, which hides [data-layer="id"]
//   data-class="name"       a checkbox that toggles a class on the map (e.g. another way to colour a layer)
//                          or a set of radio buttons (one name): the picked one's class is on, the others' off
//                          (the Danger types layer's Bandits / Hash / Nature, #426)
//   data-needs="id"         shown only while layer id is on
//   data-open="panel"       pressing it opens that panel in the dialog; with data-goto the map scrolls to it first
//   data-x / data-y         where it is, in the picture's own pixels (data-w × data-h)
//   data-fill="key"         inside a panel: filled from the pressed element's data-key (shared panels, like road circles)
//   data-pick="key"         inside a panel: of its [data-value] children, the one equal to the pressed element's data-key
//                          gets the class is-picked (the danger boxes and their words, #470); data-pick-any on a part
//                          hides it when nothing inside it was picked (a circle with no danger levels)
//   data-routes="a b"       on the pressed element: only the panel's [data-route] items listed here are shown
//   data-zoom="in|out|fit"  zoom buttons;  data-picker: the X/Y picker's checkbox
//   data-n="12"            a number it goes by, for el.layerMap.tag() below (the road circles carry theirs)
//   data-picker-line='"cx": {x}, "cy": {y}'   on the map: what the X/Y picker gives ({x} and {y} filled in); left out,
//                          a whole line for content/world-map.json's "places"
//   data-start="0.6,0.5"   on the map: where a phone's closer first view is centred, as fractions of the picture
//   the layer tree (#432): when the map's layers come in groups, layer_map_html() writes .layer-map__tree: groups and
//                          layers to switch, reorder (drag the grip, Alt+Up/Down, or the ⋯ menu; higher is drawn on top),
//                          make see-through, find, and keep (data-remember="key" on the map). On an upright phone it's a
//                          sheet that slides up from the bottom (to 80% of the screen); elsewhere under 1200px, a panel
//                          from the left with a tab
//   data-sub-open="name"   inside a panel: opens the sub map called name (a city map, issue #219). A sub map is another
//                          layer map in <dialog class="layer-map-sub" data-for="<this map's data-uid>" data-sub="name">,
//                          right after this map in the markup (layer_map_html(subs=…) writes it). It is set up the first
//                          time it opens, and an address ending in #<one of its panels> opens it there.
// A page address ending in #<panel id> opens that panel. Several maps can share a page. Without JavaScript every panel
// shows as a plain card under the map. Nothing is saved and nothing is sent.
//
// ON ANOTHER SITE (no build step needed). The build publishes the finished map as one piece of HTML, so a site copies
// three files (or reads them where they are) and writes one tag:
//
//   <link rel="stylesheet" href="layer-map.css">
//   <div data-layer-map-src="world-map.html">A line shown until the map has loaded, or if it cannot.</div>
//   <script src="layer-map.js"></script>
//
// The files: /data/world-map.html, /js/layer-map.js and /css/layer-map.css on www.husbandoutworld.com (the HTML carries
// full addresses for its pictures and links, so it works from anywhere; /data/world-map-example.html shows it running).
// Only load a map from a site you trust: its HTML goes into the page as it is. Options on the tag:
//   data-on="roads places"       the layers that start on (left out: as the map's own switches say)
//   data-options="show-numbers"  options that start on: the data-class of a tool's checkbox (show-numbers)
//   data-without="picker lists"  parts to leave out: the X/Y picker, the lists of every point under the map
//   data-remember="my-site-map"  keep the reader's layer tree (order, switches, see-through) in local storage under this key,
//                                for their next visit; left out, nothing is kept. Name the key in your privacy page.
// A page drawn by script calls LayerMap.mountAll(container) after adding the tag, or LayerMap.load(el, url), which
// returns a promise. When the map is in, the tag gets the event "layer-map:ready".
//
// FROM A SCRIPT. Every map (built here or loaded) has el.layerMap:
//   .layer(id, on)       switch a layer                    .option(name, on)   switch a tool's option ("show-numbers")
//   .tag(name, numbers)  give the class is-<name> to the elements whose data-n is listed, and take it off the others:
//                        .tag("ringed", [116, 107, 108]) rings a route's circles, .tag("marked", […]) marks circles as
//                        traveled; both are styled in the stylesheet, and any other name is yours to style
//   .show(x, y)          scroll to a spot, in the picture's own pixels      .open(id)   open a point's panel
//   .sub(name, id)       open a sub map (a city map), and in it the panel id if one is given; returns its .layerMap
//   .fit()               back to the starting zoom (a sub map does this each time it opens)
//   .cover(canvas)       lay a canvas over the map's own picture and under every layer, as wide and high as the map:
//                        .cover(season.canvas) shows the map in a season (site/js/season-map.js). .cover(null) takes it off.
//                        A place's close-up in its dialog keeps the map's own picture
// Pressing a point sends the event "layer-map:open" first (detail: { id, data: its data- attributes }, so a circle's
// number is detail.data.n). Call preventDefault() on it to do something else than open the dialog.
// When a point's dialog is up, however it was opened (a press, a list, the page's address, .open()), the map sends
// "layer-map:opened" (detail: { id, body: the dialog's content }), so a page can add a line of its own to the panel, such
// as the campaign's "City view" button. The content is written again each time, so add it on every event.
(function () {
  'use strict';
  var STEPS = [1, 1.5, 2, 3, 4, 6, 8];
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function setup(root) {
    if (root.layerMap) return root.layerMap;   // already set up
    var W = +root.dataset.w, H = +root.dataset.h;
    var scroll = root.querySelector('.layer-map__scroll');
    var inner = root.querySelector('.layer-map__inner');
    var dialog = root.querySelector('.layer-map__dialog');
    var body = root.querySelector('.layer-map__dialog-body');
    var now = root.querySelector('.layer-map__zoom-now');
    var picked = root.querySelector('.layer-map__picked');
    var line = root.querySelector('.layer-map__picked-line');
    var copy = root.querySelector('.layer-map__copy');
    var cross = root.querySelector('.layer-map__cross');
    var picker = root.querySelector('[data-picker]');
    var zoom = 1, selected = null, dragged = false;

    // ---- layers: switches (a row of them, or the layer tree of #432: groups, order, see-through, find, remember)
    var tree = root.querySelector('.layer-map__tree');
    var wrap = root.querySelector('.layer-map__tree-wrap');
    var store = root.dataset.remember || '';
    function needs() {
      root.querySelectorAll('[data-needs]').forEach(function (el) {
        el.hidden = root.classList.contains('hide-' + el.dataset.needs);
      });
    }
    function groupBox(el) {   // the switch of the group an item is in, if any
      var g = el.closest('.layer-map__group');
      return g ? g.querySelector('[data-group]') : null;
    }
    function targets(box) {   // what a layer switch shows: its data-target, else [data-layer="<id>"] (inside the picture)
      var sel = box.dataset.target || '[data-layer="' + box.dataset.layerSwitch + '"]';
      return inner.querySelectorAll(sel);
    }
    function apply() {
      root.querySelectorAll('[data-layer-switch]').forEach(function (box) {
        var g = box.hasAttribute('data-group') ? null : groupBox(box);
        var on = box.checked && (!g || g.checked);
        root.classList.toggle('hide-' + box.dataset.layerSwitch, !on);
        targets(box).forEach(function (el) { if (on) el.removeAttribute('data-off'); else el.setAttribute('data-off', ''); });
      });
      root.querySelectorAll('[data-class]').forEach(function (box) {
        var g = groupBox(box);
        if (box.type === 'radio') root.classList.toggle(box.dataset.class, box.checked);
        else root.classList.toggle(box.dataset.class, box.checked && (!g || g.checked));
      });
      needs();
      if (tree) tally();
    }
    function tally() {   // "2 of 3" beside each group, the picked one in a pick group, the count on the phone's handle
      var shown = 0;
      tree.querySelectorAll('.layer-map__group').forEach(function (g) {
        var boxes = g.querySelectorAll('.layer-map__kids input[data-layer-switch], .layer-map__kids input[data-class]');
        var on = 0, picked = '';
        boxes.forEach(function (b) { if (b.checked) { on++; picked = b.closest('label').textContent.trim(); } });
        var t = g.querySelector('.layer-map__tally');
        if (t) { t.textContent = g.classList.contains('is-pick') ? picked : on + ' / ' + boxes.length; t.dir = g.classList.contains('is-pick') ? 'auto' : 'ltr'; }
        if (g.querySelector('[data-group]').checked) shown += on;
      });
      var n = root.querySelector('.layer-map__handle-n');
      if (n) n.textContent = '· ' + shown + ' ' + n.dataset.onWord;
    }
    function opacity(key, v) {
      root.querySelectorAll('[data-opacity="' + key + '"]').forEach(function (r) {
        r.value = v;
        var o = r.parentNode.querySelector('output');
        if (o) o.textContent = v + '%';
      });
      var box = root.querySelector('[data-layer-switch="' + key + '"]');
      if (box) targets(box).forEach(function (el) { el.style.opacity = v >= 100 ? '' : String(v / 100); });
    }
    function drawOrder() {   // higher in the tree is drawn on top: sort each set of sibling layers in the picture
      if (!tree) return;
      var rank = {}, n = 0;
      tree.querySelectorAll('[data-node]').forEach(function (li) { rank[li.dataset.node] = n++; });
      var parents = [];
      inner.querySelectorAll('svg [data-layer]').forEach(function (el) { if (parents.indexOf(el.parentNode) < 0) parents.push(el.parentNode); });
      parents.forEach(function (par) {
        Array.prototype.filter.call(par.children, function (c) { return c.dataset && rank[c.dataset.layer] != null; })
          .sort(function (a, b) { return rank[b.dataset.layer] - rank[a.dataset.layer]; })
          .forEach(function (c) { par.appendChild(c); });
      });
    }
    function save() {
      if (!store || !tree) return;
      var s = { on: {}, order: {}, op: {}, shut: {}, sliders: root.classList.contains('show-sliders') };
      root.querySelectorAll('.layer-map__tree input[data-layer-switch], .layer-map__tree input[data-class]').forEach(function (b) {
        s.on[b.dataset.layerSwitch || b.dataset.class] = b.checked;
      });
      root.querySelectorAll('.layer-map__tree, .layer-map__kids').forEach(function (ul) {
        var key = ul === tree ? '' : ul.closest('[data-node]').dataset.node;
        s.order[key] = Array.prototype.map.call(ul.children, function (li) { return li.dataset.node; });
      });
      root.querySelectorAll('.layer-map__more [data-opacity]').forEach(function (r) { if (+r.value < 100) s.op[r.dataset.opacity] = +r.value; });
      tree.querySelectorAll('.layer-map__group').forEach(function (g) { s.shut[g.dataset.node] = g.hasAttribute('data-shut'); });
      try { localStorage.setItem(store, JSON.stringify(s)); } catch (e) { /* private mode: nothing kept */ }
    }
    function load(s) {
      Object.keys(s.on || {}).forEach(function (k) {
        var b = tree.querySelector('[data-layer-switch="' + k + '"]') || tree.querySelector('[data-class="' + k + '"]');
        if (b) b.checked = !!s.on[k];
      });
      tree.querySelectorAll('input[type="radio"]').forEach(function (r) {   // a kept pick that is gone (Beasts, #435): the default again
        var set = tree.querySelectorAll('input[name="' + r.name + '"]');
        if (!Array.prototype.some.call(set, function (x) { return x.checked; })) {
          set.forEach(function (x) { x.checked = x.defaultChecked; });
        }
      });
      root.querySelectorAll('.layer-map__tree, .layer-map__kids').forEach(function (ul) {
        var key = ul === tree ? '' : ul.closest('[data-node]').dataset.node;
        (s.order && s.order[key] || []).forEach(function (id) {
          var li = Array.prototype.find.call(ul.children, function (x) { return x.dataset.node === id; });
          if (li) ul.appendChild(li);
        });
      });
      Object.keys(s.op || {}).forEach(function (k) { opacity(k, s.op[k]); });
      Object.keys(s.shut || {}).forEach(function (k) { var g = tree.querySelector('.layer-map__group[data-node="' + k + '"]'); if (g) shut(g, s.shut[k]); });
      sliders(!!s.sliders);
    }
    function shut(g, closed) {
      g.toggleAttribute('data-shut', closed);
      var c = g.querySelector('[data-caret]');
      if (c) c.setAttribute('aria-expanded', closed ? 'false' : 'true');
    }
    function sliders(on) {
      root.classList.toggle('show-sliders', on);
      var b = root.querySelector('[data-sliders]');
      if (b) b.checked = on;
    }
    function move(li, d) {   // one step up (-1) or down (1) among its siblings
      var sib = d < 0 ? li.previousElementSibling : li.nextElementSibling;
      if (!sib) return;
      li.parentNode.insertBefore(li, d < 0 ? sib : sib.nextElementSibling);
      drawOrder(); save();
    }
    var defaults = null;
    if (tree) {
      defaults = [];
      root.querySelectorAll('.layer-map__tree, .layer-map__kids').forEach(function (ul) { defaults.push([ul, Array.prototype.slice.call(ul.children)]); });
      var kept = null;
      try { kept = store && JSON.parse(localStorage.getItem(store) || 'null'); } catch (e) { kept = null; }
      if (kept) load(kept);
      var note = root.querySelector('.layer-map__kept');
      if (note) note.hidden = !store;
      tree.addEventListener('click', function (e) {
        var b = e.target.closest('button');
        if (!b) return;
        var li = b.closest('[data-node]');
        if (b.hasAttribute('data-caret')) { shut(li, !li.hasAttribute('data-shut')); save(); }
        else if (b.hasAttribute('data-step')) { move(li, +b.dataset.step); b.focus(); }
        else if (b.hasAttribute('data-solo')) {   // only this layer: its group alone, and in it this one alone
          var mine = li.closest('.layer-map__group');
          tree.querySelectorAll('[data-group]').forEach(function (g) { g.checked = g.closest('.layer-map__group') === mine; });
          (mine || tree).querySelectorAll('input[data-layer-switch]:not([data-group])').forEach(function (x) { x.checked = x.closest('[data-node]') === li; });
          apply(); save();
        }
      });
      tree.addEventListener('keydown', function (e) {   // Alt+Up / Alt+Down on a grip moves it
        var b = e.target.closest('[data-grip]');
        if (!b || !e.altKey || (e.key !== 'ArrowUp' && e.key !== 'ArrowDown')) return;
        e.preventDefault();
        move(b.closest('[data-node]'), e.key === 'ArrowUp' ? -1 : 1);
        b.focus();
      });
      var dragging = null;   // drag a grip to reorder (a mouse; a phone uses the ⋯ menu's Move up / Move down)
      tree.addEventListener('pointerdown', function (e) { var b = e.target.closest('[data-grip]'); if (b) b.closest('[data-node]').draggable = true; });
      tree.addEventListener('dragstart', function (e) {
        dragging = e.target.closest && e.target.closest('[data-node]');
        if (!dragging || !dragging.draggable) { dragging = null; return; }
        e.dataTransfer.effectAllowed = 'move';
        try { e.dataTransfer.setData('text/plain', dragging.dataset.node); } catch (x) { /* old browsers */ }
        dragging.classList.add('is-dragged');
      });
      tree.addEventListener('dragover', function (e) {
        var over = dragging && e.target.closest('[data-node]');
        while (over && over.parentNode !== dragging.parentNode) over = over.parentNode.closest('[data-node]');
        if (!over || over === dragging) return;
        e.preventDefault();
        var r = over.getBoundingClientRect();
        over.parentNode.insertBefore(dragging, e.clientY < r.top + r.height / 2 ? over : over.nextElementSibling);
      });
      tree.addEventListener('dragend', function () {
        if (!dragging) return;
        dragging.classList.remove('is-dragged'); dragging.draggable = false; dragging = null;
        drawOrder(); save();
      });
      tree.addEventListener('input', function (e) {
        if (e.target.dataset.opacity) { opacity(e.target.dataset.opacity, +e.target.value); save(); }
      });
      var find = root.querySelector('[data-tree-find]');
      if (find) find.addEventListener('input', function () {   // keep the layers (and groups) whose name has the words
        var q = find.value.trim().toLowerCase();
        tree.classList.toggle('is-finding', !!q);
        tree.querySelectorAll('.layer-map__group').forEach(function (g) {
          var title = g.querySelector('.layer-map__node--group').textContent.toLowerCase(), any = false;
          g.querySelectorAll('.layer-map__leaf').forEach(function (li) {
            var hit = !q || title.indexOf(q) >= 0 || li.textContent.toLowerCase().indexOf(q) >= 0;
            li.hidden = !hit; any = any || hit;
          });
          g.hidden = !any;
        });
      });
      var sl = root.querySelector('[data-sliders]');
      if (sl) sl.addEventListener('change', function () { sliders(sl.checked); save(); });
      var reset = root.querySelector('[data-tree-reset]');
      if (reset) reset.addEventListener('click', function () {
        root.querySelectorAll('.layer-map__tree-wrap input[data-default]').forEach(function (b) { b.checked = b.dataset.default === '1'; });
        defaults.forEach(function (d) { d[1].forEach(function (li) { d[0].appendChild(li); }); });
        root.querySelectorAll('.layer-map__more [data-opacity]').forEach(function (r) { opacity(r.dataset.opacity, 100); });
        tree.querySelectorAll('.layer-map__group').forEach(function (g) { shut(g, !g.hasAttribute('data-open-default')); });
        sliders(false);
        try { if (store) localStorage.removeItem(store); } catch (e) { /* nothing kept anyway */ }
        drawOrder(); apply();
      });
    }
    if (wrap) {   // narrower than 1200px: an upright phone's sheet from the bottom, else a panel from the left; shown while the map is in view
      var handle = wrap.querySelector('[data-handle]');
      var sheetMode = window.matchMedia('(max-width: 700px) and (orientation: portrait)');
      function setSheet(open) {
        wrap.dataset.sheet = open ? 'open' : 'peek';
        wrap.style.height = '';
        handle.setAttribute('aria-expanded', open ? 'true' : 'false');
        handle.setAttribute('aria-label', open ? handle.dataset.lower : handle.dataset.raise);
      }
      var pull = null, pulled = false;   // the sheet follows a finger (or mouse) on its grip, then settles open (80%) or closed
      handle.addEventListener('pointerdown', function (e) {
        if (!sheetMode.matches) return;
        pull = { y: e.clientY, h: wrap.getBoundingClientRect().height, t: Date.now() };
        pulled = false;
        try { handle.setPointerCapture(e.pointerId); } catch (x) { /* fine without */ }
      });
      handle.addEventListener('pointermove', function (e) {
        if (!pull) return;
        var dy = pull.y - e.clientY;
        if (Math.abs(dy) > 6) pulled = true;
        if (!pulled) return;
        var peek = handle.getBoundingClientRect().height, top = window.innerHeight * 0.8;
        wrap.classList.add('is-pulling');
        wrap.style.height = Math.max(peek, Math.min(top, pull.h + dy)) + 'px';
      });
      function letGo(e) {
        if (!pull) return;
        var p = pull; pull = null;
        wrap.classList.remove('is-pulling');
        if (!pulled) return;
        var h = wrap.getBoundingClientRect().height, peek = handle.getBoundingClientRect().height, top = window.innerHeight * 0.8;
        var speed = (p.y - e.clientY) / Math.max(1, Date.now() - p.t);   // px per ms, up is positive: a flick decides
        setSheet(Math.abs(speed) > 0.5 ? speed > 0 : h > (peek + top) / 2);
      }
      handle.addEventListener('pointerup', letGo);
      handle.addEventListener('pointercancel', letGo);
      handle.addEventListener('click', function () {
        if (pulled) { pulled = false; return; }   // that was a pull, not a tap
        setSheet(wrap.dataset.sheet !== 'open');
      });
      setSheet(false);
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (es) { root.classList.toggle('is-in-view', es[0].isIntersecting); }, { threshold: 0.05 })
          .observe(scroll);
      } else root.classList.add('is-in-view');
    }
    root.querySelectorAll('[data-layer-switch], [data-class]').forEach(function (box) {
      box.addEventListener('change', function () { apply(); save(); });
    });
    drawOrder();
    apply();

    // ---- zoom: the picture gets wider than its frame, and the frame scrolls
    function setZoom(z, cx, cy) {
      var fx = cx == null ? (scroll.scrollLeft + scroll.clientWidth / 2) / inner.offsetWidth : cx;
      var fy = cy == null ? (scroll.scrollTop + scroll.clientHeight / 2) / inner.offsetHeight : cy;
      zoom = z;
      inner.style.width = (z * 100) + '%';
      root.dataset.zoom = String(z);
      root.classList.toggle('is-close', z >= 3);
      if (now) now.textContent = Math.round(z * 100) + '%';
      scroll.scrollLeft = fx * inner.offsetWidth - scroll.clientWidth / 2;
      scroll.scrollTop = fy * inner.offsetHeight - scroll.clientHeight / 2;
    }
    root.querySelectorAll('[data-zoom]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var i = STEPS.indexOf(zoom);
        if (btn.dataset.zoom === 'fit') setZoom(1);
        else setZoom(STEPS[Math.max(0, Math.min(STEPS.length - 1, i + (btn.dataset.zoom === 'in' ? 1 : -1)))]);
      });
    });
    function goTo(x, y) {
      if (zoom < 2) setZoom(2, x / W, y / H);
      var left = x / W * inner.offsetWidth - scroll.clientWidth / 2;
      var top = y / H * inner.offsetHeight - scroll.clientHeight / 2;
      scroll.scrollLeft = left;
      scroll.scrollTop = top;
    }

    // ---- drag to move (mouse); touch already scrolls
    var drag = null;
    scroll.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      drag = { x: e.clientX, y: e.clientY, l: scroll.scrollLeft, t: scroll.scrollTop };
      dragged = false;
    });
    window.addEventListener('pointermove', function (e) {
      if (!drag) return;
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (Math.abs(dx) + Math.abs(dy) > 5) { dragged = true; scroll.classList.add('is-dragging'); }
      if (dragged) { scroll.scrollLeft = drag.l - dx; scroll.scrollTop = drag.t - dy; }
    });
    window.addEventListener('pointerup', function () { drag = null; scroll.classList.remove('is-dragging'); });

    // ---- the dialog
    function panelFor(id) {   // by comparing, so any text is safe to ask for (a page address, another site's route)
      var all = root.querySelectorAll('.layer-map__panel');
      for (var i = 0; i < all.length; i++) if (all[i].dataset.panel === id) return all[i];
      return null;
    }
    function open(el, id) {
      var panel = panelFor(id);
      if (!panel) return;
      var copyNode = panel.cloneNode(true);
      copyNode.removeAttribute('id');
      // A picture in a panel waits (loading="lazy") while the panel is hidden, but a copy put into the dialog this way
      // was never fetched when the dialog opened from a press (a place's close-up stayed an empty grey box): the dialog
      // shows it now, so it loads now.
      copyNode.querySelectorAll('img[loading="lazy"]').forEach(function (img) { img.loading = 'eager'; });
      copyNode.querySelectorAll('[data-fill]').forEach(function (slot) {
        slot.textContent = el && el.dataset[slot.dataset.fill] != null ? el.dataset[slot.dataset.fill] : '';
      });
      copyNode.querySelectorAll('[data-pick]').forEach(function (slot) {   // one of several, picked by the pressed element (#470)
        var v = el ? el.getAttribute('data-' + slot.dataset.pick) : null, any = false;
        slot.querySelectorAll('[data-value]').forEach(function (o) {
          var on = v != null && o.dataset.value === v;
          o.classList.toggle('is-picked', on);
          any = any || on;
        });
        if (any) slot.removeAttribute('data-unpicked'); else slot.setAttribute('data-unpicked', '');
      });
      copyNode.querySelectorAll('[data-pick-any]').forEach(function (part) {   // a part with nothing picked in it is hidden
        part.hidden = !part.querySelector('[data-pick]:not([data-unpicked])');
      });
      var routes = copyNode.querySelectorAll('[data-route]');
      if (routes.length) {
        var mine = el && el.dataset.routes ? el.dataset.routes.split(' ') : [];
        var any = false;
        routes.forEach(function (li) { var on = mine.indexOf(li.dataset.route) >= 0; li.hidden = !on; any = any || on; });
        var list = copyNode.querySelector('.layer-map__routes');
        var none = copyNode.querySelector('[data-no-routes]');
        if (list) { list.hidden = !any; if (list.previousElementSibling && /^H/.test(list.previousElementSibling.tagName)) list.previousElementSibling.hidden = !any; }
        if (none) none.hidden = any;
      }
      body.textContent = '';
      while (copyNode.firstChild) body.appendChild(copyNode.firstChild);
      if (selected) selected.classList.remove('is-selected');
      root.querySelectorAll('.is-on-route').forEach(function (c) { c.classList.remove('is-on-route'); });
      selected = el && el.closest('.layer-map__inner') ? el : root.querySelector('.layer-map__inner [data-open="' + id + '"]');
      if (selected) selected.classList.add('is-selected');
      root.querySelectorAll('.layer-map__circle').forEach(function (c) {   // a road's panel lights up its circles
        if ((' ' + (c.dataset.routes || '') + ' ').indexOf(' ' + id + ' ') >= 0) c.classList.add('is-on-route');
      });
      if (dialog.showModal && !dialog.open) dialog.showModal();
      else if (!dialog.open) dialog.setAttribute('open', '');
      root.dispatchEvent(new CustomEvent('layer-map:opened', { bubbles: true, detail: { id: id, body: body } }));
    }
    function where(el, id) {
      if (el && el.dataset.x) return [+el.dataset.x, +el.dataset.y];
      var on = root.querySelector('.layer-map__inner [data-open="' + id + '"]');
      if (on && on.dataset.x) return [+on.dataset.x, +on.dataset.y];
      var at = root.querySelector('.layer-map__panel[data-panel="' + id + '"] [data-at]');
      return at ? at.dataset.at.split(',').map(Number) : null;
    }
    function layerOn(id) {   // a point asked for from the lists turns its layer on
      var on = root.querySelector('.layer-map__inner [data-open="' + id + '"]');
      var holder = on && on.closest('[data-layer]');
      if (/^(r|l)\d+$/.test(id)) holder = root.querySelector('.layer-map__inner [data-layer="roads"]');
      if (!holder) return;
      var box = root.querySelector('[data-layer-switch="' + holder.dataset.layer + '"]');
      if (box && !box.checked) { box.checked = true; box.dispatchEvent(new Event('change')); }
    }
    // ---- sub maps (a city map, #219): each in its own dialog, right after this map
    function subFor(name) {
      var all = (root.parentNode || document).querySelectorAll('.layer-map-sub');
      for (var i = 0; i < all.length; i++) if (all[i].dataset.for === root.dataset.uid && all[i].dataset.sub === name) return all[i];
      return null;
    }
    function openSub(name, id) {
      var box = subFor(name);
      var inside = box && box.querySelector('[data-layer-map]');
      if (!inside) return null;
      if (dialog.open) dialog.close();
      if (!box.open) { if (box.showModal) box.showModal(); else box.setAttribute('open', ''); }
      var api = setup(inside);
      api.fit();
      if (id) api.open(id);
      return api;
    }
    root.addEventListener('click', function (e) {
      var sub = e.target.closest('[data-sub-open]');
      if (sub && root.contains(sub)) { e.preventDefault(); openSub(sub.dataset.subOpen); return; }
      var el = e.target.closest('[data-open]');
      if (!el || !root.contains(el)) return;
      if (dragged && el.closest('.layer-map__inner')) { dragged = false; return; }
      if (picker && picker.checked && el.closest('.layer-map__inner')) return;   // the picker reads the spot instead
      var id = el.dataset.open;
      if (!id) return;
      var told = new CustomEvent('layer-map:open', { bubbles: true, cancelable: true, detail: { id: id, data: Object.assign({}, el.dataset) } });
      if (!root.dispatchEvent(told)) return;   // the page did something else with the press
      if (el.hasAttribute('data-goto')) {
        layerOn(id);
        var at = where(null, id);
        if (at) goTo(at[0], at[1]);
        scroll.scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' });
      }
      open(el, id);
    });
    dialog.addEventListener('click', function (e) { if (e.target === dialog) dialog.close(); });   // a press outside closes it

    // ---- X/Y picker
    if (picker) {
      picker.addEventListener('change', function () {
        root.classList.toggle('is-picking', picker.checked);
        picked.hidden = !picker.checked;
        if (!picker.checked) cross.hidden = true;
      });
      inner.addEventListener('click', function (e) {
        if (!picker.checked || dragged) { dragged = false; return; }
        var box = inner.getBoundingClientRect();
        var x = Math.round((e.clientX - box.left) / box.width * W), y = Math.round((e.clientY - box.top) / box.height * H);
        var tpl = root.dataset.pickerLine;
        line.textContent = tpl ? tpl.split('{x}').join(x).split('{y}').join(y) : '{"id": "", "name": "", "kind": "village", "x": ' + x + ', "y": ' + y + '}';
        cross.style.left = (x / W * 100) + '%';
        cross.style.top = (y / H * 100) + '%';
        cross.hidden = false;
        copy.hidden = !(navigator.clipboard && navigator.clipboard.writeText);
      });
      copy.addEventListener('click', function () {
        var word = copy.textContent;
        navigator.clipboard.writeText(line.textContent).then(function () {
          copy.textContent = copy.dataset.copied;
          setTimeout(function () { copy.textContent = word; }, 1500);
        });
      });
    }

    // ---- an address ending in #<panel id> opens it
    function show(id) {
      if (!id || !panelFor(id)) return false;
      var host = root.parentElement && root.parentElement.closest('dialog.layer-map-sub');   // a sub map: open its dialog first
      if (host && !host.open) {
        if (host.showModal) host.showModal(); else host.setAttribute('open', '');
        fit();
      }
      layerOn(id);
      var at = where(null, id);
      if (at) goTo(at[0], at[1]);
      open(null, id);
      return true;
    }
    function fromHash() {
      var id = '';
      try { id = decodeURIComponent(location.hash.slice(1)); } catch (e) { /* not an address of ours */ }
      show(id);
    }
    window.addEventListener('hashchange', fromHash);

    // ---- for scripts (see the top of this file)
    function flip(attr, key, on) {
      root.querySelectorAll('[' + attr + ']').forEach(function (box) {
        if (box.getAttribute(attr) !== key || box.checked === !!on) return;
        box.checked = !!on;
        box.dispatchEvent(new Event('change'));
      });
    }
    root.layerMap = {
      layer: function (id, on) { flip('data-layer-switch', id, on); },
      option: function (name, on) { flip('data-class', name, on); },
      tag: function (name, numbers) {
        var on = {};
        (numbers || []).forEach(function (n) { on[String(n)] = true; });
        root.querySelectorAll('.layer-map__inner [data-n]').forEach(function (el) { el.classList.toggle('is-' + name, on[el.dataset.n] === true); });
      },
      show: function (x, y) { goTo(+x, +y); },
      open: show,
      sub: openSub,
      fit: fit,
      cover: function (canvas) {
        var old = inner.querySelector('.layer-map__cover'), img = inner.querySelector('.layer-map__img');
        if (old && old !== canvas) old.remove();
        if (canvas) { canvas.classList.add('layer-map__cover'); img.after(canvas); }
      }
    };

    function fit() {   // a phone starts closer in, around the middle of the map (or the spot data-start names, as fractions: "0.47,0.5")
      var at = (root.dataset.start || '0.6,0.5').split(',').map(Number);
      setZoom(scroll.clientWidth < 720 ? 2 : 1, at[0], at[1]);
    }
    root.classList.add('is-ready');
    fit();
    fromHash();
    return root.layerMap;
  }

  // ---- a map published as one piece of HTML, loaded into a tag (see "ON ANOTHER SITE" at the top)
  function words(el, name) { return (el.getAttribute(name) || '').split(/[\s,]+/).filter(Boolean); }
  function load(el, url) {
    if (el.layerMapLoading) return el.layerMapLoading;
    el.layerMapLoading = fetch(url).then(function (r) {
      if (!r.ok) throw new Error('Layer map: ' + url + ' answered ' + r.status);
      return r.text();
    }).then(function (text) {
      var page = new DOMParser().parseFromString(text, 'text/html');
      var root = page.querySelector('[data-layer-map]');
      if (!root) throw new Error('Layer map: no map in ' + url);
      var parts = Array.prototype.map.call(page.body.children, function (node) { return document.importNode(node, true); });
      root = parts.filter(function (node) { return node.hasAttribute('data-layer-map'); })[0] || document.importNode(root, true);
      if (el.id && root.id === el.id) root.removeAttribute('id');
      if (el.hasAttribute('data-on')) {
        var on = words(el, 'data-on');
        root.querySelectorAll('[data-layer-switch]').forEach(function (box) {
          var listed = on.indexOf(box.dataset.layerSwitch) >= 0;
          if (box.hasAttribute('data-group') || !box.closest('.layer-map__group')) box.checked = listed;   // a group, or a plain switch
          else if (listed) box.checked = true;   // a layer in a group: named, it starts on; not named, it keeps its own default
        });
        root.querySelectorAll('[data-layer-switch]:checked:not([data-group])').forEach(function (box) {   // a layer named turns its group on
          var g = box.closest('.layer-map__group');
          if (g && on.indexOf(box.dataset.layerSwitch) >= 0) g.querySelector('[data-group]').checked = true;
        });
      }
      words(el, 'data-options').forEach(function (name) {
        root.querySelectorAll('[data-class]').forEach(function (box) { if (box.dataset.class === name) { box.checked = true; root.classList.add(name); } });
      });
      words(el, 'data-without').forEach(function (part) { root.classList.add('without-' + part); });
      if (el.hasAttribute('data-remember')) root.dataset.remember = el.getAttribute('data-remember');   // the site's own key, named in its privacy page
      el.textContent = '';
      parts.forEach(function (node) { el.appendChild(node); });
      el.layerMap = setup(root);
      el.dispatchEvent(new CustomEvent('layer-map:ready', { bubbles: true }));
      return el.layerMap;
    });
    el.layerMapLoading.catch(function () { el.layerMapLoading = null; });   // what the tag already says stays; a later call tries again
    return el.layerMapLoading;
  }
  function mountAll(container) {
    var within = container || document;
    within.querySelectorAll('[data-layer-map]').forEach(setup);
    within.querySelectorAll('[data-layer-map-src]').forEach(function (el) {
      if (!el.layerMap) load(el, el.getAttribute('data-layer-map-src')).catch(function (e) { if (window.console) console.warn(e.message); });
    });
  }
  window.LayerMap = { setup: setup, load: load, mountAll: mountAll };

  function start() { mountAll(document); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
