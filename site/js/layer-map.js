// Layer map (reusable component): a picture with layers to switch on and off, points that open a dialog, zoom, and
// an X/Y picker. Markup: layer_map_html() in tools/world_map.py. Styles: site/css/layer-map.css.
//
//   <div class="layer-map" data-layer-map data-w="4000" data-h="2000"> … </div>
//
// Everything it needs is in the markup:
//   data-layer-switch="id"  a checkbox; unchecked adds the class hide-<id> to the map, which hides [data-layer="id"]
//   data-class="name"       a checkbox that toggles a class on the map (e.g. another way to colour a layer)
//   data-needs="id"         shown only while layer id is on
//   data-open="panel"       pressing it opens that panel in the dialog; with data-goto the map scrolls to it first
//   data-x / data-y         where it is, in the picture's own pixels (data-w × data-h)
//   data-fill="key"         inside a panel: filled from the pressed element's data-key (shared panels, like road circles)
//   data-routes="a b"       on the pressed element: only the panel's [data-route] items listed here are shown
//   data-zoom="in|out|fit"  zoom buttons;  data-picker: the X/Y picker's checkbox
// A page address ending in #<panel id> opens that panel. Several maps can share a page. Without JavaScript every panel
// shows as a plain card under the map. Nothing is saved and nothing is sent.
(function () {
  'use strict';
  var STEPS = [1, 1.5, 2, 3, 4, 6, 8];
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function setup(root) {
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

    // ---- layers
    function needs() {
      root.querySelectorAll('[data-needs]').forEach(function (el) {
        el.hidden = root.classList.contains('hide-' + el.dataset.needs);
      });
    }
    root.querySelectorAll('[data-layer-switch]').forEach(function (box) {
      function apply() { root.classList.toggle('hide-' + box.dataset.layerSwitch, !box.checked); needs(); }
      box.addEventListener('change', apply);
      apply();
    });
    root.querySelectorAll('[data-class]').forEach(function (box) {
      box.addEventListener('change', function () { root.classList.toggle(box.dataset.class, box.checked); });
    });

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
    function open(el, id) {
      var panel = root.querySelector('.layer-map__panel[data-panel="' + id + '"]');
      if (!panel) return;
      var copyNode = panel.cloneNode(true);
      copyNode.removeAttribute('id');
      copyNode.querySelectorAll('[data-fill]').forEach(function (slot) {
        slot.textContent = el && el.dataset[slot.dataset.fill] != null ? el.dataset[slot.dataset.fill] : '';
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
    root.addEventListener('click', function (e) {
      var el = e.target.closest('[data-open]');
      if (!el || !root.contains(el)) return;
      if (dragged && el.closest('.layer-map__inner')) { dragged = false; return; }
      if (picker && picker.checked && el.closest('.layer-map__inner')) return;   // the picker reads the spot instead
      var id = el.dataset.open;
      if (!id) return;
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
        line.textContent = '{"id": "", "name": "", "kind": "village", "x": ' + x + ', "y": ' + y + '}';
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
    function fromHash() {
      var id = decodeURIComponent(location.hash.slice(1));
      if (!id || !root.querySelector('.layer-map__panel[data-panel="' + id + '"]')) return;
      layerOn(id);
      var at = where(null, id);
      if (at) goTo(at[0], at[1]);
      open(null, id);
    }
    window.addEventListener('hashchange', fromHash);

    root.classList.add('is-ready');
    setZoom(scroll.clientWidth < 720 ? 2 : 1, 0.6, 0.5);   // a phone starts closer in, around the middle of the map
    fromHash();
  }

  function start() { document.querySelectorAll('[data-layer-map]').forEach(setup); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
