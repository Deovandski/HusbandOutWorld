import { C as e, E as t, I as n } from "./words-DE5xpdtG.js";
// src/atlas/regions.ts
var r = [
	"forests",
	"highlands",
	"lowlands",
	"open-land",
	"swamps"
], i = {
	Fauna: "#f0b44c",
	Flora: "#6fd27e",
	Beasts: "#ef6f6f"
}, a = [
	"water",
	"economy",
	"lands",
	"creatures"
], o = (e) => `${e[0]},${e[1]}`, s = (e) => e.reduce((t, n, r) => {
	let i = e[(r + 1) % e.length];
	return t + n[0] * i[1] - i[0] * n[1];
}, 0) / 2, c = ([e, t], n, r = 24) => Array.from({ length: r }, (i, a) => [Math.round(e + n * Math.cos(2 * Math.PI * a / r)), Math.round(t + n * Math.sin(2 * Math.PI * a / r))]), l = /* @__PURE__ */ new WeakMap();
function u(e, r, i) {
	let a = l.get(e);
	a?.revision !== e.revision && l.set(e, a = {
		revision: e.revision,
		shapes: /* @__PURE__ */ new Map()
	});
	let u = JSON.stringify([
		i.zones,
		i.towns,
		i.shapes?.length && i.id
	]), d = a.shapes.get(u);
	if (d) return d;
	let f = (i.zones ?? []).map((t) => e.get(n("zones", t))?.shapes ?? []), p = (i.towns ?? []).flatMap((n) => {
		let i = t(e, n);
		return i ? [c(i, r.around[n] ?? 80)] : [];
	}), m = [
		...i.shapes ?? [],
		...function(e) {
			let t = /* @__PURE__ */ new Map();
			for (let n of e.flat()) n.forEach((e, r) => {
				let i = n[(r + 1) % n.length], [a, s] = [o(e), o(i)], c = a < s ? `${a} ${s}` : `${s} ${a}`;
				t.delete(c) || t.set(c, [e, i]);
			});
			let n = /* @__PURE__ */ new Map(), r = (e, t) => {
				let r = n.get(o(e));
				r ? r.push(t) : n.set(o(e), [t]);
			}, i = (e, t) => {
				let r = n.get(o(e));
				r.splice(r.findIndex((e) => o(e) === o(t)), 1), r.length || n.delete(o(e));
			};
			for (let [e, n] of t.values()) r(e, n), r(n, e);
			let a = [];
			for (let e of t.values()) {
				let t = e[0], r = [];
				for (let e = n.get(o(t))?.[0]; e; e = n.get(o(t))?.[0]) i(t, e), i(e, t), r.push(t), t = e;
				let s = r.filter((e, t) => {
					let n = r[(t || r.length) - 1], i = r[(t + 1) % r.length];
					return (n[0] - e[0]) * (i[1] - e[1]) !== (n[1] - e[1]) * (i[0] - e[0]);
				});
				s.length > 2 && a.push(s);
			}
			return a.sort((e, t) => Math.abs(s(t)) - Math.abs(s(e)));
		}(f),
		...p
	];
	return a.shapes.set(u, m), m;
}
var d = (e, t) => t.startsWith("water:") ? e.water.find((e) => e.id === t.slice(6)) : e.lands.find((e) => e.id === t) ?? e.areas.find((e) => e.id === t), f = (e, t, n) => t === "lands" ? e.lands.filter((e) => e.kind === n) : e[t], p = (t, n, r, i) => r.find((r) => e(u(t, n, r), i));
function m(e, t) {
	let n = [t.id, `water:${t.id}`], r = t.tag, i = e.creatures.filter((e) => e.main.some((e) => n.includes(e)) || r && e.tags.includes(r));
	return {
		main: i,
		also: e.creatures.filter((e) => e.also.some((e) => n.includes(e)) && !i.includes(e))
	};
}
export { m as a, f as c, d as i, r as n, u as o, a as r, p as s, i as t };
