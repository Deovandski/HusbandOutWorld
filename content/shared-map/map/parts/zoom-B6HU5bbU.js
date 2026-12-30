import { g as e } from "./words-BPOQKKI2.js";
// src/atlas/zoom.ts
var t = {
	city: [.72, 1.1],
	village: [1.2, 2]
}, n = [430, 600], r = 1.6, i = 2.6, a = 1.3, o = 640, s = 20, c = (e, t, n) => {
	let r = Math.min(1, Math.max(0, (n - e) / (t - e)));
	return r * r * (3 - 2 * r);
};
function l(e, t) {
	let n = e > t, r = Math.min(e / (n ? 720 : 360), t / (n ? 400 : 640)) || 1;
	return n ? Math.max(Math.min(r, 1), Math.min(r * .8, 1.5)) : r;
}
var u = (e, n) => {
	let [r, i] = t[e ? "village" : "city"];
	return c(r, i, n);
}, d = (e, t) => c(...n, e * t);
function f(t, n, [r, i]) {
	let a = Math.min(...n.map(([e, n]) => Math.hypot(e - t[0], n - t[1])).filter((e) => e > 0)), o = Math.max(s, Math.min(e.village, a * 1.6));
	return [o, o * i / r];
}
var p = (e) => i * o / e.size[0], m = (e, [t, n]) => Math.abs(t - e.at[0]) <= e.size[0] / 2 && Math.abs(n - e.at[1]) <= e.size[1] / 2;
function h(e, [t, n, i, a]) {
	let o = r;
	for (let r of e) {
		let [e, s] = r.size, c = s * .15, l = e / 2 - c, u = s / 2 - c;
		r.at[0] + l > t && r.at[0] - l < i && r.at[1] + u > n && r.at[1] - u < a && (o = Math.max(o, p(r)));
	}
	return o;
}
function g(e, [t, n]) {
	let r = p(e);
	return Math.min(r, Math.max(r * a / i, t / (e.size[0] * .86), n / (e.size[1] * .86)));
}
var _ = (e, t) => e.size[0] * t < n[0] ? e.spot : e.at;
function v(e, i, a, o, s) {
	if (!s) return {
		at: o.at,
		k: o.k / 2
	};
	let c = o.k * 2, l = Math.hypot(...a) * .35 / o.k, u, d = l;
	for (let t of e) {
		let e = Math.max(0, Math.hypot(o.at[0] - t.at[0], o.at[1] - t.at[1]) - t.size[1] / 2);
		if (t.id === i && e < d) {
			u = t;
			break;
		}
		e < l && (l = e, u = t);
	}
	if (!u || c < t.city[1]) return {
		at: o.at,
		k: Math.min(c, Math.max(r, o.k))
	};
	let f = g(u, a);
	if (u.size[0] * c > n[1] * .8 && o.k < f * .95) return {
		at: _(u, f),
		k: f
	};
	let h = Math.min(c, p(u));
	return {
		at: m(u, o.at) ? o.at : _(u, h),
		k: h
	};
}
export { u as a, d as i, f as n, v as o, l as r, h as t };
