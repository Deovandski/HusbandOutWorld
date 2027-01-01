import { a as e, c as t, n, o as r, r as i, s as a, t as o } from "./place-weather-B4Ipeu8U.js";
import { d as s } from "./words-DE5xpdtG.js";
import { t as c } from "./scene-C20q0BSc.js";
// src/scripts/atlas/sky.ts
var l = 3, u = (e, t = 0, n = 1) => Math.min(n, Math.max(t, e)), d = class {
	place = "over";
	app;
	sky;
	moments = null;
	pictures = /* @__PURE__ */ new Map();
	clouds = document.createElement("canvas");
	tile = function() {
		let e = document.createElement("canvas");
		e.width = 128, e.height = 128;
		let t = e.getContext("2d"), n = t.createImageData(128, 128), r = (e, t, n) => {
			let r = Math.imul(e % n + 1, 374761393) ^ Math.imul(t % n + 1, 668265263) ^ Math.imul(n, 0x7fffffff);
			return r = Math.imul(r ^ r >>> 15, 0x85ebca77), (((r = Math.imul(r ^ r >>> 13, 0xc2b2ae3d)) ^ r >>> 16) >>> 0) / 4294967296;
		}, i = (e) => e * e * (3 - 2 * e), a = (e, t, n) => {
			let a = e / 128 * n, o = t / 128 * n, s = Math.floor(a), c = Math.floor(o), l = i(a - s), u = i(o - c);
			return (r(s, c, n) * (1 - l) + r(s + 1, c, n) * l) * (1 - u) + (r(s, c + 1, n) * (1 - l) + r(s + 1, c + 1, n) * l) * u;
		};
		for (let e = 0; e < 128; e++) for (let t = 0; t < 128; t++) {
			let r = .5 * a(t, e, 5) + .3 * a(t, e, 11) + .2 * a(t, e, 23);
			n.data[(e * 128 + t) * 4 + 3] = 255 * .92 * i(u((r - .3) / .4));
		}
		return t.putImageData(n, 0, 0), e;
	}();
	line;
	day = NaN;
	time = 0;
	seconds = 0;
	flash = {
		left: 0,
		at: [0, 0]
	};
	over = {
		town: "",
		parts: /* @__PURE__ */ new Map()
	};
	constructor(e, t) {
		this.app = e, this.sky = new a(n, e.world.size, (t) => n.climate(n.zoneClimate[r(e, t)] ?? "coast")), this.line = new i(t);
	}
	hide() {
		this.line.hide();
	}
	paint(e, t, n, r) {
		let i = performance.now(), a = n === this.day ? 0 : Math.min(.1, (i - this.time) / 1e3), { view: o } = this.app;
		this.time = i, this.day = n, a > 0 && (this.seconds += s(a, this.app.pace));
		let c = e.canvas.clientWidth, l = e.canvas.clientHeight;
		o === "world" ? this.world(e, t, n, r, c, l, a) : this.town(e, o, t, n, r, c, l, a), this.line.say(this.app, n);
	}
	world(e, t, n, r, i, s, c) {
		let { sky: d } = this, f = a.step(n);
		if (this.moments?.[1].step === f) {
			let [e, t, n] = this.moments;
			this.pictures.delete(e), this.moments = [
				t,
				n,
				d.start(f + 2)
			];
		} else this.moments?.[0].step !== f && (this.pictures.clear(), this.moments = [
			d.start(f),
			d.start(f + 1),
			d.start(f + 2)
		]);
		let [p, m, h] = this.moments, g = u((n - a.day(f)) / .125);
		d.more(p), d.more(m), c > 0 && d.more(h, 240);
		let _ = u((t.k - .8) / 3), [v, y] = o.drift, b = [d.wide * 40 * t.k / l, d.high * 40 * t.k / l];
		this.keepOn(e, r([0, 0]), r(this.app.world.size)), this.cover(e, i, s, .8 - .35 * _, (e) => {
			for (let [t, i, o] of [[
				p,
				1 - g,
				n - a.day(f)
			], [
				m,
				g,
				n - a.day(f + 1)
			]]) {
				let [n, a] = r([-80 + v * o, -80 + y * o]);
				e.globalAlpha = i, e.drawImage(this.picture(t), n / l, a / l, b[0], b[1]);
			}
		}, t.k, r([v * n % 5120, y * n % 5120]));
		let x = (e, n) => d.kind(g < .5 ? p : m, [t.x0 + e / t.k, t.y0 + n / t.k]);
		this.fall(e, i, s, t.k < .8 ? .7 : 1 + _, (e, t) => [x(e, t), 1]), this.lightning(e, i, s, c, () => {
			for (let e = 0; e < 12; e++) {
				let e = Math.random() * i, t = Math.random() * s;
				if (x(e, t) === "storm") return [e, t];
			}
			return null;
		}, Math.max(90, 260 * t.k));
	}
	picture(e) {
		let t = this.pictures.get(e);
		if (t) return t;
		t = document.createElement("canvas"), t.width = this.sky.wide, t.height = this.sky.high;
		let n = t.getContext("2d"), r = n.createImageData(t.width, t.height);
		for (let t = 0; t < e.colours.length; t++) r.data[t] = t % 4 == 3 ? e.colours[t] * 255 : e.colours[t];
		return n.putImageData(r, 0, 0), this.pictures.set(e, t), t;
	}
	town(n, r, i, a, o, l, d, f) {
		let p = e(this.app, r, a), { over: m, app: h } = this, g = c(h);
		if (!p || g.inside) return;
		let { weather: _, always: v } = p;
		this.keepOn(n, o(g.from), o(g.to)), m.town === r && f || (m.town = r, m.parts = /* @__PURE__ */ new Map([[_.kind, 1]]));
		let y = s(f, h.pace) / 3;
		m.parts.has(_.kind) || m.parts.set(_.kind, 0);
		for (let [e, t] of m.parts) {
			let n = u(t + (e === _.kind ? y : -y));
			n > 0 || e === _.kind ? m.parts.set(e, n) : m.parts.delete(e);
		}
		this.cover(n, l, d, .62, (e) => {
			for (let [n, r] of m.parts) {
				let { cloud: i, covers: a } = t({
					kind: n,
					fog: v
				});
				e.globalAlpha = r * a, e.fillStyle = `rgb(${i.join()})`, e.fillRect(0, 0, l, d);
			}
		}, 1, [-a * 180 - i.x0 * i.k, -a * 100 - i.y0 * i.k]);
		let b = ["clear", 0];
		for (let e of m.parts) e[1] > b[1] && (b = e);
		this.fall(n, l, d, 2, () => b), this.lightning(n, l, d, f, () => b[0] === "storm" ? [Math.random() * l, Math.random() * d] : null, 500);
	}
	keepOn(e, [t, n], [r, i]) {
		e.beginPath(), e.rect(t, n, r - t, i - n), e.clip();
	}
	cover(e, t, n, r, i, a, [o, s]) {
		let { clouds: c, tile: u } = this, d = Math.ceil(t / l), f = Math.ceil(n / l);
		if (!d || !f) return;
		(c.width !== d || c.height !== f) && (c.width = d, c.height = f);
		let p = c.getContext("2d");
		p.setTransform(1, 0, 0, 1, 0, 0), p.globalCompositeOperation = "source-over", p.clearRect(0, 0, d, f), i(p);
		let m = 640 * a * 2 ** -Math.round(Math.log2(a / .5)) / l, h = m / u.width, g = p.createPattern(u, "repeat");
		g.setTransform(new DOMMatrix([
			h,
			0,
			0,
			h,
			o / l % m,
			s / l % m
		])), p.globalCompositeOperation = "destination-out", p.globalAlpha = 1, p.fillStyle = g, p.fillRect(0, 0, d, f), e.globalAlpha = r, e.imageSmoothingEnabled = !1, e.drawImage(c, 0, 0, d * l, f * l);
	}
	fall(e, t, n, r, i) {
		let { seconds: a } = this, o = Math.min(500, t * n / (1500 * r)), s = {
			rain: new Path2D(),
			storm: new Path2D(),
			snow: new Path2D()
		}, c = 1;
		for (let e = 0; e < o; e++) {
			let o = e * .618034 % 1, l = e * .754878 % 1, u = e % 4, d = (l * n + a * 170 * r) % n, f = (o * t - a * 30 * r + 1e5 * t) % t, [p, m] = i(f, d);
			if (p === "rain" || p === "storm") {
				if (p === "rain" && e % 3 == 0) continue;
				c = m, s[p].moveTo(f, d), s[p].lineTo(f - 2 * r, d + (p === "storm" ? 7 : 5) * r);
			}
			let h = (l * n + a * (18 + u * 5) * r) % n, g = (o * t + Math.sin(a * .8 + e) * 6 * r + t) % t, [_, v] = i(g, h);
			if (_ === "snow") {
				c = v;
				let t = (e % 3 ? 1 : 2) * r;
				s.snow.rect(Math.round(g), Math.round(h), t, t);
			}
		}
		e.globalAlpha = c, e.lineWidth = Math.max(1, r * .8), e.strokeStyle = "rgba(40, 74, 128, .75)", e.stroke(s.rain), e.strokeStyle = "rgba(206, 224, 250, .85)", e.stroke(s.storm), e.fillStyle = "rgba(255, 255, 255, .95)", e.fill(s.snow);
	}
	lightning(e, t, n, r, i, a) {
		let { flash: o } = this;
		if (o.left = Math.max(0, o.left - r * 2.5), !o.left && Math.random() < r * .12) {
			let e = i();
			e && (o.left = 1, o.at = e);
		}
		if (!o.left || !r) return;
		let [s, c] = o.at, l = e.createRadialGradient(s, c, 0, s, c, a);
		l.addColorStop(0, `rgba(255, 255, 255, ${.5 * o.left})`), l.addColorStop(1, "rgba(255, 255, 255, 0)"), e.globalAlpha = 1, e.fillStyle = l, e.fillRect(0, 0, t, n);
	}
};
export { d as Weathers };
