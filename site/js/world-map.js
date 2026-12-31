// The Interactive World Map page (/lore/map/): puts Vraki Atlas's map and trip planner on it (/data/shared-map/, copied by
// tools/shared_map.py) and ties them to the cards under them. tools/map_page.py writes the page.
//
//   .map-world, .map-travel        where the map and the planner go; their data- attributes are the options. The map shows today's
//                                  date in its data-year, and so does the Bahyum-meter once the map is there
//   .map-card[data-key]            a card, and what it is about on the map ("places/forway", "water/F1", "circles/116")
//   [data-word], [data-name]       the words and names of the map in this page's language, by key
//
// A press on the map can lead to the card, which opens in a dialog, and to its World Lore entry. An address ending in #<card id>
// shows that card's thing on the map, as it always did (#forway, #w-F1, #life-sanbi). It sends nothing. It keeps which
// layers are on in the reader's browser (hoow-world-map, see PRIVACY.md).
(function () {
  'use strict';
  var root = document.documentElement, base = (root.dataset.base || '') + '/data/shared-map';
  var world = document.querySelector('.map-world'), travel = document.querySelector('.map-travel');
  if (!world) return;
  var about = document.querySelector('.map-about'), cards = document.querySelectorAll('.map-card');

  // ---- the page's words and names. What has no translation yet stays the map's own English.
  function said(what) {
    var out = {};
    document.querySelectorAll('[data-' + what + ']').forEach(function (el) {
      if (el.lang !== 'en') out[el.dataset[what]] = el.textContent;
    });
    return out;
  }
  var words = said('word'), names = said('name');
  cards.forEach(function (card) {
    var name = card.querySelector('summary');
    if (name.lang !== 'en' && card.dataset.named !== undefined) names[card.dataset.key] = name.textContent;
  });
  words['layer-towns'] = word('towns');   // this page says that they are drafts
  function word(key) { return document.querySelector('[data-word="' + key + '"]').textContent; }

  // ---- where things lead: the links that the cards have
  var links = {};
  function lead(el, a) {
    if (a) el.dataset.key.split(' ').forEach(function (key) {
      links[key] = { href: a.getAttribute('href'), spoilers: /[?&]mode=bts/.test(a.search) };
    });
  }
  document.querySelectorAll('.map-card li[data-key]').forEach(function (li) { lead(li, li.querySelector('a')); });
  cards.forEach(function (card) { lead(card, card.querySelector('.layer-map__more')); });

  // ---- a card, in the dialog
  function cardOf(key) {
    return Array.prototype.find.call(cards, function (card) { return card.dataset.key === key; });
  }
  function roadsOf(circle) {   // a circle can be on several roads
    return Array.from(document.querySelectorAll('.map-card[data-circles~="' + circle.id + '"]'));
  }
  function show(card) {
    var body = about.querySelector('.map-card__body');
    body.innerHTML = card.querySelector('.map-card__body').innerHTML;
    body.scrollTop = 0;
    about.showModal();
  }
  about.addEventListener('click', function (e) { if (e.target === about) about.close(); });   // a press beside it

  // ---- the map and the planner
  function options(host) {
    return { words: words, names: names, remember: host.dataset.remember, rules: here(host.dataset.rules), map: host.dataset.map };
  }
  // an address of this website in this page's language; the build does it for the links, and this one is an option
  function here(path) {
    return path && (root.dataset.base || '') + (root.dataset.lang && root.dataset.lang !== 'en' ? '/' + root.dataset.lang : '') + path;
  }
  function list(words) { return words.split(' '); }
  var meter = window.CastleMood, today = meter && meter.vraki(), year = +world.dataset.year;
  Promise.all([import(base + '/map/vraki-map.js'), import(base + '/map/vraki-travel.js')]).then(function (made) {
    var its = options(world);
    its.on = list(world.dataset.on);
    its.offer = list(world.dataset.offer);
    its.links = links;
    if (today) its.day = [today.day, today.month, year];
    its.snow = 0;   // the seasons of the day, and no weather: snow is never a season
    its.actions = function (pressed) {
      var found = pressed.list === 'circles' ? roadsOf(pressed) : [cardOf(pressed.list + '/' + pressed.id)].filter(Boolean);
      return found.map(function (card) {
        return { words: found.length > 1 ? card.querySelector('summary').textContent : word('about'), run: function () { show(card); } };
      });
    };
    world.textContent = '';
    var plan = options(travel);
    return Promise.all([made[0].mount(world, its), made[1].mount(travel, plan)]);
  }).then(function () {
    if (today) meter.follow({ year: year, doy: today.doy });
    cards.forEach(function (card) {
      var button = document.createElement('button');
      button.type = 'button';
      button.className = 'map-card__show';
      button.textContent = word('show');
      button.addEventListener('click', function () { openOnMap(card.dataset.key); });
      card.querySelector('.map-card__body').before(button);
    });
    fromAddress();
    window.addEventListener('hashchange', fromAddress);
  }).catch(function (error) { console.error(error); });

  function openOnMap(key) {
    world.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    return world.vrakiMap.open(key);
  }
  function fromAddress() {
    var id = decodeURIComponent(location.hash.slice(1)), card = id && document.getElementById(id);
    if (!id) return;
    if (card && card.classList.contains('map-card')) openOnMap(card.dataset.key);
    else if (!card) {   // a place inside a city, which has no card of its own
      world.vrakiMap.open('places/' + id).then(function (found) { if (found) world.scrollIntoView({ block: 'center' }); });
    }
  }
})();
