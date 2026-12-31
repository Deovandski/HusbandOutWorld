// Season map (reusable component): the world map in its seasons, on any day of the year, with any amount of snow. The
// original map was drawn by Mitsukiven and Feiourm; on top of it, AI was used to change its layers for the seasons. The
// pictures and the days are Vraki Atlas's (content/seasons/, published at /data/seasons/). Styles: site/css/season-map.css.
//
// ON A PAGE. src/components/SeasonMap.astro writes the markup: the map, a slider for the day, one for the snow, a
// button that plays the year, and buttons for a closer look. Every word is in the markup, so it gets translated.
//
//   <div class="season-map" data-season-map="/data/seasons/"> … </div>
//
// Whenever its day changes, the map sends `season-map:day`, whose detail is the day of the year from 0.
//
// It downloads nothing before the reader moves something, and then only the pictures that day needs (about 0.5 MB each).
//
// OVER ANOTHER MAP, here or on another site. SeasonMap.cover(src) gives a canvas that shows only what is different from
// summer, so it lies over a map that is already there, and that map stays as sharp as it is:
//
//   SeasonMap.cover('data/seasons/').then(function (season) {
//     map.append(season.canvas);                   // over its picture, under everything drawn on it
//     season.show(season.day('Moacir', 42));      // a day, as a number
//     season.show(season.day('Adrian', 60), 0.5); // the same with snow, 0 to 1: how much is up to whoever has the weather
//   });
//
//   .canvas           lay it over the whole map (width and height 100%)
//   .day(month, date) the day's number: a Vraki month's name or its place in the year (0 to 3), and the date from 1
//   .look(day)        { from, to, part }: the season it is, the one that comes, and how much of the turn is done
//   .show(day, snow)  draws it. The promise is done when it's on the canvas; a later call wins over one still loading
//   .months           [[name, days], …]
// The promise fails without WebGL, without the files, or with a `format` this script doesn't know: the map then stays in
// summer. src may be another site's address, if that site lets others read its files (www.husbandoutworld.com does).
//
// SeasonMap.steps(rules) is only the steps, with no screen: tools/season_map_check.js tries them on the 180 worked examples.
// They are the same as src/atlas/seasons.ts and seasons/season_map.gdshader in Vraki Atlas: change them there first.
// It saves nothing and sends nothing.
(function (root) {
  'use strict';
  var FORMAT = 1, W = 2400, H = 1200;

  // ---- the steps
  function steps(rules) {
    if (rules.format !== FORMAT) throw new Error('season map: format ' + rules.format + ' is newer than this script');
    var year = 0, starts = rules.months.map(function (m) { year += m[1]; return year - m[1]; });
    function of(month, date) {
      var i = typeof month === 'number' ? month : rules.months.findIndex(function (m) { return m[0] === month; });
      if (!(i in starts)) throw new Error('season map: there is no month ' + month);
      return starts[i] + date - 1;
    }
    var turns = rules.turns.map(function (t) {   // a turn lasts until the end of its last day
      return { to: t.to, from: of(t.from[0], t.from[1]), until: of(t.until[0], t.until[1]) + 1 };
    });
    return {
      months: rules.months,
      day: of,
      look: function (day) {
        var now = ((day % year) + year) % year, i = turns.length - 1;
        while (i >= 0 && turns[i].from > now) i--;
        var t = turns[i < 0 ? turns.length - 1 : i];   // before the first turn it is still the last season of the old year
        if (i < 0 || now >= t.until) return { from: t.to, to: t.to, part: 1 };
        return { from: turns[(i || turns.length) - 1].to, to: t.to, part: (now - t.from) / (t.until - t.from) };
      }
    };
  }

  // ---- the drawing: what is different from summer, and clear where nothing is
  var VERTEX = 'attribute vec2 p; varying vec2 uv; void main() { uv = p * vec2(.5, -.5) + .5; gl_Position = vec4(p, 0., 1.); }';
  var FRAGMENT = [
    'precision highp float;',
    'varying vec2 uv; uniform sampler2D a, b, white, turn; uniform float part, snow, aIsSummer, bIsSummer;',
    'float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }',
    'float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);',
    '  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }',
    'vec4 over(vec4 one, vec3 two, float much) { return vec4(mix(one.rgb, two, much), mix(one.a, 1., much)); }',   // both times alpha
    'void main() {',
    '  vec2 px = uv * vec2(4000., 2000.);',
    '  vec4 one = aIsSummer > .5 ? vec4(0.) : vec4(texture2D(a, uv).rgb, 1.);',
    '  if (part > 0.) {',   // each tree has a number and turns when its time comes; the ground goes slowly, patch by patch
    '    vec3 who = texture2D(turn, uv).rgb;',
    '    float tree = .08 + .84 * fract(who.r * 7.31), ground = .3 + .4 * noise(px / 150.);',
    '    float much = mix(smoothstep(ground - .3, ground + .3, part), smoothstep(tree - .07, tree + .07, part), who.b);',
    '    one = bIsSummer > .5 ? one * (1. - much) : over(one, texture2D(b, uv).rgb, much);',
    '  }',
    '  if (snow > 0.) {',   // thin snow lies in spots first, thick snow everywhere
    '    float spot = noise(px / 26.) * .6 + noise(px / 9.) * .4;',
    '    one = over(one, texture2D(white, uv).rgb, smoothstep(spot - .2, spot + .2, snow * 1.45 - .22));',
    '  }',
    '  gl_FragColor = one;',
    '}'].join('\n');
  var SLOTS = ['a', 'b', 'white', 'turn'];

  function start(canvas) {
    var gl = canvas.getContext('webgl', { antialias: false, premultipliedAlpha: true, preserveDrawingBuffer: true });
    if (!gl) return null;
    var program = gl.createProgram();
    [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]].forEach(function (s) {
      var shader = gl.createShader(s[0]);
      gl.shaderSource(shader, s[1]); gl.compileShader(shader); gl.attachShader(program, shader);
    });
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return null;
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(gl.getAttribLocation(program, 'p'));
    gl.vertexAttribPointer(gl.getAttribLocation(program, 'p'), 2, gl.FLOAT, false, 0, 0);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.viewport(0, 0, W, H);
    var at = {};
    ['part', 'snow', 'aIsSummer', 'bIsSummer'].forEach(function (n) { at[n] = gl.getUniformLocation(program, n); });
    SLOTS.forEach(function (n, i) { gl.uniform1i(gl.getUniformLocation(program, n), i); });
    return { gl: gl, at: at };
  }

  function cover(src) {
    if (src.slice(-1) !== '/') src += '/';
    var canvas = document.createElement('canvas');
    canvas.width = W; canvas.height = H;
    canvas.setAttribute('aria-hidden', 'true');
    var it = start(canvas), pictures = {}, asked = 0, last = null;
    if (!it) return Promise.reject(new Error('season map: this browser has no WebGL'));

    function picture(name) {   // one download each, kept for the next day that needs it
      if (!pictures[name]) {
        pictures[name] = new Promise(function (done, fail) {
          var img = new Image();
          img.crossOrigin = 'anonymous';
          img.onload = function () { done(img); };
          img.onerror = function () { delete pictures[name]; fail(new Error('season map: ' + name + ' did not load')); };
          img.src = src + name + '.webp';
        }).then(function (img) {
          var gl = it.gl, texture = gl.createTexture(), sharp = name === 'turn' ? gl.NEAREST : gl.LINEAR;
          gl.activeTexture(gl.TEXTURE7);   // one that nothing else uses
          gl.bindTexture(gl.TEXTURE_2D, texture);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
          [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, sharp],
           [gl.TEXTURE_MAG_FILTER, sharp]].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p[0], p[1]); });
          return texture;
        });
      }
      return pictures[name];
    }

    function draw(look, snow, textures) {
      var gl = it.gl, turning = look.from !== look.to;
      SLOTS.forEach(function (n, i) {
        gl.activeTexture(gl.TEXTURE0 + i);
        gl.bindTexture(gl.TEXTURE_2D, textures[n] || null);
      });
      gl.uniform1f(it.at.part, turning ? look.part : 0);
      gl.uniform1f(it.at.snow, snow);
      gl.uniform1f(it.at.aIsSummer, look.from === 'summer' ? 1 : 0);
      gl.uniform1f(it.at.bIsSummer, look.to === 'summer' ? 1 : 0);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }

    return fetch(src + 'seasons.json').then(function (r) {
      if (!r.ok) throw new Error('season map: seasons.json: ' + r.status);
      return r.json();
    }).then(function (rules) {
      var S = steps(rules);
      function show(day, snow) {
        var me = ++asked, look = S.look(day), white = Math.min(1, Math.max(0, snow || 0)), need = {};
        last = [day, snow];
        if (look.from !== 'summer') need.a = picture(look.from);
        if (look.from !== look.to) { need.turn = picture('turn'); if (look.to !== 'summer') need.b = picture(look.to); }
        if (white) need.white = picture('snow');
        var names = Object.keys(need);
        return Promise.all(names.map(function (n) { return need[n]; })).then(function (got) {
          if (me !== asked) return;
          var textures = {};
          names.forEach(function (n, i) { textures[n] = got[i]; });
          draw(look, white, textures);
        });
      }
      canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); pictures = {}; });
      canvas.addEventListener('webglcontextrestored', function () { it = start(canvas); if (it && last) show(last[0], last[1]); });
      return { canvas: canvas, months: S.months, day: S.day, look: S.look, show: show };
    });
  }

  // ---- the component on a page
  function setup(el) {
    if (el.dataset.ready) return;
    el.dataset.ready = '1';
    var find = function (s) { return el.querySelector(s); };
    var inner = find('.season-map__inner'), tools = find('.season-map__tools'), day = find('[data-season-day]'), snow = find('[data-season-snow]');
    var name = find('[data-season-name]'), date = find('[data-season-date]'), play = find('[data-season-play]');
    var calm = root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var season = null, coming = null, timer = 0;
    var word = function (k) { return find('.season-map__words [data-k="' + k + '"]').textContent; };
    if (!root.WebGLRenderingContext) return;   // the picture stays, with no controls that would do nothing
    tools.hidden = false;

    function say() {
      var look = season.look(+day.value), n = +day.value, m = 0;
      while (n >= season.months[m][1]) n -= season.months[m++][1];
      var where = word('month-' + m) + ' ' + (n + 1);
      name.textContent = look.from === look.to ? word(look.to) : word('turning').replace('{from}', word(look.from)).replace('{to}', word(look.to));
      date.textContent = where;
      el.dispatchEvent(new CustomEvent('season-map:day', { bubbles: true, detail: +day.value }));
      day.setAttribute('aria-valuetext', where + ', ' + name.textContent);
      snow.setAttribute('aria-valuetext', snow.value + '%');
    }
    function get() {   // the first time something is moved
      if (!coming) {
        name.textContent = word('loading');
        coming = cover(el.dataset.seasonMap).then(function (s) { season = s; inner.appendChild(s.canvas); });
      }
      return coming;
    }
    function failed() { stop(); name.textContent = word('failed'); date.textContent = ''; }
    function paint() {
      return get().then(function () { say(); return season.show(+day.value, snow.value / 100); }).catch(failed);
    }
    function stop() { clearTimeout(timer); timer = 0; pressed(false); }
    function pressed(on) {
      play.setAttribute('aria-pressed', on ? 'true' : 'false');
      play.querySelector('[data-k="play"]').hidden = on;
      play.querySelector('[data-k="stop"]').hidden = !on;
    }
    function step() {   // one day after another, never faster than they can be drawn; it waits while nobody can see it
      paint().then(function () {
        if (!timer) return;
        timer = setTimeout(function () {
          var box = el.getBoundingClientRect();
          if (!document.hidden && box.bottom > 0 && box.top < root.innerHeight) day.value = (+day.value + 1) % (+day.max + 1);
          step();
        }, 60);
      });
    }
    day.addEventListener('input', function () { stop(); paint(); });
    snow.addEventListener('input', paint);
    play.addEventListener('click', function () { if (timer) return stop(); timer = 1; pressed(true); step(); });
    if (calm) inner.style.transition = 'none';
    el.addEventListener('click', function (e) {
      var spot = e.target.closest('[data-season-spot]');
      if (!spot) return;
      el.querySelectorAll('[data-season-spot]').forEach(function (b) { b.setAttribute('aria-pressed', b === spot ? 'true' : 'false'); });
      var at = spot.dataset.seasonSpot.split(',').map(Number), z = at[2];
      var shift = function (v) { return Math.min(0, Math.max(1 - z, .5 - v * z)) * 100; };   // never past the map's edge
      inner.style.transform = 'translate(' + shift(at[0]) + '%, ' + shift(at[1]) + '%) scale(' + z + ')';
    });
  }

  root.SeasonMap = { steps: steps, cover: cover, setup: setup };
  if (typeof module !== 'undefined' && module.exports) module.exports = root.SeasonMap;
  if (typeof document !== 'undefined') document.querySelectorAll('[data-season-map]').forEach(setup);
})(typeof window !== 'undefined' ? window : globalThis);
