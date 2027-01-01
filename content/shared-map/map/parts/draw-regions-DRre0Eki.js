import { E as e, t } from "./words-DE5xpdtG.js";
import { c as n, i, n as a, o, r, s, t as c } from "./regions-Chvohl2h.js";
import { i as u, l, n as d } from "./draw-OM52egol.js";
// src/scripts/atlas/draw-regions.ts
var f = /* @__PURE__ */ new WeakMap(), p = (e, t) => void f.set(e, t), m = (e) => f.get(e), h = (e) => {
	let t = _(m(e).creatures);
	return t.find((t) => t.id === e.region.creature) ?? t[0];
}, g = Object.keys(c), _ = (e) => [...e].sort((e, t) => g.indexOf(e.group) - g.indexOf(t.group) || e.category.localeCompare(t.category) || e.name.localeCompare(t.name)), v = (e, t, n = "") => e ? `<g transform="translate(${e[0]} ${e[1]})"><g class="fix"><text class="region__name${n}" text-anchor="middle">${d(t)}</text></g></g>` : "", y = (e, t, n, i = t.color) => `<path class="region ${n}" d="${l(o(e.atlas, m(e), t))}" style="--region:${d(i)}"/>`;
function b(t) {
	let a = m(t), o = {}, r = (e) => !t.hidden.has(e);
	for (let e of [
		"water",
		"economy",
		"lands"
	]) if (r(e)) {
		let i = n(a, e, t.region.land);
		o[e] = i.map((n) => y(t, n, `region--${e}`)).join("") + i.map((e) => v(e.label ?? x(t, e), e.name)).join("");
	}
	if (r("creatures")) {
		let n = h(t), r = c[n.group], s = (e, n) => e.map((e) => i(a, e)).filter((e) => !!e).map((e) => y(t, e, n, r)).join("");
		o.creatures = s(n.also, "region--also") + s(n.main, "region--home") + (n.edge ?? []).map((n) => [e(t.atlas, n), t.atlas.get(`places/${n}`)?.name]).map(([e, t]) => e ? u(e, String(t)) : "").join("");
	}
	return r("measures") && (o.measures = a.distances.map((e) => v([e.x, e.y], `${e.km} km`, " region__name--far")).join("") + a.heights.map((e) => v([e.x, e.y], `▲ ${e.km} km`, " region__name--high")).join("")), o;
}
function x(e, t) {
	let [n] = o(e.atlas, m(e), t);
	if (!n) return;
	let i = n.map((e) => e[0]), a = n.map((e) => e[1]);
	return [(Math.min(...i) + Math.max(...i)) / 2, (Math.min(...a) + Math.max(...a)) / 2];
}
function S(e, t) {
	let i = m(e);
	return r.filter((t) => t !== "creatures" && !e.hidden.has(t)).flatMap((a) => {
		let o = s(e.atlas, i, n(i, a, e.region.land), t);
		return o ? [{
			layer: a,
			region: o
		}] : [];
	});
}
function C(e, n, i = t()) {
	let o = (e, t, n) => `<option value="${d(e)}"${n ? " selected" : ""}>${d(t)}</option>`;
	if (n === "lands") return a.map((t) => o(t, i(`land-${t}`), t === e.region.land)).join("");
	if (n !== "creatures") return "";
	let r = h(e).id, s = /* @__PURE__ */ new Map();
	for (let t of _(m(e).creatures)) {
		let e = `${i(`group-${t.group.toLowerCase()}`)} · ${t.category}`;
		s.set(e, [...s.get(e) ?? [], t]);
	}
	return [...s].map(([e, t]) => `<optgroup label="${d(e)}">${t.map((e) => o(e.id, e.name, e.id === r)).join("")}</optgroup>`).join("");
}
export { _ as byKind, C as choices, h as creatureOf, p as loadRegions, b as regions, S as regionsAt, m as regionsOf };
