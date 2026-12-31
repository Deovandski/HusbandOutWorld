import { n as e, t } from "./weather-B9-1eHO9.js";
import { C as n, I as r } from "./words-B11-yT0j.js";
// src/atlas/sky.ts
var i = {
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
}, a = ({ kind: e, fog: t }) => {
	let n = i[e], r = i.fog;
	return t && e !== "fog" ? {
		cloud: [
			0,
			1,
			2
		].map((e) => (n.cloud[e] + r.cloud[e]) / 2),
		covers: 1 - (1 - n.covers) * (1 - r.covers)
	} : n;
}, o = class {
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
		let n = this.wide * this.high, { colours: r, kinds: i } = e, o = e.step * 2, s = Math.floor(o / 16), c = o - s * 16;
		if (e.done >= n) return !0;
		let l = Math.min(n, e.done + t);
		for (let t = e.done; t < l; t++) {
			let e = (t % this.wide - 2 + .5) * 40, n = (Math.floor(t / this.wide) - 2 + .5) * 40, o = this.weather.at(s, c, e, n, this.climates[t] ??= this.climateAt([Math.min(this.size[0] - 1, Math.max(1, e)), Math.min(this.size[1] - 1, Math.max(1, n))])), { cloud: l, covers: u } = a(o);
			i[t] = o.kind;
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
}, s = {
	clear: "Clear",
	cloudy: "Cloudy",
	rain: "Rain",
	storm: "Storm",
	fog: "Fog",
	snow: "Snow"
}, c = ({ kind: e, temp: t, fog: n }) => `${s[e]}${n && e !== "fog" ? " and fog" : ""}, ${Math.round(t) || 0} ºC`.replace("-", "−"), 
// src/scripts/atlas/place-weather.ts
l = e, u = t(l), d = (e, t) => String(e.atlas.all("zones").find(([, e]) => n(e.shapes, t))?.[1].id ?? "");
function f(e) {
	let t = /* @__PURE__ */ new Map();
	return (n) => {
		let r = String(n), i = t.get(r) ?? u.climate(u.zoneClimate[d(e, n)] ?? "coast");
		return t.set(r, i), i;
	};
}
function p(e, t, n) {
	let i = e.atlas.get(r("places", t)), a = Number(i?.x), o = Number(i?.y);
	if (!i || !Number.isFinite(a) || !Number.isFinite(o)) return null;
	let s = d(e, [a, o]), c = l.places[t] || u.zoneClimate[s] ? u.place(t, s) : u.climate("coast"), f = Math.floor(n);
	return {
		weather: u.at(f, Math.floor((n - f) * 16), a, o, c),
		always: !!c.always_fog
	};
}
var m = class {
	words = document.createElement("output");
	constructor(e) {
		this.words.className = "clock__weather", this.words.hidden = !0, e.append(this.words);
	}
	say(e, t) {
		let { view: n, selected: r } = e, i = n === "world" ? r?.startsWith("places/") ? r.slice(7) : "" : n, a = i ? p(e, i, t) : null, o = a ? c(a.weather) : "";
		this.words.textContent !== o && (this.words.textContent = o), this.words.hidden = !o;
	}
	hide() {
		this.words.hidden = !0;
	}
};
export { p as a, a as c, f as i, c as l, u as n, d as o, m as r, o as s, l as t };
