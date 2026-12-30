import { E as e, t } from "./words-BPOQKKI2.js";
import { c as n, i as r, n as i, o as a, r as o, s, t as c } from "./regions-CAviz982.js";
import { i as l, l as u, n as d } from "./draw-CCs4t02M.js";
// src/scripts/atlas/draw-regions.ts
var f = /* @__PURE__ */ new WeakMap(), p = (e, t) => void f.set(e, t), m = (e) => f.get(e), h = (e) => {
	let t = _(m(e).creatures);
	return t.find((t) => t.id === e.region.creature) ?? t[0];
}, g = Object.keys(c), _ = (e) => [...e].sort((e, t) => g.indexOf(e.group) - g.indexOf(t.group) || e.category.localeCompare(t.category) || e.name.localeCompare(t.name)), v = (e, t, n = "") => e ? `<g transform="translate(${e[0]} ${e[1]})"><g class="fix"><text class="region__name${n}" text-anchor="middle">${d(t)}</text></g></g>` : "", y = (e, t, n, r = t.color) => `<path class="region ${n}" d="${u(a(e.atlas, m(e), t))}" style="--region:${d(r)}"/>`;
function b(t) {
	let i = m(t), a = {}, o = (e) => !t.hidden.has(e);
	for (let e of [
		"water",
		"economy",
		"lands"
	]) if (o(e)) {
		let r = n(i, e, t.region.land);
		a[e] = r.map((n) => y(t, n, `region--${e}`)).join("") + r.map((e) => v(e.label ?? x(t, e), e.name)).join("");
	}
	if (o("creatures")) {
		let n = h(t), o = c[n.group], s = (e, n) => e.map((e) => r(i, e)).filter((e) => !!e).map((e) => y(t, e, n, o)).join("");
		a.creatures = s(n.also, "region--also") + s(n.main, "region--home") + (n.edge ?? []).map((n) => [e(t.atlas, n), t.atlas.get(`places/${n}`)?.name]).map(([e, t]) => e ? l(e, String(t)) : "").join("");
	}
	return o("measures") && (a.measures = i.distances.map((e) => v([e.x, e.y], `${e.km} km`, " region__name--far")).join("") + i.heights.map((e) => v([e.x, e.y], `▲ ${e.km} km`, " region__name--high")).join("")), a;
}
function x(e, t) {
	let [n] = a(e.atlas, m(e), t);
	if (!n) return;
	let r = n.map((e) => e[0]), i = n.map((e) => e[1]);
	return [(Math.min(...r) + Math.max(...r)) / 2, (Math.min(...i) + Math.max(...i)) / 2];
}
function S(e, t) {
	let r = m(e);
	return o.filter((t) => t !== "creatures" && !e.hidden.has(t)).flatMap((i) => {
		let a = s(e.atlas, r, n(r, i, e.region.land), t);
		return a ? [{
			layer: i,
			region: a
		}] : [];
	});
}
function C(e, n, r = t()) {
	let a = (e, t, n) => `<option value="${d(e)}"${n ? " selected" : ""}>${d(t)}</option>`;
	if (n === "lands") return i.map((t) => a(t, r(`land-${t}`), t === e.region.land)).join("");
	if (n !== "creatures") return "";
	let o = h(e).id, s = /* @__PURE__ */ new Map();
	for (let t of _(m(e).creatures)) {
		let e = `${r(`group-${t.group.toLowerCase()}`)} · ${t.category}`;
		s.set(e, [...s.get(e) ?? [], t]);
	}
	return [...s].map(([e, t]) => `<optgroup label="${d(e)}">${t.map((e) => a(e.id, e.name, e.id === o)).join("")}</optgroup>`).join("");
}
export { _ as byKind, C as choices, h as creatureOf, p as loadRegions, b as regions, S as regionsAt, m as regionsOf };
