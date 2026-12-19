// Layer map (reusable component): a picture with layers to switch on and off, points that open a dialog, zoom, and
// an X/Y picker. Markup: layer_map_html() in tools/world_map.py. Styles: site/css/layer-map.css.
//
//   <div class="layer-map" data-layer-map data-w="4000" data-h="2000"> … </div>
//
// Everything it needs is in the markup:
//   data-layer-switch="id"  a checkbox; unchecked adds the class hide-<id> to the map, which hides [data-layer="id"]
//   data-class="name"       a checkbox that toggles a class on the map (e.g. another way to colour a layer)
//                          or a set of radio buttons (one name): the picked one's class is on, the others' off
//                          (the Danger types layer's Bandits / Beasts / Nature, #426)
//   data-needs="id"         shown only while layer id is on
//   data-open="panel"       pressing it opens that panel in the dialog; with data-goto the map scrolls to it first
//   data-x / data-y         where it is, in the picture's own pixels (data-w × data-h)
//   data-fill="key"         inside a panel: filled from the pressed element's data-key (shared panels, like road circles)
//   data-routes="a b"       on the pressed element: only the panel's [data-route] items listed here are shown
//   data-zoom="in|out|fit"  zoom buttons;  data-picker: the X/Y picker's checkbox
//   data-n="12"            a number it goes by, for el.layerMap.tag() below (the road circles carry theirs)
//   data-picker-line='"cx": {x}, "cy": {y}'   on the map: what the X/Y picker gives ({x} and {y} filled in); left out,
//                          a whole line for content/world-map.json's "places"
//   data-start="0.6,0.5"   on the map: where a phone's closer first view is centred, as fractions of the picture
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
//   data-options="show-numbers"  options that start on: the data-class of a tool's checkbox (show-numbers, is-bands)
//   data-without="picker lists"  parts to leave out: the X/Y picker, the lists of every point under the map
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
// Pressing a point sends the event "layer-map:open" first (detail: { id, data: its data- attributes }, so a circle's
// number is detail.data.n). Call preventDefault() on it to do something else than open the dialog.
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
      function apply() {
        if (box.type !== 'radio') { root.classList.toggle(box.dataset.class, box.checked); return; }
        root.querySelectorAll('input[type="radio"][data-class]').forEach(function (other) {   // one of a set: only the picked one's class
          if (other.name === box.name) root.classList.toggle(other.dataset.class, other.checked);
        });
      }
      box.addEventListener('change', apply);
      if (box.type === 'radio' && box.checked) apply();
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
      fit: fit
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
        root.querySelectorAll('[data-layer-switch]').forEach(function (box) { box.checked = on.indexOf(box.dataset.layerSwitch) >= 0; });
      }
      words(el, 'data-options').forEach(function (name) {
        root.querySelectorAll('[data-class]').forEach(function (box) { if (box.dataset.class === name) { box.checked = true; root.classList.add(name); } });
      });
      words(el, 'data-without').forEach(function (part) { root.classList.add('without-' + part); });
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
