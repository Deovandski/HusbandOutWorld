import { A as e, I as t, j as i } from "./words-DE5xpdtG.js";
import { l, n } from "./draw-OM52egol.js";
// src/scripts/atlas/draw-factions.ts
var a = (e, t) => e.danger?.places?.[t]?.r ?? 80;
function o(e, t) {
	return [...e.all("zones").map(([, e]) => ({
		id: String(e.id),
		shape: `<path d="${l(e.shapes)}"`
	})), ...e.all("places").filter(([, e]) => e.kind === "city" || t.danger?.places?.[String(e.id)]).map(([, e]) => ({
		id: `place:${e.id}`,
		shape: `<circle cx="${e.x}" cy="${e.y}" r="${a(t, String(e.id))}"`
	}))];
}
function s(t) {
	let { atlas: l, world: a, history: s } = t, c = e(l), r = "", u = o(l, a).map(({ id: e, shape: t }, l) => {
		let a = i(c, e, s.year, s.show, s.faction), o = a.filter((e) => !e.hold.once), u = o.some((e) => e.basis !== "proposed"), d = s.ground === e ? " is-chosen" : "";
		o.length > 1 && (r += function(e, t) {
			let i = t.length * 34, l = t.reduce((e, t) => e + t.level, 0), a = 0;
			return `<pattern id="${e}" patternUnits="userSpaceOnUse" width="${i}" height="${i}" patternTransform="rotate(45)">${t.map((e) => {
				let t = e.level / l * i, o = `<rect x="${a}" width="${t + .5}" height="${i}" fill="${n(e.faction.color)}"/>`;
				return a += t, o;
			}).join("")}</pattern>`;
		}(`shared-${l}`, o));
		let f = o.length ? ` class="ground is-held${u ? " is-sure" : ""}${d}" fill="${o.length > 1 ? `url(#shared-${l})` : n(o[0].faction.color)}" fill-opacity="${(.34 + .17 * o[0].level).toFixed(2)}"` : ` class="ground${d}"`, p = a.filter((e) => e.hold.once).map((e, i) => (r += `<pattern id="once-${l}-${i}" patternUnits="userSpaceOnUse" width="22" height="22" patternTransform="rotate(-45)"><rect width="7" height="22" fill="${n(e.faction.color)}"/></pattern>`, `${t} class="ground ground--once" fill="url(#once-${l}-${i})"/>`));
		return `${t}${f} data-ground="${n(e)}"/>${p.join("")}`;
	});
	return `<defs>${r}</defs>${u.join("")}`;
}
function c(i) {
	let { atlas: l, history: a } = i, o = e(l);
	return o.bases.map((e) => {
		let i = l.get(t("places", e.place)), s = o.factions.get(e.faction);
		return !i || a.faction && a.faction !== s.id || s.ruling === "rejected" || a.show === "old" && s.new || a.show === "settled" && e.basis === "proposed" || (e.from ?? -1e400) > a.year || (e.to ?? 1e400) < a.year ? "" : `<g transform="translate(${i.x} ${i.y})"><g class="fix"><path class="flag" d="M0 0V-30L20-23 0-15" fill="${n(s.color)}"/><title>${n(`${i.name}, ${s.name}`)}</title></g></g>`;
	}).join("");
}
export { a as cityRadius, s as factions, c as flags, o as grounds };
