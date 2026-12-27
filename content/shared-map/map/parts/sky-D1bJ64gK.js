import { n as e, t } from "./weather-C08i-Ri_.js";
import { C as n, I as r, d as i } from "./words-4rpcFWJd.js";
import { t as a } from "./scene-BdzEiNur.js";
// src/atlas/sky.ts
var o = {
	clear: {
		cloud: [
			255,
			255,
			255
		],
		covers: 0
	},
	cloudy: {
		cloud: [
			255,
			255,
			255
		],
		covers: .62
	},
	rain: {
		cloud: [
			154,
			163,
			181
		],
		covers: .72
	},
	storm: {
		cloud: [
			93,
			101,
			119
		],
		covers: .8
	},
	fog: {
		cloud: [
			216,
			221,
			227
		],
		covers: .6
	},
	snow: {
		cloud: [
			230,
			236,
			244
		],
		covers: .66
	}
}, s = ({ kind: e, fog: t }) => {
	let n = o[e], r = o.fog;
	return t && e !== "fog" ? {
		cloud: [
			0,
			1,
			2
		].map((e) => (n.cloud[e] + r.cloud[e]) / 2),
		covers: 1 - (1 - n.covers) * (1 - r.covers)
	} : n;
}, c = class {
	wide;
	high;
	weather;
	climateAt;
	size;
	climates = [];
	constructor(e, t, n) {
		this.weather = e, this.size = t, this.climateAt = n, this.wide = Math.ceil(t[0] / 40) + 4, this.high = Math.ceil(t[1] / 40) + 4;
	}
	static step(e) {
		return Math.floor(e * 16 / 2);
	}
	static day(e) {
		return e * 2 / 16;
	}
	start(e) {
		return {
			step: e,
			kinds: [],
			colours: new Float32Array(this.wide * this.high * 4),
			done: 0
		};
	}
	more(e, t = 1e400) {
		let n = this.wide * this.high, { colours: r, kinds: i } = e, a = e.step * 2, o = Math.floor(a / 16), c = a - o * 16;
		if (e.done >= n) return !0;
		let l = Math.min(n, e.done + t);
		for (let t = e.done; t < l; t++) {
			let e = (t % this.wide - 2 + .5) * 40, n = (Math.floor(t / this.wide) - 2 + .5) * 40, a = this.weather.at(o, c, e, n, this.climates[t] ??= this.climateAt([Math.min(this.size[0] - 1, Math.max(1, e)), Math.min(this.size[1] - 1, Math.max(1, n))])), { cloud: l, covers: u } = s(a);
			i[t] = a.kind;
			for (let e = 0; e < 3; e++) r[t * 4 + e] = l[e] * u;
			r[t * 4 + 3] = u;
		}
		return e.done = l, l < n ? !1 : (this.soften(r), !0);
	}
	soften(e) {
		let { wide: t, high: n } = this, r = new Float32Array(e.length);
		for (let i = 0; i < 2; i++) for (let [i, a] of [[1, 0], [0, 1]]) {
			for (let o = 0; o < n; o++) for (let s = 0; s < t; s++) {
				let c = (o * t + s) * 4, l = (Math.max(0, o - a) * t + Math.max(0, s - i)) * 4, u = (Math.min(n - 1, o + a) * t + Math.min(t - 1, s + i)) * 4;
				for (let t = 0; t < 4; t++) r[c + t] = (e[l + t] + 2 * e[c + t] + e[u + t]) / 4;
			}
			e.set(r);
		}
		for (let t = 0; t < e.length; t += 4) if (e[t + 3] > 0) for (let n = 0; n < 3; n++) e[t + n] /= e[t + 3];
	}
	kind(e, [t, n]) {
		let r = Math.floor(t / 40) + 2, i = Math.floor(n / 40) + 2;
		return r < 0 || i < 0 || r >= this.wide || i >= this.high ? "clear" : e.kinds[i * this.wide + r];
	}
}, l = {
	clear: "Clear",
	cloudy: "Cloudy",
	rain: "Rain",
	storm: "Storm",
	fog: "Fog",
	snow: "Snow"
}, u = ({ kind: e, temp: t, fog: n }) => `${l[e]}${n && e !== "fog" ? " and fog" : ""}, ${Math.round(t) || 0} ºC`.replace("-", "−"), d = e, f = t(d), p = 3, m = (e, t = 0, n = 1) => Math.min(n, Math.max(t, e));
function h() {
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
		n.data[(e * 128 + t) * 4 + 3] = 255 * .92 * i(m((r - .3) / .4));
	}
	return t.putImageData(n, 0, 0), e;
}
var g = class {
	place = "over";
	app;
	sky;
	moments = null;
	pictures = /* @__PURE__ */ new Map();
	clouds = document.createElement("canvas");
	tile = h();
	words;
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
		this.app = e, this.sky = new c(f, e.world.size, (e) => f.climate(f.zoneClimate[this.zone(e)] ?? "coast")), this.words = document.createElement("output"), this.words.className = "clock__weather", t.append(this.words);
	}
	hide() {
		this.words.hidden = !0;
	}
	zone(e) {
		return String(this.app.atlas.all("zones").find(([, t]) => n(t.shapes, e))?.[1].id ?? "");
	}
	of(e, t) {
		let n = this.app.atlas.get(r("places", e)), i = Number(n?.x), a = Number(n?.y);
		if (!n || !Number.isFinite(i) || !Number.isFinite(a)) return null;
		let o = this.zone([i, a]), s = d.places[e] || f.zoneClimate[o] ? f.place(e, o) : f.climate("coast"), c = Math.floor(t);
		return {
			weather: f.at(c, Math.floor((t - c) * 16), i, a, s),
			always: !!s.always_fog
		};
	}
	paint(e, t, n, r) {
		let a = performance.now(), o = n === this.day ? 0 : Math.min(.1, (a - this.time) / 1e3), { view: s, selected: c } = this.app;
		this.time = a, this.day = n, o > 0 && (this.seconds += i(o, this.app.pace));
		let l = e.canvas.clientWidth, d = e.canvas.clientHeight;
		s === "world" ? this.world(e, t, n, r, l, d, o) : this.town(e, s, t, n, r, l, d, o);
		let f = s === "world" ? c?.startsWith("places/") ? c.slice(7) : "" : s, p = f ? this.of(f, n) : null, m = p ? u(p.weather) : "";
		this.words.textContent !== m && (this.words.textContent = m), this.words.hidden = !m;
	}
	world(e, t, n, r, i, a, o) {
		let { sky: s } = this, l = c.step(n);
		if (this.moments?.[1].step === l) {
			let [e, t, n] = this.moments;
			this.pictures.delete(e), this.moments = [
				t,
				n,
				s.start(l + 2)
			];
		} else this.moments?.[0].step !== l && (this.pictures.clear(), this.moments = [
			s.start(l),
			s.start(l + 1),
			s.start(l + 2)
		]);
		let [u, f, h] = this.moments, g = m((n - c.day(l)) / .125);
		s.more(u), s.more(f), o > 0 && s.more(h, 240);
		let _ = m((t.k - .8) / 3), [v, y] = d.drift, b = [s.wide * 40 * t.k / p, s.high * 40 * t.k / p];
		this.keepOn(e, r([0, 0]), r(this.app.world.size)), this.cover(e, i, a, .8 - .35 * _, (e) => {
			for (let [t, i, a] of [[
				u,
				1 - g,
				n - c.day(l)
			], [
				f,
				g,
				n - c.day(l + 1)
			]]) {
				let [n, o] = r([-80 + v * a, -80 + y * a]);
				e.globalAlpha = i, e.drawImage(this.picture(t), n / p, o / p, b[0], b[1]);
			}
		}, t.k, r([v * n % 5120, y * n % 5120]));
		let x = (e, n) => s.kind(g < .5 ? u : f, [t.x0 + e / t.k, t.y0 + n / t.k]);
		this.fall(e, i, a, t.k < .8 ? .7 : 1 + _, (e, t) => [x(e, t), 1]), this.lightning(e, i, a, o, () => {
			for (let e = 0; e < 12; e++) {
				let e = Math.random() * i, t = Math.random() * a;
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
	town(e, t, n, r, o, c, l, u) {
		let d = this.of(t, r), { over: f, app: p } = this, h = a(p);
		if (!d || h.inside) return;
		let { weather: g, always: _ } = d;
		this.keepOn(e, o(h.from), o(h.to)), f.town === t && u || (f.town = t, f.parts = /* @__PURE__ */ new Map([[g.kind, 1]]));
		let v = i(u, p.pace) / 3;
		f.parts.has(g.kind) || f.parts.set(g.kind, 0);
		for (let [e, t] of f.parts) {
			let n = m(t + (e === g.kind ? v : -v));
			n > 0 || e === g.kind ? f.parts.set(e, n) : f.parts.delete(e);
		}
		this.cover(e, c, l, .62, (e) => {
			for (let [t, n] of f.parts) {
				let { cloud: r, covers: i } = s({
					kind: t,
					fog: _
				});
				e.globalAlpha = n * i, e.fillStyle = `rgb(${r.join()})`, e.fillRect(0, 0, c, l);
			}
		}, 1, [-r * 180 - n.x0 * n.k, -r * 100 - n.y0 * n.k]);
		let y = ["clear", 0];
		for (let e of f.parts) e[1] > y[1] && (y = e);
		this.fall(e, c, l, 2, () => y), this.lightning(e, c, l, u, () => y[0] === "storm" ? [Math.random() * c, Math.random() * l] : null, 500);
	}
	keepOn(e, [t, n], [r, i]) {
		e.beginPath(), e.rect(t, n, r - t, i - n), e.clip();
	}
	cover(e, t, n, r, i, a, [o, s]) {
		let { clouds: c, tile: l } = this, u = Math.ceil(t / p), d = Math.ceil(n / p);
		if (!u || !d) return;
		(c.width !== u || c.height !== d) && (c.width = u, c.height = d);
		let f = c.getContext("2d");
		f.setTransform(1, 0, 0, 1, 0, 0), f.globalCompositeOperation = "source-over", f.clearRect(0, 0, u, d), i(f);
		let m = 640 * a * 2 ** -Math.round(Math.log2(a / .5)) / p, h = m / l.width, g = f.createPattern(l, "repeat");
		g.setTransform(new DOMMatrix([
			h,
			0,
			0,
			h,
			o / p % m,
			s / p % m
		])), f.globalCompositeOperation = "destination-out", f.globalAlpha = 1, f.fillStyle = g, f.fillRect(0, 0, u, d), e.globalAlpha = r, e.imageSmoothingEnabled = !1, e.drawImage(c, 0, 0, u * p, d * p);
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
export { g as Weathers };
