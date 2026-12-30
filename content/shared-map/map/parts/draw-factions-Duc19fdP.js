import { A as e, I as t, j as n } from "./words-Cl1QzL03.js";
import { l as r, n as i } from "./draw-DmBaiNaf.js";
// src/scripts/atlas/draw-factions.ts
var a = (e, t) => e.danger?.places?.[t]?.r ?? 80;
function o(e, t) {
	return [...e.all("zones").map(([, e]) => ({
		id: String(e.id),
		shape: `<path d="${r(e.shapes)}"`
	})), ...e.all("places").filter(([, e]) => e.kind === "city" || t.danger?.places?.[String(e.id)]).map(([, e]) => ({
		id: `place:${e.id}`,
		shape: `<circle cx="${e.x}" cy="${e.y}" r="${a(t, String(e.id))}"`
	}))];
}
function s(e, t) {
	let n = t.length * 34, r = t.reduce((e, t) => e + t.level, 0), a = 0;
	return `<pattern id="${e}" patternUnits="userSpaceOnUse" width="${n}" height="${n}" patternTransform="rotate(45)">${t.map((e) => {
		let t = e.level / r * n, o = `<rect x="${a}" width="${t + .5}" height="${n}" fill="${i(e.faction.color)}"/>`;
		return a += t, o;
	}).join("")}</pattern>`;
}
function c(t) {
	let { atlas: r, world: a, history: c } = t, l = e(r), u = "", d = o(r, a).map(({ id: e, shape: t }, r) => {
		let a = n(l, e, c.year, c.show, c.faction), o = a.filter((e) => !e.hold.once), d = o.some((e) => e.basis !== "proposed"), f = c.ground === e ? " is-chosen" : "";
		o.length > 1 && (u += s(`shared-${r}`, o));
		let p = o.length ? ` class="ground is-held${d ? " is-sure" : ""}${f}" fill="${o.length > 1 ? `url(#shared-${r})` : i(o[0].faction.color)}" fill-opacity="${(.34 + .17 * o[0].level).toFixed(2)}"` : ` class="ground${f}"`, m = a.filter((e) => e.hold.once).map((e, n) => (u += `<pattern id="once-${r}-${n}" patternUnits="userSpaceOnUse" width="22" height="22" patternTransform="rotate(-45)"><rect width="7" height="22" fill="${i(e.faction.color)}"/></pattern>`, `${t} class="ground ground--once" fill="url(#once-${r}-${n})"/>`));
		return `${t}${p} data-ground="${i(e)}"/>${m.join("")}`;
	});
	return `<defs>${u}</defs>${d.join("")}`;
}
function l(n) {
	let { atlas: r, history: a } = n, o = e(r);
	return o.bases.map((e) => {
		let n = r.get(t("places", e.place)), s = o.factions.get(e.faction);
		return !n || a.faction && a.faction !== s.id || s.ruling === "rejected" || a.show === "old" && s.new || a.show === "settled" && e.basis === "proposed" || (e.from ?? -1e400) > a.year || (e.to ?? 1e400) < a.year ? "" : `<g transform="translate(${n.x} ${n.y})"><g class="fix"><path class="flag" d="M0 0V-30L20-23 0-15" fill="${i(s.color)}"/><title>${i(`${n.name}, ${s.name}`)}</title></g></g>`;
	}).join("");
}
export { a as cityRadius, c as factions, l as flags, o as grounds };
