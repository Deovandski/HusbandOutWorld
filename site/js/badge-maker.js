// BadgeMaker (reusable component): readers make their own Forway badge and save it as a picture, a drawing or a page to
// print. HTML: badge_maker_html() in tools/badge_maker.py; styles: site/css/badge-maker.css. No other script is needed.
//
//   <div class="badge-maker" data-badge-maker data-art="/data/badge-maker/" data-version="?v=1a2b3c">…</div>
//
// - data-art is the folder with the pictures (front-green, back-green, front-black, back-black, lit, ball-<name>, all
//   .webp) and glyphs.json, the outlines of the Vraki typeface. They load when the badge is near the screen.
// - The ranks and the ready-made badges are the JSON inside it. Every word it shows is in its HTML, so translations
//   reach it; {name}, {rank} and {energy} are filled in here.
// - The badge is in the address after the # (n name, p place, g guild, r rank, e energy), so a link opens the same one.
//   A browser never sends that part to the server. It saves nothing and sends nothing.
// - On any page but its own (a FastTab on the Playground), a link with data-badge-page inside it leads to its own page.
//   Then this page's address is left alone, and "Copy a link" gives the badge on its own page.
// - Everything that is saved is drawn from one list of parts (parts()), so the picture on the page, the pictures, the
//   SVG and the PDF are the same badge.
(function () {
  // The badge in the illustrators' own pixels: the wood is W x H, PAD is the room the corner balls need around it.
  var W = 1003, H = 754, PAD = 40, GAP = 100, BALL = 68;
  var TEXT = { x: 71, y: [126, 251], scale: 0.0702, width: 876, mid: -262, bold: 2.2 };   // two lines; letters are 1000 units
  // The thermometer: where 1 to 5 are on the thin bar and 6 to 10 on the thick one, as the novel says, further and further apart.
  var MARKS = [[118, 135, 192, 341, 574, 975], [118, 135, 190, 341, 575, 976]];
  var HEAT = { top: 400, middle: 527, bottom: 680, bulb: 118, fade: 36 };
  var MM = 85.6 / W;                                                                       // a credit card is 85.6 mm wide

  document.querySelectorAll('[data-badge-maker]').forEach(setUp);

  function setUp(root) {
    var data = JSON.parse(root.querySelector('script[type="application/json"]').textContent);
    var form = root.querySelector('.badge-maker__form'), save = root.querySelector('.badge-maker__save');
    var canvas = root.querySelector('canvas'), status = root.querySelector('.badge-maker__status');
    var side = 'front', files = {}, glyphs = null, waiting = 0, addressTimer = 0;
    var own = root.querySelector('a[data-badge-page]');
    var word = function (k) { return root.querySelector('[data-k="' + k + '"]').textContent; };
    var rankInputs = Array.prototype.slice.call(form.querySelectorAll('input[type="radio"]'));

    // ---- the badge, as the form has it
    function badge() {
      var on = rankInputs.filter(function (r) { return r.checked; })[0] || rankInputs[0];
      return { name: form.elements.name.value, place: form.elements.place.value, guild: form.elements.guild.value,
        rank: on.value, label: on.parentNode.querySelector('[data-label]').textContent, energy: +form.elements.energy.value };
    }

    function fillIn(b) {
      ['name', 'place', 'guild', 'energy'].forEach(function (k) { if (b[k] !== undefined) form.elements[k].value = b[k]; });
      rankInputs.forEach(function (r) { if (b.rank && data.ranks[b.rank]) r.checked = r.value === b.rank; });
    }

    // ---- the address
    function link() {
      var b = badge(), q = new URLSearchParams();
      [['n', b.name], ['p', b.place], ['g', b.guild], ['r', b.rank], ['e', b.energy]].forEach(function (x) { q.set(x[0], x[1]); });
      return (own || location).href.split('#')[0] + '#' + q;
    }
    function fromAddress() {
      var q = new URLSearchParams(location.hash.slice(1));
      if (own || !q.has('n')) return false;
      var cut = function (k, max) { return (q.get(k) || '').slice(0, max); };
      fillIn({ name: cut('n', 24), place: cut('p', 24), guild: cut('g', 32), rank: q.get('r'), energy: Math.min(10, Math.max(0, +q.get('e') || 0)) });
      return true;
    }
    function toAddress() {                    // after a pause: browsers refuse a new address on every key
      if (own) return;
      clearTimeout(addressTimer);
      addressTimer = setTimeout(function () { try { history.replaceState(history.state, '', link()); } catch (e) { /* not worth stopping for */ } }, 400);
    }

    // ---- loading, once, when the badge is near the screen
    function get(name) {
      return files[name] = files[name] || new Promise(function (ok, no) {
        var im = new Image();
        im.onload = function () { files[name].im = im; ok(im); };
        im.onerror = function () { delete files[name]; no(new Error(name)); };
        im.src = root.dataset.art + name + '.webp' + root.dataset.version;
      });
    }
    function getGlyphs() {
      return glyphs ? Promise.resolve(glyphs) : fetch(root.dataset.art + 'glyphs.json' + root.dataset.version)
        .then(function (r) { if (!r.ok) throw new Error('glyphs'); return r.json(); }).then(function (g) { return glyphs = g; });
    }
    function need(b, sides) {
      var r = data.ranks[b.rank], names = sides.map(function (s) { return s + '-' + r.wood; })
        .concat(r.balls.map(function (x) { return 'ball-' + x; }), b.energy > 0 ? ['lit'] : []);
      return Promise.all([getGlyphs()].concat(names.map(get)));
    }

    // ---- what's on one side of it: pictures and letters, bottom first
    function parts(b, which) {
      var r = data.ranks[b.rank], balls = r.balls.slice();
      if (which === 'back') balls = [balls[1], balls[0], balls[3], balls[2]];              // turned over, left is right
      var out = [{ image: which + '-' + r.wood, x: 0, y: 0, w: W, h: H }];
      if (which === 'front') {
        if (b.energy > 0) out.push({ image: 'lit', x: 0, y: 0, w: W, h: H, show: heat(b.energy) });
        out.push({ letters: lines(b), color: r.ink });
      }
      [[0, 0], [W, 0], [W, H], [0, H]].forEach(function (c, i) {
        out.push({ image: 'ball-' + balls[i], x: c[0] - BALL / 2, y: c[1] - BALL / 2, w: BALL, h: BALL });
      });
      return out;
    }

    // The two lines of a badge: NAME PLACE, then the guild. Both shrink together when one is too long.
    function lines(b) {
      var texts = [spell(b.name + ' ' + b.place), spell(b.guild)];
      var width = function (t) { return Array.prototype.reduce.call(t, function (n, c) { return n + glyphs[c][0]; }, 0); };
      var scale = Math.min(TEXT.scale, TEXT.width / Math.max(width(texts[0]), width(texts[1]), 1));
      return { scale: scale, lines: texts.map(function (t, i) {
        var x = 0;
        return { y: TEXT.y[i] - TEXT.mid * scale, glyphs: Array.prototype.map.call(t, function (c) {
          var g = { x: TEXT.x + x * scale, d: glyphs[c][1] };
          x += glyphs[c][0];
          return g;
        }).filter(function (g) { return g.d; }) };
      }) };
    }
    function spell(text) { return latin(text).split('').filter(function (c) { return glyphs[c]; }).join(''); }

    function draw(ctx, b, which) {
      parts(b, which).forEach(function (p) {
        if (p.image && p.show) {
          var s = ctx.getTransform().a, tmp = document.createElement('canvas'), t;
          tmp.width = Math.ceil(W * s); tmp.height = Math.ceil((HEAT.bottom - HEAT.top) * s);
          t = tmp.getContext('2d');
          t.setTransform(s, 0, 0, s, 0, -HEAT.top * s);
          p.show.forEach(function (r) {
            var g = t.createLinearGradient(r.from, 0, r.to, 0);
            g.addColorStop(0, '#fff'); g.addColorStop(1, r.fades ? 'rgba(255,255,255,0)' : '#fff');
            t.fillStyle = g; t.fillRect(r.x, r.y, r.w, r.h);
          });
          t.globalCompositeOperation = 'source-in';
          t.drawImage(files[p.image].im, p.x, p.y, p.w, p.h);
          ctx.drawImage(tmp, 0, HEAT.top, tmp.width / s, tmp.height / s);
        } else if (p.image) {
          ctx.drawImage(files[p.image].im, p.x, p.y, p.w, p.h);
        } else {
          ctx.fillStyle = ctx.strokeStyle = p.color;
          ctx.lineJoin = 'round';
          ctx.lineWidth = TEXT.bold / p.letters.scale;
          p.letters.lines.forEach(function (l) {
            l.glyphs.forEach(function (g) {
              var path = new Path2D(g.d);
              ctx.save(); ctx.translate(g.x, l.y); ctx.scale(p.letters.scale, p.letters.scale);
              ctx.fill(path); ctx.stroke(path); ctx.restore();
            });
          });
        }
      });
    }

    // One or both sides on a canvas, s pixels for each of the badge's own.
    function picture(to, b, sides, s, background) {
      var size = sizeOf(sides), ctx = to.getContext('2d');
      to.width = Math.round(size[0] * s); to.height = Math.round(size[1] * s);
      if (background) { ctx.fillStyle = background; ctx.fillRect(0, 0, to.width, to.height); }
      ctx.imageSmoothingQuality = 'high';
      sides.forEach(function (which, i) {
        ctx.setTransform(s, 0, 0, s, (PAD + i * (W + GAP)) * s, PAD * s);
        draw(ctx, b, which);
      });
      return to;
    }

    // ---- the page
    function show() {
      var b = badge(), id = ++waiting, name = latin(b.name), place = latin(b.place), guild = latin(b.guild);
      var said = root.querySelector('[data-said]'), lost = [b.name, b.place, b.guild].some(function (t) { return dropped(t); });
      // a guild named after the owner's place loses it when it is said: Itagiba Sanbi Royal, not Itagiba Sanbi Sanbi-Royal
      if (place && guild.toLowerCase().replace('-', ' ').indexOf(place.toLowerCase() + ' ') === 0) guild = guild.slice(place.length + 1);
      said.hidden = false;
      said.querySelector('strong').textContent = [name, place, guild].filter(Boolean).join(' ');
      root.querySelector('[data-letters]').hidden = !lost;
      form.querySelector('output').textContent = b.energy;
      canvas.setAttribute('aria-label', word('alt_' + side).replace('{name}', latin(b.name + ' ' + b.place) + (b.guild ? ', ' + latin(b.guild) : ''))
        .replace('{rank}', b.label).replace('{energy}', b.energy));
      return need(b, [side]).then(function () {
        if (id !== waiting) return;                                                         // a newer badge is on its way
        picture(canvas, b, [side], Math.min(2, Math.max(1, (window.devicePixelRatio || 1) * canvas.parentNode.clientWidth / (W + 2 * PAD))));
        canvas.hidden = false;
        if (status.dataset.is === 'broken') say('');
      }, function () { say('broken'); });
    }
    function say(k) { status.dataset.is = k; status.textContent = k && word(k); }

    // ---- saving
    function make(format) {
      var b = badge(), part = save.elements.part.value, sides = part === 'both' ? ['front', 'back'] : [part];
      var clear = save.elements.clear.checked, slug = spellName(b), size = +save.elements.size.value;
      if (format === 'pdf') sides = ['front', 'back'];
      var file = function (blob, ext) {
        return new File([blob], 'vraki-badge' + (slug ? '-' + slug : '') + (sides.length > 1 ? '' : '-' + sides[0]) + '.' + ext, { type: blob.type });
      };
      return need(b, sides).then(function () {
        if (format === 'svg') return file(new Blob([svg(b, sides, clear)], { type: 'image/svg+xml' }), 'svg');
        if (format === 'pdf') return pdf(b, sides).then(function (blob) { return file(blob, 'pdf'); });
        var type = { png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp' }[format];
        return toBlob(picture(document.createElement('canvas'), b, sides, size, clear && format !== 'jpg' ? '' : '#fff'), type)
          .then(function (blob) { return file(blob, format); });
      });
    }
    function spellName(b) { return latin(b.name + ' ' + b.place).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }

    // The same parts as an SVG. Its letters are shapes, so it needs no font, and it stays sharp at any size; the wood is
    // the illustrators' picture inside it.
    function svg(b, sides, clear) {
      var size = sizeOf(sides), defs = '', body = '', ids = {};
      sides.forEach(function (which, i) {
        body += '<g transform="translate(' + (PAD + i * (W + GAP)) + ' ' + PAD + ')">';
        parts(b, which).forEach(function (p) {
          if (p.image) {
            var id = p.image;
            if (!ids[id]) {
              ids[id] = true;
              var y = p.show ? HEAT.top : 0, h = p.show ? HEAT.bottom - HEAT.top : p.h;      // only the thermometer of "lit"
              defs += '<image id="' + id + '" width="' + p.w + '" height="' + h + '" href="' + asData(files[id].im, p.w, p.h, y, h, /^(front|back)/.test(id)) + '"/>';
            }
            if (p.show) {
              var mask = p.show.map(function (r, n) {
                if (r.fades) defs += '<linearGradient id="fade' + n + '" gradientUnits="userSpaceOnUse" x1="' + r.from + '" x2="' + r.to + '" y1="0" y2="0"><stop stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>';
                return '<rect x="' + r.x + '" y="' + r.y + '" width="' + r.w + '" height="' + r.h + '" fill="' + (r.fades ? 'url(#fade' + n + ')' : '#fff') + '"/>';
              }).join('');
              defs += '<mask id="heat" maskUnits="userSpaceOnUse" x="0" y="0" width="' + W + '" height="' + H + '">' + mask + '</mask>';
            }
            body += (p.show ? '<g mask="url(#heat)">' : '') + '<use href="#' + id + '" x="' + p.x + '" y="' + (p.show ? HEAT.top : p.y) + '"/>' + (p.show ? '</g>' : '');
          } else {
            body += '<g fill="' + p.color + '" stroke="' + p.color + '" stroke-linejoin="round" stroke-width="' + round(TEXT.bold / p.letters.scale) + '">';
            p.letters.lines.forEach(function (l) {
              l.glyphs.forEach(function (g) {
                body += '<path transform="translate(' + round(g.x) + ' ' + round(l.y) + ') scale(' + p.letters.scale.toFixed(5) + ')" d="' + g.d + '"/>';
              });
            });
            body += '</g>';
          }
        });
        body += '</g>';
      });
      return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + size[0] + ' ' + size[1] + '" width="' + size[0] + '" height="' + size[1] + '">' +
        '<title>' + spellName(b) + '</title><desc>' + CREDIT + '</desc><defs>' + defs + '</defs>' +
        (clear ? '' : '<rect width="100%" height="100%" fill="#fff"/>') + body + '</svg>';
    }

    // One A4 page with both sides in their real size, side by side.
    function pdf(b, sides) {
      var c = picture(document.createElement('canvas'), b, sides, 2, '#fff');
      return toBlob(c, 'image/jpeg', .93).then(function (blob) { return blob.arrayBuffer(); }).then(function (jpg) {
        var pt = 72 / 25.4 * MM, size = sizeOf(sides), w = size[0] * pt, h = size[1] * pt, x = (595.28 - w) / 2, y = 841.89 - 60 - h;
        var page = 'q ' + round(w) + ' 0 0 ' + round(h) + ' ' + round(x) + ' ' + round(y) + ' cm /Badge Do Q\n' +
          'BT /F 7 Tf 0.4 g ' + round(x + PAD * pt) + ' ' + round(y - 14) + ' Td (' + CREDIT.replace(/[()\\]/g, '\\$&') + ') Tj ET';
        var objects = ['<< /Type /Catalog /Pages 2 0 R >>', '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
          '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Contents 4 0 R /Resources << /Font << /F 5 0 R >> /XObject << /Badge 6 0 R >> >> >>',
          '<< /Length ' + page.length + ' >>\nstream\n' + page + '\nendstream', '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
          ['<< /Type /XObject /Subtype /Image /Width ' + c.width + ' /Height ' + c.height + ' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ' + jpg.byteLength + ' >>\nstream\n', jpg, '\nendstream'],
          '<< /Title (Vraki badge ' + spellName(b) + ') /Subject (' + CREDIT.replace(/[()\\]/g, '\\$&') + ') >>'];
        var out = ['%PDF-1.4\n'], at = 9, table = '';
        objects.forEach(function (o, i) {
          table += ('000000000' + at).slice(-10) + ' 00000 n \n';
          [(i + 1) + ' 0 obj\n'].concat(o, '\nendobj\n').forEach(function (piece) { out.push(piece); at += piece.byteLength || piece.length; });
        });
        out.push('xref\n0 ' + (objects.length + 1) + '\n0000000000 65535 f \n' + table + 'trailer\n<< /Size ' + (objects.length + 1) + ' /Root 1 0 R /Info 7 0 R >>\nstartxref\n' + at + '\n%%EOF\n');
        return new Blob(out, { type: 'application/pdf' });
      });
    }

    // ---- the buttons
    function busy(work, done) {
      say('working');
      return work.then(function (r) { say(done || ''); return r; }, function (e) { say(e && e.name === 'AbortError' ? '' : 'failed'); });
    }
    var actions = {
      copy: function () {     // the promise goes in as it is: Safari only copies when it is handed over inside the press
        var item;
        try { item = new ClipboardItem({ 'image/png': make('png') }); } catch (e) { return busy(Promise.reject(e)); }
        busy(navigator.clipboard.write([item]), 'copied');
      },
      link: function () { busy(navigator.clipboard ? navigator.clipboard.writeText(link()) : Promise.reject(), 'linked'); },
      share: function () { busy(make(save.elements.format.value).then(function (f) { return navigator.share({ files: [f] }); })); }
    };
    save.addEventListener('submit', function (e) {
      e.preventDefault();
      busy(make(save.elements.format.value).then(function (f) {
        var a = document.createElement('a');
        a.href = URL.createObjectURL(f); a.download = f.name;
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 60000);
      }), 'saved');
    });
    save.addEventListener('click', function (e) { var b = e.target.closest('[data-do]'); if (b) actions[b.dataset.do](); });
    save.addEventListener('change', options);
    function options() {      // only what the format has
      var f = save.elements.format.value, row = function (k, on) { save.querySelector('[data-row="' + k + '"]').hidden = !on; };
      row('part', f !== 'pdf'); row('size', f !== 'svg' && f !== 'pdf'); row('clear', f !== 'jpg' && f !== 'pdf'); row('pdf', f === 'pdf');
      say('');
    }
    form.addEventListener('submit', function (e) { e.preventDefault(); });
    form.addEventListener('input', function () { show(); toAddress(); });
    form.addEventListener('click', function (e) {
      var p = e.target.closest('[data-preset]');
      if (p) { fillIn(data.presets[p.dataset.preset]); show(); toAddress(); }
    });
    root.querySelector('[data-side]').addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      side = b.value;
      this.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      save.elements.part.value = side;
      show();
    });
    window.addEventListener('hashchange', function () { if (fromAddress()) show(); });

    // only what this browser can do
    var small = document.createElement('canvas');
    small.width = small.height = 1;
    if (small.toDataURL('image/webp').indexOf('data:image/webp') !== 0) save.querySelector('option[value="webp"]').remove();
    root.querySelector('[data-do="copy"]').hidden = !(window.ClipboardItem && navigator.clipboard && navigator.clipboard.write);
    try { root.querySelector('[data-do="share"]').hidden = !navigator.canShare({ files: [new File([''], 'a.png', { type: 'image/png' })] }); } catch (e) { /* no sharing here */ }

    options();
    fromAddress();
    if (window.IntersectionObserver) {
      var near = new IntersectionObserver(function (seen) {
        if (seen.some(function (s) { return s.isIntersecting; })) { near.disconnect(); show(); }
      }, { rootMargin: '300px' });
      near.observe(root);
    } else show();
  }

  var CREDIT = 'Made at www.husbandoutworld.com/badge-maker. Badge art by Mitsukiven and Feiourm. Vraki typeface (c) 2024 Deovandski Skibinski Junior, https://husbandoutworld.com/';

  // Which part of the lit thermometer shows: the half bulb and the bar of 1 to 5, then those of 6 to 10. The light ends
  // softly, halfway through at the energy's own spot.
  function heat(e) {
    var out = [];
    [[HEAT.top, HEAT.middle, e], [HEAT.middle, HEAT.bottom, e - 5]].forEach(function (half, i) {
      var n = half[2];
      if (n <= 0) return;
      var h = half[1] - half[0], low = Math.min(4, Math.floor(n)), m = MARKS[i];
      out.push({ x: 0, y: half[0], w: HEAT.bulb, h: h, from: 0, to: 1 });
      if (n > 5 || e >= 10) out.push({ x: HEAT.bulb, y: half[0], w: W - HEAT.bulb, h: h, from: 0, to: 1 });
      else {
        var at = m[low] + (m[low + 1] - m[low]) * (n - low), from = Math.max(HEAT.bulb, at - HEAT.fade / 2), to = Math.min(W, at + HEAT.fade / 2);
        out.push({ x: HEAT.bulb, y: half[0], w: to - HEAT.bulb, h: h, from: from, to: to, fades: true });
      }
    });
    return out;
  }

  // A to Z only, and each word starts with its capital, which has a shape of its own.
  function latin(text) {
    return text.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/ß/g, 'ss').replace(/[æÆ]/g, 'ae').replace(/[œŒ]/g, 'oe')
      .replace(/[øØ]/g, 'o').replace(/[łŁ]/g, 'l').replace(/[đĐ]/g, 'd').replace(/ı/g, 'i').replace(/[‘’ʼ`]/g, "'").replace(/[–—]/g, '-')
      .replace(/[^A-Za-z0-9 '\-.,!?()]/g, '').replace(/\s+/g, ' ').trim()
      .replace(/(^|[ \-])([a-z])/g, function (_, a, c) { return a + c.toUpperCase(); });
  }
  function dropped(text) { return /[^\s]/.test(text) && latin(text).replace(/\s/g, '').length < text.normalize('NFKD').replace(/[\u0300-\u036f\s]/g, '').length; }
  function sizeOf(sides) { return [2 * PAD + W + (sides.length - 1) * (W + GAP), 2 * PAD + H]; }
  function round(n) { return Math.round(n * 100) / 100; }
  function toBlob(canvas, type, quality) {
    return new Promise(function (ok, no) {
      canvas.toBlob(function (blob) { blob && blob.type === type ? ok(blob) : no(new Error(type)); }, type, quality || .92);
    });
  }
  // A strip of a picture as text, for the inside of an SVG: JPG for the wood, PNG for what is see-through.
  function asData(im, w, h, y, high, solid) {
    var c = document.createElement('canvas'), s = im.naturalWidth / w;
    c.width = Math.round(w * s); c.height = Math.round(high * s);
    c.getContext('2d').drawImage(im, 0, -y * s, im.naturalWidth, im.naturalHeight);
    return solid ? c.toDataURL('image/jpeg', .92) : c.toDataURL('image/png');
  }
})();
