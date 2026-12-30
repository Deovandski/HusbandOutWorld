import { n as e, r as t, t as n } from "./clock-CumEJLiV.js";
// src/atlas/seasons.ts
var r = ([e, t]) => {
	let r = n.findIndex((t) => t.name === e);
	if (r < 0) throw Error(`There is no month called ${e}.`);
	return n.slice(0, r).reduce((e, t) => e + t.days, 0) + t - 1;
};
function i({ turns: n }) {
	let i = n.map((e) => ({
		to: e.to,
		from: r(e.from),
		until: r(e.until) + 1
	}));
	for (let [t, n] of i.entries()) if (n.until <= n.from || i[t + 1] && i[t + 1].from < n.until || n.until > e) throw Error(`The turn to ${n.to} doesn't fit between the others.`);
	return (e) => {
		let { of: n, time: r } = t(e), a = n + r, o = i.findLastIndex((e) => e.from <= a), s = i.at(o);
		return o < 0 || a >= s.until ? {
			from: s.to,
			to: s.to,
			part: 1
		} : {
			from: i.at(o - 1).to,
			to: s.to,
			part: (a - s.from) / (s.until - s.from)
		};
	};
}
var a = 4, o = 16 / a, s = class e {
	wide;
	high;
	weather;
	climateAt;
	rules;
	climates = [];
	steps = /* @__PURE__ */ new Map();
	covers = /* @__PURE__ */ new Map();
	constructor(e, t, n, r) {
		this.weather = e, this.climateAt = n, this.rules = r, this.wide = Math.ceil(t[0] / 80), this.high = Math.ceil(t[1] / 80);
	}
	static step(e) {
		return Math.floor(e * a);
	}
	more(e, t = 1e400) {
		let n = this.wide * this.high, { falls: r, melts: i, rain: s } = this.rules, c = this.steps.get(e);
		c || this.steps.set(e, c = {
			by: new Float32Array(n),
			done: 0
		});
		let l = Math.floor(e / a), u = (e - l * a) * o, d = Math.min(n, c.done + t);
		for (let e = c.done; e < d; e++) {
			let t = (e % this.wide + .5) * 80, n = (Math.floor(e / this.wide) + .5) * 80, { kind: a, temp: o } = this.weather.at(l, u, t, n, this.climates[e] ??= this.climateAt([t, n]));
			c.by[e] = a === "snow" ? r : -Math.max(0, o) * i * (a === "rain" || a === "storm" ? s : 1);
		}
		return c.done = d, c.by;
	}
	cover(e) {
		let t = this.covers.get(e);
		if (t) return t;
		let n = e - this.rules.days * a + 1, r = new Float32Array(this.wide * this.high);
		for (let t = n; t <= e; t++) {
			let e = this.more(t);
			for (let t = 0; t < r.length; t++) r[t] = Math.min(1, Math.max(0, r[t] + e[t]));
		}
		for (let t of this.steps.keys()) (t < n || t > e + 2) && this.steps.delete(t);
		for (let t of this.covers.keys()) (t < e - 1 || t > e + 2) && this.covers.delete(t);
		return this.covers.set(e, r), r;
	}
	ahead(e, t) {
		this.more(e + 2, t);
	}
	at(t) {
		let n = e.step(t);
		return {
			now: this.cover(n),
			next: this.cover(n + 1),
			part: t * a - n,
			step: n
		};
	}
};
function c(e, t) {
	let n = e.from === e.to ? 1 : Math.round(e.part * 12) / 12, r = n === 1 ? e.to : e.from, i = n === 0 ? e.from : e.to, a = n === 0 ? 1 : n, o = Math.round(t * 4) / 4;
	return r === "summer" && i === "summer" && !o ? null : {
		from: r,
		to: i,
		part: a,
		cover: o,
		key: `${r} ${i} ${a.toFixed(2)} ${o}`
	};
}
function l(e) {
	return Uint8Array.from(e, (e) => e ? 1 + Math.floor(254 * (e * .61803398875 % 1)) : 0);
}
var u = (e, t, n) => {
	let r = Math.min(1, Math.max(0, (n - e) / (t - e)));
	return r * r * (3 - 2 * r);
};
function d(e, t) {
	let n = (e, t) => {
		let n = Math.imul(Math.imul(e, 374761393) ^ Math.imul(t, 668265263), 0x4bf19f61);
		return ((n ^ n >>> 15) >>> 0) / 4294967296;
	}, [r, i] = [Math.floor(e), Math.floor(t)], [a, o] = [u(0, 1, e - r), u(0, 1, t - i)], s = n(r, i) + (n(r + 1, i) - n(r, i)) * a;
	return s + (n(r, i + 1) + (n(r + 1, i + 1) - n(r, i + 1)) * a - s) * o;
}
function f({ from: e, to: t, turn: n, snow: r }, i, { part: a, cover: o }) {
	for (let s = 0, c = 0; s < e.length; s += 4, c++) {
		if (!e[s + 3]) continue;
		let l = c % i, f = Math.floor(c / i), p = n?.[s] ?? 0, m = a;
		if (a < 1 && p) m = +(a >= .08 + .84 * (p - 1) / 254);
		else if (a < 1 && n) {
			let e = .3 + .4 * d(l / 40, f / 40);
			m = u(e - .3, e + .3, a);
		}
		let h = r ? o : 0;
		if (h && n) {
			let e = d(l / 26, f / 26) * .6 + d(l / 9, f / 9) * .4;
			h = u(e - .2, e + .2, o * 1.45 - .22);
		}
		if (m || h) for (let n = s; n < s + 3; n++) {
			let i = e[n] + (t[n] - e[n]) * m;
			e[n] = h ? i + (r[n] - i) * h : i;
		}
	}
}
export { i as a, l as i, c as n, f as r, s as t };
