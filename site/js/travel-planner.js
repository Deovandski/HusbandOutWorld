// Travel planner (reusable component, issue #519): from anywhere to anywhere on the world map, with the days and the
// cost, drawn on a layer map (site/js/layer-map.js) as a dark lane with white chevrons riding it, as Sinoi the Fisherman
// draws a trip (its issue #251). Markup: travel_planner_html() in tools/travel.py. Styles: site/css/travel-planner.css.
// Its data: /data/travel.json (tools/travel.py joins content/travel.json, the travel rules, with content/world-map.json).
//
//   <section data-travel-planner data-src="/data/travel.json" data-map="#world-map"> … the form … </section>
//
//   data-src   the travel data                     data-map   a CSS selector for the layer map to draw on (optional)
//   data-address="off"   don't keep the trip in the page's address (?from=sanbi&to=forway&way=shared…); on by default,
//                        so a trip can be shared as a link
//
// What it does: From and To take any place of the map file (a city, village, point of interest or a landmark inside a
// city, which travels from its city), a land past the map's edge (by its lane, to the edge), or any spot: a press on the
// map with "Pick on the map", or "X 1234, Y 567" typed. A spot away from the roads walks to the nearest circles (Off the
// road, at off_road.km_per_day). It finds the fewest circles (each a day's stage), the fares by the road each circle is
// on and the way to travel, the escort, the nights at the road inns the World Lore names, Egua upkeep, food and the fees
// paid at a place on the way (the Deltacross ferry, Waterfall's elevator: each its own line of the cost), and lists
// the way, the road inns and the danger on it. The Shared Boat keeps off the roads of the places in "private_only"
// (World Lore Q&A › Travel, T10 and T12), so a trip on it, or on foot across the water, goes round them or can't be made. A number the author hasn't ruled yet is marked as proposed.
//
// ON ANOTHER SITE (no build step needed), with the map loaded from www.husbandoutworld.com the same way:
//
//   <link rel="stylesheet" href="layer-map.css"><link rel="stylesheet" href="travel-planner.css">
//   <div data-travel-planner-src="https://www.husbandoutworld.com/data/travel-planner.html" data-map="#the-map"></div>
//   <div id="the-map" data-layer-map-src="https://www.husbandoutworld.com/data/world-map.html"></div>
//   <script src="layer-map.js"></script><script src="travel-planner.js"></script>
//
// (/data/travel-planner-example.html shows it running.) A page drawn by script calls TravelPlanner.mountAll(container).
// Options on the tag: data-map (above), data-src (the travel data from somewhere else, like a copy kept for offline use),
// data-open="1" (start open: it is a FastTab, collapsed to start, that opens by itself for a trip in the address, for
// #<its id> and for .plan()), data-address="off", data-way="ride" (the way picked at the start), and data-paces="1,2,3" with data-pace-label="Days a
// circle": a knob for how many days each circle takes (the Vraki West March campaign's pace, the DM's call). Without it a
// circle is one day, as the World Lore counts it.
//
// FROM A SCRIPT. el.travelPlanner on the planner:
//   .plan(from, to, opts)  from/to: a place id ("sanbi"), a place's name, or {x, y}; opts: {way, egua, people, sleep, food}.
//                          Returns the trip (below) and shows it, or null when there's no way.
//   .clear()               takes the trip off the map and the form
//   .open()                opens the planner (its FastTab)
// NAMES: a translated page writes the places' and the ways' names in the planner's markup (<span data-n="place-sanbi">…,
// planner_names() in tools/travel.py), and the planner shows those and finds a place by them; the English name still finds
// it too. Without them it shows the names in the travel data.
//
// When a trip is shown, the planner sends "travel-planner:trip" (detail: the trip): { circles: [ids in order], days,
// nights, cost: {total, crossings, …}, crossings: [{id, name, pearls}], legs, from, to } — so a site can mark its own things (the Vraki campaign rings the circles).
// Nothing is saved and nothing is sent. Respects prefers-reduced-motion (the chevrons stand still).
(function () {
  'use strict';
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var SVG = 'http://www.w3.org/2000/svg';
  var cache = {};

  function getJSON(url) {
    if (!cache[url]) cache[url] = fetch(url).then(function (r) { if (!r.ok) throw new Error(url + ': ' + r.status); return r.json(); });
    return cache[url];
  }
  function el(tag, attrs, ns) {
    var e = ns ? document.createElementNS(SVG, tag) : document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    return e;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  // letters of any script count, with the marks they need (Thai and Hindi vowels, Japanese voicing); accents don't
  function norm(s) { return String(s || '').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[^\p{L}\p{M}\p{N}]+/gu, ' ').trim(); }

  // ---- the graph: every place at a road's end and every road circle, joined along the roads and lanes
  function Graph(data) {
    var g = this;
    g.data = data;
    g.place = {}; g.circle = {}; g.adj = {}; g.nodeXY = {};
    data.places.forEach(function (p) { g.place[p.id] = p; });
    data.circles.forEach(function (c) { g.circle[c.id] = c; g.nodeXY['c:' + c.id] = c; });
    g.inns = {};
    (data.road_inns || []).forEach(function (i) { (g.inns[i.circle] = g.inns[i.circle] || []).push(i); });
    function link(a, b, road) {
      (g.adj[a] = g.adj[a] || []).push({ to: b, road: road });
      (g.adj[b] = g.adj[b] || []).push({ to: a, road: road });
    }
    g.roads = []; g.edges = {};
    data.routes.forEach(function (r) {
      var road = { from: r.from, to: r.to, via: r.via, main: !!r.main, private_only: !!r.private_only, ids: r.ids, look: r.look, n: g.roads.length };
      g.roads.push(road);
      var chain = ['p:' + r.from].concat(r.ids.map(function (c) { return 'c:' + c; }), ['p:' + r.to]);
      for (var i = 1; i < chain.length; i++) link(chain[i - 1], chain[i], road);
      g.nodeXY['p:' + r.from] = g.place[r.from]; g.nodeXY['p:' + r.to] = g.place[r.to];
    });
    (data.lanes || []).forEach(function (l) {
      var road = { from: l.from, to: l.to, ids: l.ids, lane: true, private_only: !!l.private_only, nature: l.nature, heading: l.heading, n: g.roads.length };
      g.roads.push(road);
      // each lane ends at an edge of its own (e:whiteland@3): two lanes to the same land past the edge don't meet there,
      // or a trip could leave the map by one lane and come back by the other (Ganyrami to Sanbi by Whiteland, #525)
      var edge = 'e:' + l.to + '@' + road.n;
      var chain = ['p:' + l.from].concat(l.ids.map(function (c) { return 'c:' + c; }), [edge]);
      for (var i = 1; i < chain.length; i++) link(chain[i - 1], chain[i], road);
      g.nodeXY['p:' + l.from] = g.place[l.from];
      var last = g.circle[l.ids[l.ids.length - 1]];
      g.nodeXY[edge] = last || g.place[l.to];
      (g.edges[l.to] = g.edges[l.to] || []).push(edge);
    });
    g.seat();
  }
  // a place a lane leaves from that isn't at a road's end (Byblood, on circle 216) sits on its nearest road circle
  Graph.prototype.seat = function () {
    var g = this, onRoad = {};
    g.roads.forEach(function (r) { if (!r.lane) { onRoad['p:' + r.from] = 1; onRoad['p:' + r.to] = 1; r.ids.forEach(function (c) { onRoad['c:' + c] = 1; }); } });
    g.roads.forEach(function (r) {
      var k = 'p:' + r.from;
      if (!r.lane || onRoad[k]) return;
      var p = g.place[r.from], best = null, bd = Infinity;
      Object.keys(onRoad).forEach(function (n) {
        if (n.charAt(0) !== 'c') return;
        var c = g.nodeXY[n], dd = Math.hypot(c.x - p.x, c.y - p.y);
        if (dd < bd) { bd = dd; best = n; }
      });
      if (!best) return;
      var link = { from: r.from, to: r.from, ids: [], link: true, n: g.roads.length };
      g.roads.push(link);
      (g.adj[k] = g.adj[k] || []).push({ to: best, road: link });
      (g.adj[best] = g.adj[best] || []).push({ to: k, road: link });
      onRoad[k] = 1;
    });
  };
  Graph.prototype.kmBetween = function (a, b) { return Math.hypot(a.x - b.x, a.y - b.y) * (this.data.map.km_per_px || 1.5); };
  // where an end of the trip joins the roads: [{node, km}] (km walked off the road to get there)
  Graph.prototype.attach = function (end) {
    var g = this, off = g.data.off_road || {};
    if (end.place) {
      var p = end.place;
      if (p.off_map) return (g.edges[p.id] || []).map(function (e) { return { node: e, km: 0 }; });
      if (g.adj['p:' + p.id]) return [{ node: 'p:' + p.id, km: 0 }];
      if (p['in'] && g.place[p['in']]) return g.attach({ place: g.place[p['in']], x: g.place[p['in']].x, y: g.place[p['in']].y });
    }
    var here = { x: end.x, y: end.y }, all = [];
    Object.keys(g.nodeXY).forEach(function (k) {
      if (k.charAt(0) === 'e' || !g.adj[k]) return;
      all.push({ node: k, km: g.kmBetween(here, g.nodeXY[k]) });
    });
    all.sort(function (a, b) { return a.km - b.km; });
    if (all.length && all[0].km <= (off.join_km || 0)) return [{ node: all[0].node, km: 0 }];
    return all.slice(0, 4);
  };
  // does this way to travel cross the water on the Shared Boat? (a walker does: land_only)
  function onShared(way) { return !!way && (way.id === 'shared' || !!way.land_only); }
  // the trip for a way to travel. On the Shared Boat it keeps off the roads where only private boats go; .shorter marks
  // one that has to go round them, and { no_shared: true } is a trip no Shared Boat makes.
  Graph.prototype.trip = function (from, to, way) {
    var g = this, none = (g.data.private_only || {}).places || [];
    var any = g.find(from, to);
    if (!any || !onShared(way) || !kept(any)) return any;
    var path = g.find(from, to, true);
    if (!path || path.direct || kept(path)) return { no_shared: true };
    path.shorter = days(path) > days(any);
    return path;
    // a road only private boats take, or the water on the way to a place with no road of its own (Aldemeri)
    function kept(p) { return p.steps.some(function (s) { return s.road.private_only || ((there(from) || there(to)) && s.node.charAt(0) === 'c' && g.circle[s.node.slice(2)].water); }); }
    function there(end) { return !!end.place && (none.indexOf(end.place.id) >= 0 || none.indexOf(end.place['in']) >= 0); }
    function days(p) { return p.steps.filter(function (s) { return s.node.charAt(0) === 'c' && !s.road.link; }).length; }
  };
  // the fewest days: each circle is one stage; the walk off the road counts by its own pace. Ties go to the lower fare.
  Graph.prototype.find = function (from, to, shared) {
    var g = this, off = g.data.off_road || {}, perDay = off.km_per_day || 30;
    var starts = g.attach(from), ends = g.attach(to);
    if (!starts.length || !ends.length) return null;
    var goal = {};
    ends.forEach(function (e) { goal[e.node] = Math.min(goal[e.node] == null ? Infinity : goal[e.node], e.km); });
    // a state is a node and the road it was reached by, so that leaving a road between towns (at a circle two roads
    // share) costs a little: the way keeps to one road unless another saves a day
    var best = {}, prev = {}, open = [], nodeOf = {};
    function cost(c) { return c.days * 1e6 + c.turns * 1e3 + c.fare; }
    starts.forEach(function (s) {
      var key = s.node + '|', c = { days: s.km / perDay, fare: 0, turns: 0 };
      nodeOf[key] = s.node;
      if (!best[key] || cost(c) < cost(best[key])) { best[key] = c; prev[key] = { start: s }; open.push(key); }
    });
    var done = {};
    while (open.length) {
      open.sort(function (a, b) { return cost(best[a]) - cost(best[b]); });
      var u = open.shift();
      if (done[u]) continue;
      done[u] = true;
      var un = nodeOf[u], ur = u.slice(un.length + 1);
      (g.adj[un] || []).forEach(function (e) {
        var key = e.to + '|' + e.road.n;
        if (done[key] || (shared && e.road.private_only)) return;
        nodeOf[key] = e.to;
        var into = e.to.charAt(0) === 'c' && !e.road.link ? 1 : 0;
        var fare = into ? (e.road.main ? g.data.fares.main : g.data.fares.other) : 0;
        var turn = ur !== '' && ur !== String(e.road.n) && un.charAt(0) === 'c' && !e.road.link && !(g.roads[+ur] || {}).link ? 1 : 0;
        var c = { days: best[u].days + into, fare: best[u].fare + fare, turns: best[u].turns + turn };
        if (!best[key] || cost(c) < cost(best[key])) { best[key] = c; prev[key] = { from: u, road: e.road }; open.push(key); }
      });
    }
    var pick = null, pickCost = Infinity;
    Object.keys(best).forEach(function (k) {
      var n = nodeOf[k];
      if (goal[n] == null) return;
      var c = cost({ days: best[k].days + goal[n] / perDay, fare: best[k].fare, turns: best[k].turns });
      if (c < pickCost) { pickCost = c; pick = k; }
    });
    // two spots off the roads: walking straight across can beat both walks to a road
    var direct = (!from.place || !g.adj['p:' + from.place.id]) && (!to.place || !g.adj['p:' + to.place.id]) && !(to.place && to.place.off_map)
      ? g.kmBetween(from, to) : Infinity;
    if (direct / perDay * 1e6 < pickCost) return { steps: [], kmStart: direct, kmEnd: 0, direct: true };
    if (!pick) return null;
    var steps = [], n = pick, start;
    while (prev[n]) {
      if (prev[n].start) { start = prev[n].start; break; }
      steps.unshift({ node: nodeOf[n], road: prev[n].road });
      n = prev[n].from;
    }
    return { first: start.node, steps: steps, kmStart: start.km, kmEnd: goal[nodeOf[pick]], last: nodeOf[pick] };
  };

  // ---- the trip: days, nights, money
  function priceTrip(g, path, opts) {
    var d = g.data, way = d.ways.filter(function (w) { return w.id === opts.way; })[0] || d.ways[0];
    var shared = d.ways.filter(function (w) { return w.id === 'shared'; })[0];
    var people = Math.max(1, Math.min(99, +opts.people || 1));
    var egua = (d.eguas.kinds.filter(function (k) { return k.id === opts.egua; })[0] || d.eguas.kinds[0]);
    var circles = [], fare = 0, land = 0, water = 0, lake = 0, swamp = 0, inns = [], innCost = 0, proposed = {};
    var tier = d.nights.tiers.filter(function (t) { return t.id === opts.sleep; })[0];
    if (way.status === 'proposed') proposed[way.q] = true;
    path.steps.forEach(function (s) {
      if (s.node.charAt(0) !== 'c' || s.road.link) return;
      var c = g.circle[s.node.slice(2)], seat = s.road.main ? d.fares.main : d.fares.other;
      if (s.road.main && d.fares.main_roads_status === 'proposed') proposed[d.fares.main_roads_q] = true;
      var mult = way.egua ? egua.fare : way.fare;
      if (way.egua && d.eguas.fare_status === 'proposed') proposed[d.eguas.fare_q] = true;
      if (way.land_only && c.water) mult = shared.fare;
      fare += seat * mult;
      circles.push(c.id);
      if (c.water) { water++; if (c.water === 'lake') lake++; if (c.water === 'swamp') swamp++; } else land++;
      if (!c.water && g.inns[c.id]) {
        g.inns[c.id].forEach(function (i) { inns.push({ id: i.id, name: i.name, circle: c.id }); });
        if (tier && !way.bunk) {
          innCost += tier.price * (tier.id === 'pearl' ? 1 : d.nights.road_markup) * people;
          proposed[d.nights.q] = true;
        }
      }
    });
    var perDay = (d.off_road || {}).km_per_day || 30, km = (path.kmStart || 0) + (path.kmEnd || 0);
    if (km > 0 && d.off_road.status === 'proposed') proposed[d.off_road.q] = true;
    var offDays = km > 0 ? Math.ceil(km / perDay) : 0;
    var extra = way.extra_night_every ? Math.floor(land / way.extra_night_every) : 0;
    var pace = Math.max(1, +opts.pace || 1);   // a campaign's knob (data-paces): each circle takes this many days
    var days = circles.length * d.stage.days_per_circle * pace + extra + offDays;
    var nights = circles.length * d.stage.nights_per_circle * pace + extra + offDays;
    var escort = (way.escort || 0) * circles.length;
    var upkeep = way.egua ? d.eguas.upkeep * nights * people : 0;
    var food = opts.food ? d.food.per_day * days * people : 0;
    if (opts.food && d.food.status === 'proposed') proposed[d.food.q] = true;
    var fares = fare * people;
    var crossings = crossingsOf(g, legsOf(g, path), way, people);   // a crossing's minutes stay hours, not a day
    crossings.forEach(function (x) { if (x.q) proposed[x.q] = true; });
    var cost = { fares: Math.round(fares), escort: escort, inns: Math.round(innCost), upkeep: upkeep, food: food,
      crossings: crossings.reduce(function (a, x) { return a + x.pearls; }, 0) };
    cost.total = cost.fares + cost.escort + cost.inns + cost.upkeep + cost.food + cost.crossings;
    return { way: way, egua: way.egua ? egua : null, people: people, circles: circles, land: land, water: water, lake: lake, swamp: swamp, extra: extra,
      km: Math.round(km), offDays: offDays, days: days, nights: nights, inns: inns, cost: cost, crossings: crossings,
      proposed: Object.keys(proposed).sort() };
  }

  // the fees paid at a place on the way (content/travel.json › crossings: the Deltacross ferry, Waterfall's elevator): a trip
  // that comes into the place on a road of one side and leaves on a road of the other pays it, each time it does
  function crossingsOf(g, legs, way, people) {
    var out = [];
    (g.data.crossings || []).forEach(function (x) {
      var at = 'p:' + x.place;
      function side(road) {
        var other = road.from === x.place ? road.to : road.to === x.place ? road.from : null;
        for (var i = 0; i < (x.sides || []).length; i++) if (x.sides[i].indexOf(other) >= 0) return i;
        return -1;
      }
      for (var i = 1; i < legs.length; i++) {
        if (legs[i - 1].end !== at) continue;
        var a = side(legs[i - 1].road), b = side(legs[i].road);
        if (a < 0 || b < 0 || a === b) continue;
        var walk = x.walk_free && way.land_only && !way.fare;
        var wagon = x.wagon && (x.wagon_ways || []).indexOf(way.id) >= 0 ? x.wagon : 0;
        // on foot the other way round (Waterfall's Cliff Walk): free, but it takes its minutes to reach that side
        var mins = walk && x.walk_minutes_to ? +x.walk_minutes_to[b] || 0 : 0;
        out.push({ id: x.id, name: x.name, person: walk ? 0 : x.person, wagon: wagon, walk: walk, people: people,
          walk_name: walk ? x.walk_name || '' : '', minutes: mins, up: walk && b < a,
          pearls: (walk ? 0 : x.person * people) + wagon,
          q: x.status === 'proposed' ? x.q : x.sides_status === 'proposed' ? x.sides_q : null });
      }
    });
    return out;
  }

  function legsOf(g, path) {   // the roads in order, each with its circles and the way it's travelled
    var legs = [], cur = null;
    path.steps.forEach(function (s) {
      if (s.road.link) return;   // sitting on a circle, not travelling to it
      if (!cur || cur.road !== s.road) {
        cur = { road: s.road, circles: [], from: null, to: null };
        legs.push(cur);
      }
      if (s.node.charAt(0) === 'c') cur.circles.push(g.circle[s.node.slice(2)]);
      else cur.end = s.node;
    });
    legs = legs.filter(function (leg, i) {   // a road left at its first circle, straight into its town: one leg, not two
      if (leg.circles.length || !i) return true;
      legs[i - 1].end = leg.end;
      return false;
    });
    var at = path.first;
    legs.forEach(function (leg) {
      leg.start = at;
      at = leg.end || ('c:' + leg.circles[leg.circles.length - 1].id);
    });
    return legs;
  }

  function setup(root) {
    if (root.travelPlanner) return root.travelPlanner;
    var W = {};
    root.querySelectorAll('[data-w]').forEach(function (s) { W[s.dataset.w] = s.textContent; });
    var TO = getComputedStyle(root).direction === 'rtl' ? ' ← ' : ' → ';   // from one place to the next, the way the page reads
    var N = {};   // the names in the page's language, when it has them
    root.querySelectorAll('[data-n]').forEach(function (s) { N[s.dataset.n] = s.textContent; });
    function named(kind, o) { return N[kind + '-' + o.id] || o.name; }
    function wayWater(w) { return N['water-' + w.id] || w.water_name; }
    function walkName(x) { return N['walk-' + x.id] || x.walk_name; }
    var form = root.querySelector('form');
    var out = root.querySelector('.travel-planner__result');
    var inputs = { from: root.querySelector('[data-end="from"]'), to: root.querySelector('[data-end="to"]') };
    var list = root.querySelector('datalist');
    var opt = {}; root.querySelectorAll('[data-opt]').forEach(function (x) { opt[x.dataset.opt] = x; });
    var shareBtn = root.querySelector('[data-share]');
    var tab = root.querySelector('[data-tab]'), sum = root.querySelector('[data-sum]');   // the FastTab and its summary
    function unfold() { if (tab && !tab.open) tab.open = true; }
    if (tab && (root.dataset.open === '1' || (root.id && location.hash === '#' + root.id))) tab.open = true;
    var g = null, ends = { from: null, to: null }, picking = null, trip = null, drawn = null;
    var api = { plan: function (a, b, o) { unfold(); return plan(a, b, o); }, clear: clear, open: unfold };
    root.travelPlanner = api;

    function mapRoot() { var s = root.dataset.map; var m = s && document.querySelector(s); return m && m.matches('[data-layer-map]') ? m : (m && m.querySelector('[data-layer-map]')); }

    var alike = {};   // two names that come out the same in this language (Topame and Tofame in Korean) keep the English beside them
    function label(p) { var s = labelHere(p); return alike[s] === true ? s + ' (' + p.name + ')' : s; }
    function labelHere(p) { return p['in'] && g.place[p['in']] ? named('place', p) + ' (' + named('place', g.place[p['in']]) + ')' : named('place', p); }
    function labelEn(p) { return p['in'] && g.place[p['in']] ? p.name + ' (' + g.place[p['in']].name + ')' : p.name; }
    var byName = {};
    function index() {
      var seen = {};
      list.textContent = '';
      var order = { city: 0, village: 1, poi: 2, landmark: 3 };
      var lang = document.documentElement.lang || undefined;
      var places = g.data.places.slice().sort(function (a, b) { return (order[a.kind] - order[b.kind]) || named('place', a).localeCompare(named('place', b), lang); });
      places.forEach(function (p) { var s = labelHere(p), en = labelEn(p); if (!alike[s]) alike[s] = en; else if (alike[s] !== en) alike[s] = true; });
      places.forEach(function (p) {
        var name = label(p), key = norm(name);
        if (!byName[key]) byName[key] = p;
        if (!byName[norm(named('place', p))]) byName[norm(named('place', p))] = p;
        if (seen[key]) return;
        seen[key] = true;
        list.appendChild(el('option', { value: name }));
      });
      places.forEach(function (p) {   // a name typed in English still finds its place, unless it's another's name here
        [labelEn(p), p.name].forEach(function (s) { if (!byName[norm(s)]) byName[norm(s)] = p; });
      });
    }
    function money(n, each) {
      if (!n) return W.free;
      var txt = n.toLocaleString() + ' ' + (n === 1 ? W.pearl : W.pearls);
      var left = n, parts = [];
      g.data.balls.forEach(function (b) {
        var k = Math.floor(left / b.pearls);
        if (k && b.pearls > 1) { parts.push(k + ' ' + named('ball', b)); left -= k * b.pearls; }
      });
      if (parts.length) txt += ' (' + parts.concat(left ? [left + ' ' + (left === 1 ? W.pearl : W.pearls)] : []).join(', ') + ')';
      return txt + (each ? ' ' + each : '');
    }
    function hours(m) { return (Math.round(m / 30) / 2).toLocaleString() + ' ' + W.hours; }   // 240 -> "4 h", 150 -> "2.5 h"
    function count(n, one, many) { return n + ' ' + (n === 1 ? one : many); }

    function resolve(v) {   // what an end's text names: a place, or a spot
      if (v && typeof v === 'object') return { x: +v.x, y: +v.y, spot: true };
      var s = String(v || '').trim();
      var m = s.match(/x\D*?(\d+)\D+?y\D*?(\d+)/i) || s.match(/^\s*(\d+)\s*[,;]\s*(\d+)\s*$/);
      if (m) return { x: +m[1], y: +m[2], spot: true };
      var p = g.place[s] || byName[norm(s)];
      return p ? { place: p, x: p.x, y: p.y } : null;
    }
    function endText(e) { return e.place ? label(e.place) : 'X ' + e.x + ', Y ' + e.y; }

    function fill() {
      var d = g.data;
      opt.way.textContent = '';
      d.ways.forEach(function (w) { opt.way.appendChild(el('option', { value: w.id })).textContent = N['option-' + w.id] || named('way', w) + (w.water_name ? ' / ' + w.water_name.split(' ').pop() : ''); });
      if (root.dataset.way) opt.way.value = root.dataset.way;
      opt.egua.textContent = '';
      d.eguas.kinds.forEach(function (k) { opt.egua.appendChild(el('option', { value: k.id })).textContent = named('egua', k); });
      d.nights.tiers.forEach(function (t) { opt.sleep.appendChild(el('option', { value: t.id })).textContent = named('tier', t); });
      if (root.dataset.paces && !opt.pace) {   // the campaign's pace knob: days a circle
        var lab = el('label', { 'class': 'travel-planner__opt' }), sp = el('span'), sel = el('select', { 'data-opt': 'pace' });
        sp.textContent = root.dataset.paceLabel || 'Days a circle';
        root.dataset.paces.split(',').forEach(function (v) { v = v.trim(); if (+v > 0) sel.appendChild(el('option', { value: v })).textContent = v; });
        lab.appendChild(sp); lab.appendChild(sel);
        opt.way.closest('.travel-planner__opt').after(lab);
        opt.pace = sel;
      }
      eguaShown();
    }
    function eguaShown() {
      var w = g.data.ways.filter(function (x) { return x.id === opt.way.value; })[0];
      var box = root.querySelector('[data-needs-egua]');
      if (box) box.hidden = !(w && w.egua);
    }

    function plan(from, to, o) {
      if (!g) return null;
      o = o || {};
      ['way', 'egua', 'sleep'].forEach(function (k) { if (o[k] != null) opt[k].value = o[k]; });
      if (o.people != null) opt.people.value = o.people;
      if (o.food != null) opt.food.checked = !!o.food;
      if (o.pace != null && opt.pace) opt.pace.value = o.pace;
      eguaShown();
      var a = resolve(from), b = resolve(to);
      if (a) { ends.from = a; inputs.from.value = endText(a); }
      if (b) { ends.to = b; inputs.to.value = endText(b); }
      return run();
    }

    function run() {
      if (!g) return null;
      // an end that was picked stays that place, also when another has the same name (two Sunpathing Towers, one pressed on the map)
      ['from', 'to'].forEach(function (k) { if (!(ends[k] && endText(ends[k]) === inputs[k].value)) ends[k] = resolve(inputs[k].value); });
      if (!ends.from || !ends.to) { show(null, W.none); return null; }
      var way = g.data.ways.filter(function (w) { return w.id === opt.way.value; })[0], path = g.trip(ends.from, ends.to, way);
      if (!path) { show(null, W.no_way); return null; }
      if (path.no_shared) { trip = null; show(null, W.no_shared || W.no_way, way.land_only ? walkAsked() : ''); return null; }
      var o = { way: opt.way.value, egua: opt.egua.value, people: opt.people.value, sleep: opt.sleep.value, food: opt.food.checked,
        pace: opt.pace ? +opt.pace.value : 1 };
      var t = priceTrip(g, path, o);
      if (path.shorter && way.land_only && walkAsked()) t.proposed = t.proposed.concat(walkAsked()).sort();
      t.path = path; t.legs = legsOf(g, path); t.from = ends.from; t.to = ends.to; t.opts = o;
      trip = t;
      show(t);
      draw(t);
      address(t);
      root.dispatchEvent(new CustomEvent('travel-planner:trip', { bubbles: true, detail: {
        circles: t.circles, days: t.days, nights: t.nights, cost: t.cost, from: endText(t.from), to: endText(t.to),
        crossings: t.crossings.map(function (x) { return { id: x.id, name: x.name, pearls: x.pearls }; }),
        legs: t.legs.map(function (l) { return { from: l.road.from, to: l.road.to, circles: l.circles.map(function (c) { return c.id; }) }; }) } }));
      return t;
    }

    function nodeName(n) {
      if (!n) return '';
      if (n.charAt(0) === 'p') return named('place', g.place[n.slice(2)]);
      if (n.charAt(0) === 'e') { var id = n.slice(2).split('@')[0]; return g.place[id] ? named('place', g.place[id]) : id; }
      return '#' + n.slice(2);
    }
    function lv(n) { return n + ' ' + (W['level' + n] || ''); }

    // a walker kept off the water where no Shared Boat goes: the question that waits on the author, if it still does
    function walkAsked() { var p = g.data.private_only || {}; return p.walk_status === 'proposed' ? p.walk_q : ''; }
    function proposedLine(qs) { return '<p class="travel-planner__proposed">* ' + esc(W.proposed) + ' (<span translate="no">' + esc(qs) + '</span>)</p>'; }

    function show(t, msg, asked) {
      if (sum) sum.textContent = t ? endText(t.from) + ' › ' + endText(t.to) + ' · ' + count(t.days, W.day, W.days) + ' · ' + money(t.cost.total) : '';
      if (!t) { out.innerHTML = '<p class="travel-planner__none">' + esc(msg) + (asked ? ' *' : '') + '</p>' + (asked ? proposedLine(asked) : ''); undraw(); if (shareBtn) shareBtn.hidden = true; return; }
      var d = g.data, h = '';
      // the way there, as Sinoi shows it: Sanbi ›››› Forway › Flatland
      var stops = [endText(t.from)];
      t.legs.forEach(function (l) { if (l.end) stops.push(nodeName(l.end)); });
      var last = endText(t.to), at = stops[stops.length - 1];
      if (at !== last && !(t.to.place && named('place', t.to.place) === at)) stops.push(last);
      h += '<p class="travel-planner__way-there">' + stops.map(function (s, i) {
        return (i ? '<span class="travel-planner__chev" aria-hidden="true"><i></i><i></i><i></i></span><span class="travel-planner__sr"> › </span>' : '') + '<b>' + esc(s) + '</b>';
      }).join('') + '</p>';
      h += '<div class="travel-planner__big">'
        + '<div><span>' + t.circles.length + '</span>' + esc(t.circles.length === 1 ? W.circle : W.circles) + '</div>'
        + '<div><span>' + t.days + '</span>' + esc(t.days === 1 ? W.day : W.days) + '</div>'
        + '<div><span>' + t.cost.total.toLocaleString() + '</span>' + esc(W.pearls) + '</div></div>';
      var rows = [[W.fares + ' (' + esc(named('way', t.way)) + (t.water && t.way.water_name ? ' / ' + esc(wayWater(t.way)) : '') + ')', t.cost.fares],
        [W.escort, t.cost.escort], [W.inns, t.cost.inns], [W.upkeep, t.cost.upkeep], [W.food_cost, t.cost.food]];
      // each fee at a place on the way is a line of its own, with its fare, even when it comes to nothing (a walker's stairs)
      t.crossings.forEach(function (x) {
        var fare = [x.walk ? W.walk_free + (x.walk_name ? ', ' + walkName(x) + ': ' + hours(x.minutes) + ' ' + (x.up ? W.up : W.down) : '') : money(x.person, W.each)];
        if (x.wagon) fare.push(money(x.wagon) + ' ' + W.wagon);
        rows.push([esc(named('crossing', x)) + (x.q ? ' *' : '') + ' <span class="travel-planner__fare">(' + esc(fare.join(', ')) + ')</span>', x.pearls, true]);
      });
      h += '<table class="travel-planner__cost"><tbody>' + rows.filter(function (r, i) { return i === 0 || r[1] || r[2]; }).map(function (r) {
        return '<tr><th scope="row">' + r[0] + '</th><td>' + esc(money(r[1])) + '</td></tr>';
      }).join('') + '<tr class="travel-planner__total"><th scope="row">' + esc(W.total) + '</th><td>' + esc(money(t.cost.total)) + '</td></tr></tbody></table>';
      var facts = [count(t.nights, W.night, W.nights)];
      // by sea (deep blue), by lake or river (teal) and through the swamps (deep green) apart (World Lore Q&A › World Map, M31)
      if (t.water - t.lake - t.swamp) facts.push((t.water - t.lake - t.swamp) + ' ' + W.by_sea);
      if (t.lake) facts.push(t.lake + ' ' + W.by_lake);
      if (t.swamp) facts.push(t.swamp + ' ' + W.by_swamp);
      if (t.km) facts.push(W.off_road + ': ' + t.km.toLocaleString() + ' ' + W.km);
      t.crossings.forEach(function (x) { if (x.minutes) facts.push(walkName(x) + ': +' + hours(x.minutes)); });
      h += '<p class="travel-planner__facts">' + esc(facts.join(' · ')) + '</p>';
      if (t.way.land_only && t.water) h += '<p class="travel-planner__note">' + esc(W.water_walk) + '</p>';
      if (t.path.shorter && W.shorter) h += '<p class="travel-planner__note">' + esc(W.shorter) + '</p>';
      // the legs
      var lis = '';
      if (t.path.kmStart && !t.path.direct) lis += '<li>' + esc(W.off_road) + ': ' + esc(endText(t.from)) + TO + esc(nodeName(t.path.first)) + ', ' + Math.round(t.path.kmStart).toLocaleString() + ' ' + esc(W.km) + '</li>';
      t.legs.forEach(function (l) {
        var n = l.circles.length, wat = l.circles.filter(function (c) { return c.water; }).length;
        var lak = l.circles.filter(function (c) { return c.water === 'lake'; }).length;
        var swa = l.circles.filter(function (c) { return c.water === 'swamp'; }).length, sea = wat - lak - swa;
        var what = [count(n, W.circle, W.circles)];
        [[sea, W.by_sea], [lak, W.by_lake], [swa, W.by_swamp]].forEach(function (x) { if (x[0] === n && n) what.push(x[1]); else if (x[0]) what.push(x[0] + ' ' + x[1]); });
        if (l.road.main) what.push(W.main_road);
        var a = l.start === t.path.first && !t.path.kmStart ? endText(t.from) : nodeName(l.start);
        var b = !l.end && l === t.legs[t.legs.length - 1] && !t.path.kmEnd && !l.road.lane ? endText(t.to) : l.end ? nodeName(l.end) : (l.road.lane ? nodeName('e:' + l.road.to) + ' (' + W.edge + ')' : '#' + l.circles[n - 1].id);
        lis += '<li><b>' + esc(a) + TO + esc(b) + '</b>: ' + esc(what.join(', ')) + '</li>';
      });
      if (t.path.kmEnd) lis += '<li>' + esc(W.off_road) + ': ' + esc(nodeName(t.path.last)) + TO + esc(endText(t.to)) + ', ' + Math.round(t.path.kmEnd).toLocaleString() + ' ' + esc(W.km) + '</li>';
      if (t.path.direct) lis += '<li>' + esc(W.off_road) + ': ' + Math.round(t.path.kmStart).toLocaleString() + ' ' + esc(W.km) + '</li>';
      h += '<h3>' + esc(W.stops) + '</h3><ol class="travel-planner__legs">' + lis + '</ol>';
      if (t.to.place && t.to.place.off_map) h += '<p class="travel-planner__note">' + esc(W.beyond) + '</p>';
      if (t.inns.length) h += '<p class="travel-planner__inns"><b>' + esc(W.inns) + ':</b> ' + t.inns.map(function (i) { return esc(named('place', i)) + ' <span translate="no">#' + i.circle + '</span>'; }).join(', ') + '</p>';
      // danger on the way: the worst bandits and nature, and the lowest Hash band (1 is the most Hash)
      var b = 0, nat = 0, hash = 0;
      t.circles.forEach(function (id) { var c = g.circle[id]; if (c.d) { b = Math.max(b, c.d[0]); nat = Math.max(nat, c.d[1]); if (c.d[2]) hash = hash ? Math.min(hash, c.d[2]) : c.d[2]; } });
      var dz = [];
      if (b) dz.push(W.bandits + ' ' + lv(b));
      if (nat) dz.push(W.nature + ' ' + lv(nat));
      if (hash) dz.push(W.hash + ' ' + W.band + ' ' + hash);
      if (dz.length) h += '<p class="travel-planner__danger"><b>' + esc(W.danger) + ':</b> ' + esc(dz.join(' · ')) + '</p>';
      if (t.proposed.length) h += proposedLine(t.proposed.join(', '));
      out.innerHTML = h;
      if (shareBtn) shareBtn.hidden = !(navigator.clipboard && root.dataset.address !== 'off');
    }

    // ---- drawing on the map: a dark lane, drawn out from the start, with white chevrons riding it
    function undraw() {
      if (drawn) { drawn.stop(); drawn = null; }
      var m = mapRoot();
      if (m && m.layerMap) m.layerMap.tag('travel', []);
    }
    // A town the trip only passes by: when the circles on either side of it are neighbours (no further apart
    // than PASS_BY, about one and a half circles), the lane goes straight from one to the other, as the road does,
    // instead of turning into the town and back out (Deovandski, 2026-12-22: "When passing by Bahyum it's forcing
    // the chevrons into Bahyum. Not the case. Circle 27 can do into 35 and 35 can do into 53"). The town is still
    // on the trip: only the drawing skips it. Towns whose roads meet further apart (Forway's, Freeish's) keep the turn.
    var PASS_BY = 100;
    function passedBy(steps, i) {
      if (i === 0 || i === steps.length - 1 || steps[i].node.indexOf('p:') !== 0) return false;
      var a = steps[i - 1].node, b = steps[i + 1].node;
      if (a.indexOf('c:') !== 0 || b.indexOf('c:') !== 0) return false;
      var pa = g.nodeXY[a], pb = g.nodeXY[b];
      return Math.hypot(pa.x - pb.x, pa.y - pb.y) <= PASS_BY;
    }
    // is this end of the trip the node itself (a town with roads), rather than a spot in or near it?
    function isNode(end, node) { return !!end.place && node === 'p:' + end.place.id; }
    // the lane's points at a node. A road ends at a city's gate, not at its marker ("gates" in the data, HusbandOutWorld's
    // World Lore Q&A › World Map, M37), so the lane comes in by one gate and leaves by another. A town without gates,
    // or a road without one, still goes to the marker.
    function through(before, node, after) {
      var p = g.nodeXY[node], town = node.slice(2), gates = g.data.gates || {}, missing = !before && !after;
      function way(n) {
        if (!n) return [];
        var w = node.charAt(0) === 'p' && n.charAt(0) === 'c' && gates[town + '~' + n.slice(2)];
        if (!w) missing = true;
        return w || [];
      }
      // passing through, a gate right beside its circle (Forway's circle 111 is just inside the gate) would only make a kink
      function near(n, w) { return before && after && w.length === 1 && Math.hypot(w[0][0] - g.nodeXY[n].x, w[0][1] - g.nodeXY[n].y) < 20 ? [] : w; }
      var arrive = near(before, way(before)), leave = near(after, way(after)).slice().reverse();
      return arrive.concat(missing ? [[p.x, p.y]] : [], leave);
    }
    function draw(t) {
      undraw();
      var m = mapRoot();
      if (!m) return;
      var svg = m.querySelector('.layer-map__svg');
      if (!svg) return;
      var pts = [];
      if (!t.path.direct) {
        var steps = t.path.steps.filter(function (s) { return g.nodeXY[s.node]; });
        var nodes = [t.path.first].concat(steps.map(function (s) { return s.node; }));
        if (!isNode(t.from, nodes[0])) pts.push([t.from.x, t.from.y]);
        nodes.forEach(function (n, i) {
          if (!i || !passedBy(steps, i - 1)) pts = pts.concat(through(nodes[i - 1], n, nodes[i + 1]));
        });
        if (t.path.kmEnd || (t.to.place && t.to.place['in'] && !isNode(t.to, nodes[nodes.length - 1]))) pts.push([t.to.x, t.to.y]);
      } else pts = [[t.from.x, t.from.y], [t.to.x, t.to.y]];
      pts = pts.filter(function (p, i) { return !i || p[0] !== pts[i - 1][0] || p[1] !== pts[i - 1][1]; });
      var d = 'M' + pts.map(function (p) { return p[0] + ' ' + p[1]; }).join('L');
      var grp = el('g', { 'class': 'travel-route' }, true);
      var under = el('path', { d: d, 'class': 'travel-route__edge', 'vector-effect': 'non-scaling-stroke' }, true);
      var lane = el('path', { d: d, 'class': 'travel-route__lane', 'vector-effect': 'non-scaling-stroke' }, true);
      var chev = el('g', { 'class': 'travel-route__chevrons' }, true);
      var a = el('circle', { cx: pts[0][0], cy: pts[0][1], r: 14, 'class': 'travel-route__from' }, true);
      var z = el('circle', { cx: pts[pts.length - 1][0], cy: pts[pts.length - 1][1], r: 14, 'class': 'travel-route__to' }, true);
      grp.appendChild(under); grp.appendChild(lane); grp.appendChild(chev); grp.appendChild(a); grp.appendChild(z);
      svg.appendChild(grp);
      if (m.layerMap) m.layerMap.tag('travel', t.circles);
      var len = lane.getTotalLength(), W0 = +m.dataset.w;
      var start = performance.now(), grow = calm ? 0 : Math.min(1600, 300 + len / 4), live = true, raf = 0, stopped = 0;
      // It only runs while the map can be seen: not scrolled away, and not on a page that was swapped for another
      // (the West March site changes pages without reloading). It carries on where it stopped.
      function run() { if (live && !raf) { if (stopped) { start += performance.now() - stopped; stopped = 0; } raf = requestAnimationFrame(frame); } }
      function pause() { if (raf) { cancelAnimationFrame(raf); raf = 0; if (!calm) stopped = performance.now(); } }
      function scale() { var r = svg.getBoundingClientRect(); return r.width ? r.width / W0 : 0.25; }
      function frame(now) {
        raf = 0;
        if (!live) return;
        if (!svg.isConnected) { if (!calm) stopped = performance.now(); return; }
        var k = scale(), px = 1 / k;            // one screen pixel, in map pixels
        a.setAttribute('r', 7 * px); z.setAttribute('r', 7 * px); a.style.strokeWidth = z.style.strokeWidth = (2.5 * px) + 'px';
        var shown = grow ? Math.min(1, (now - start) / grow) : 1;
        var ease = 1 - Math.pow(1 - shown, 3);
        [under, lane].forEach(function (p) { p.style.strokeDasharray = len + ' ' + len; p.style.strokeDashoffset = String(len * (1 - ease)); });
        var gap = 26 * px, size = 5 * px, speed = calm ? 0 : 24 * px / 1000;   // 24 screen px a second
        var shift = ((now - start) * speed) % gap, upto = len * ease;
        var need = Math.max(0, Math.floor(upto / gap) + 1);
        while (chev.childNodes.length < need) chev.appendChild(el('path', { d: 'M-1 -1.4L0.6 0L-1 1.4', 'vector-effect': 'non-scaling-stroke' }, true));
        for (var i = 0; i < chev.childNodes.length; i++) {
          var node = chev.childNodes[i], at = i * gap + shift;
          if (i >= need || at > upto - gap * 0.3) { node.style.opacity = 0; continue; }
          var p1 = lane.getPointAtLength(at), p2 = lane.getPointAtLength(Math.min(len, at + 1));
          var ang = Math.atan2(p2.y - p1.y, p2.x - p1.x) * 180 / Math.PI;
          var fade = Math.min(1, at / (gap * 1.2), (upto - at) / (gap * 1.2));   // appear at the start, fade out at the end
          node.setAttribute('transform', 'translate(' + p1.x + ' ' + p1.y + ') rotate(' + ang + ') scale(' + size + ')');
          node.style.opacity = Math.max(0, fade);
        }
        if (!calm || shown < 1) raf = requestAnimationFrame(frame);
      }
      run();
      var ro = window.ResizeObserver ? new ResizeObserver(function () { if (calm) run(); }) : null;
      if (ro) ro.observe(svg);
      var io = window.IntersectionObserver ? new IntersectionObserver(function (es) { if (es[es.length - 1].isIntersecting) run(); else pause(); }) : null;
      if (io) io.observe(svg);
      drawn = { stop: function () { live = false; cancelAnimationFrame(raf); if (ro) ro.disconnect(); if (io) io.disconnect(); grp.remove(); } };
      if (m.layerMap) {   // bring the whole trip into view
        var xs = pts.map(function (p) { return p[0]; }), ys = pts.map(function (p) { return p[1]; });
        m.layerMap.show((Math.min.apply(null, xs) + Math.max.apply(null, xs)) / 2, (Math.min.apply(null, ys) + Math.max.apply(null, ys)) / 2);
      }
    }

    // ---- picking an end on the map
    function pickOn(k) {
      var m = mapRoot();
      if (!m) return;
      picking = picking === k ? null : k;
      root.querySelectorAll('[data-pick]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.pick === picking)); });
      m.classList.toggle('is-travel-picking', !!picking);
      if (picking) {
        inputs[picking].placeholder = W.picking;
        var at = m.querySelector('.layer-map__scroll');
        if (at && at.scrollIntoView) at.scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' });
      } else inputs[k].placeholder = inputs[k].getAttribute('data-placeholder') || '';
    }
    function onMapPress(e, m, inner) {
      if (!picking) return false;
      var pin = e.target.closest('[data-open]'), k = picking, end = null;
      if (pin && pin.dataset.n && g.circle[pin.dataset.n]) end = { x: g.circle[pin.dataset.n].x, y: g.circle[pin.dataset.n].y, spot: true };
      else if (pin && g.place[pin.dataset.open]) end = { place: g.place[pin.dataset.open], x: g.place[pin.dataset.open].x, y: g.place[pin.dataset.open].y };
      else {
        var box = inner.getBoundingClientRect();
        end = { x: Math.round((e.clientX - box.left) / box.width * +m.dataset.w), y: Math.round((e.clientY - box.top) / box.height * +m.dataset.h), spot: true };
      }
      ends[k] = end; inputs[k].value = endText(end);
      pickOn(k);
      if (ends.from && ends.to && inputs.from.value && inputs.to.value) run();
      else inputs[k === 'from' ? 'to' : 'from'].focus();
      return true;
    }
    function hookMap() {   // one listener per map; it asks whichever planner is on the page now (a page redrawn by script
      var m = mapRoot();    // can bring a new planner to the same map)
      if (!m) return;
      var inner = m.querySelector('.layer-map__inner');
      if (!inner) return;
      m.travelPress = function (e) { return onMapPress(e, m, inner); };
      if (m.dataset.travelHooked) return;
      m.dataset.travelHooked = '1';
      var down = null;
      inner.addEventListener('pointerdown', function (e) { down = [e.clientX, e.clientY]; });
      inner.addEventListener('click', function (e) {
        if (!m.travelPress) return;
        if (down && Math.abs(e.clientX - down[0]) + Math.abs(e.clientY - down[1]) > 6) return;   // a drag, not a press
        if (m.travelPress(e)) { e.preventDefault(); e.stopPropagation(); }
      }, true);
    }

    // ---- the address: ?from=sanbi&to=forway&way=shared&people=2 (a spot is "x,y")
    function endKey(e) { return e.place ? e.place.id : e.x + ',' + e.y; }
    function address(t) {
      if (root.dataset.address === 'off' || !window.history || !history.replaceState) return;
      var q = new URLSearchParams(location.search);
      q.set('from', endKey(t.from)); q.set('to', endKey(t.to)); q.set('way', t.opts.way);
      ['egua', 'people', 'sleep'].forEach(function (k) { q.set(k, t.opts[k]); });
      q.set('food', t.opts.food ? '1' : '0');
      if (!t.way.egua) q['delete']('egua');
      history.replaceState(history.state, '', location.pathname + '?' + q.toString() + location.hash);
    }
    function fromAddress() {
      if (root.dataset.address === 'off') return;
      var q = new URLSearchParams(location.search);
      if (!q.get('from') || !q.get('to')) return;
      unfold();   // a shared trip opens the planner to show it
      var asEnd = function (v) { var m = v.match(/^(\d+),(\d+)$/); return m ? { x: +m[1], y: +m[2] } : v; };
      plan(asEnd(q.get('from')), asEnd(q.get('to')), { way: q.get('way'), egua: q.get('egua'), people: q.get('people'), sleep: q.get('sleep'), food: q.get('food') !== '0' });
    }
    function clear() {
      ends.from = ends.to = null; inputs.from.value = inputs.to.value = ''; trip = null;
      show(null, W.none);
      if (root.dataset.address !== 'off' && window.history && history.replaceState) {
        var q = new URLSearchParams(location.search);
        ['from', 'to', 'way', 'egua', 'people', 'sleep', 'food'].forEach(function (k) { q['delete'](k); });
        var s = q.toString();
        history.replaceState(history.state, '', location.pathname + (s ? '?' + s : '') + location.hash);
      }
    }

    form.addEventListener('submit', function (e) { e.preventDefault(); run(); });
    form.addEventListener('change', function (e) {
      if (e.target === opt.way) eguaShown();
      if (e.target.matches('[data-opt]') && (trip || (ends.from && ends.to))) run();   // also after a trip that can't be made this way
      if (e.target.matches('[data-end]') && inputs.from.value && inputs.to.value) run();
    });
    root.querySelector('[data-swap]').addEventListener('click', function () {
      var a = inputs.from.value; inputs.from.value = inputs.to.value; inputs.to.value = a;
      var e = ends.from; ends.from = ends.to; ends.to = e;
      if (inputs.from.value && inputs.to.value) run();
    });
    root.querySelector('[data-clear]').addEventListener('click', clear);
    root.querySelectorAll('[data-pick]').forEach(function (b) {
      b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () { pickOn(b.dataset.pick); });
    });
    Object.keys(inputs).forEach(function (k) { inputs[k].setAttribute('data-placeholder', inputs[k].placeholder); });
    if (shareBtn) shareBtn.addEventListener('click', function () {
      navigator.clipboard.writeText(location.href).then(function () {
        var was = shareBtn.textContent; shareBtn.textContent = W.copied;
        setTimeout(function () { shareBtn.textContent = was; }, 1500);
      });
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && picking) pickOn(picking); });

    getJSON(root.dataset.src).then(function (data) {
      g = new Graph(data);
      index(); fill();
      var m = mapRoot();
      if (m && m.layerMap) { hookMap(); fromAddress(); }
      else {   // the map may still be loading (data-layer-map-src): wait for it
        document.addEventListener('layer-map:ready', function ready() {
          if (!document.contains(root)) { document.removeEventListener('layer-map:ready', ready); return; }   // this planner is gone
          hookMap(); if (!trip) fromAddress(); if (trip) draw(trip);
        });
        fromAddress();
      }
    }).catch(function () { out.innerHTML = '<p class="travel-planner__none">' + esc(W.no_way) + '</p>'; });
    return api;
  }

  function load(host, url) {
    return fetch(url).then(function (r) { if (!r.ok) throw new Error(url + ': ' + r.status); return r.text(); }).then(function (html) {
      host.innerHTML = html;
      var root = host.querySelector('[data-travel-planner]');
      if (root) {
        if (host.dataset.map) root.dataset.map = host.dataset.map;
        ['address', 'way', 'src', 'paces', 'paceLabel', 'open'].forEach(function (k) { if (host.dataset[k]) root.dataset[k] = host.dataset[k]; });
        setup(root);
      }
      return root;
    });
  }
  function mountAll(scope) {
    (scope || document).querySelectorAll('[data-travel-planner]').forEach(setup);
    (scope || document).querySelectorAll('[data-travel-planner-src]').forEach(function (host) {
      if (host.dataset.loaded) return;
      host.dataset.loaded = '1';
      load(host, host.dataset.travelPlannerSrc)['catch'](function () { /* the tag keeps its fallback line */ });
    });
  }
  window.TravelPlanner = { mountAll: mountAll, load: load, setup: setup };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { mountAll(); });
  else mountAll();
})();
