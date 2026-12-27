import { A as e, I as t, M as n, k as r } from "./words-4rpcFWJd.js";
import { grounds as i } from "./draw-factions-DqcZGiQX.js";
import { n as a } from "./draw-CDKPkODc.js";
// src/danger/danger.ts
var o = (e) => Math.max(1, Math.min(3, e));
function s(t, r, i, a) {
	let o = e(t), s = o.byGround.get(i)?.find((e) => e.faction === r);
	return s && o.factions.get(r).ruling !== "rejected" ? n(s.years, a) : 0;
}
function c(e, t, { differ: n }, r, i) {
	let a = (t) => (r.startsWith("place:") || !n.includes(`${t}@${r}`)) && s(e, t, r, i) >= .25;
	return Math.max(1, ...t.brings.filter((e) => a(e.id)).map((e) => e.level));
}
function l(e, n, i, a, s) {
	return e.get(t("bandits", a))?.years.findLast(([e]) => e <= s)?.[1] || o(((a.startsWith("place:") ? i.towns[a.slice(6)]?.bandits : Number(e.get(t("zones", a))?.bandits)) || 1) + c(e, n, i, a, s) - c(e, n, i, a, r));
}
function u(t, n, r, i) {
	let a = e(t), o = /* @__PURE__ */ new Map(), c = [r.zone, ...r.towns.map((e) => `place:${e}`)];
	for (let [e, l] of a.factions) {
		if (l.ruling === "rejected") continue;
		let a = (r) => Math.max(0, ...c.filter((t) => !n.differ.includes(`${e}@${t}`)).map((n) => s(t, e, n, r))), u = a(i), d = r.on[e];
		d === void 0 ? u >= .25 && i !== 1039 && o.set(e, { reaches: u < 1 }) : (i === 1039 || (a(1039) >= .25 ? u >= .25 : f(t, e, i) >= f(t, e, 1039) / 2)) && o.set(e, { reaches: !d || i !== 1039 && a(1039) >= 1 && u < 1 });
	}
	return o;
}
var d = /* @__PURE__ */ new WeakMap();
function f(t, r, i) {
	let a = e(t), o = d.get(a) ?? /* @__PURE__ */ new Map(), s = `${r}@${i}`;
	return d.set(a, o), o.has(s) || o.set(s, a.holds.reduce((e, t) => t.faction === r ? e + n(t.years, i) : e, 0)), o.get(s);
}
// src/danger/encounters.ts
var p = (e, t) => e.find((e) => e.id === t).value;
function m(e, t, n, r) {
	let { lands: i, near: a, road: o } = n;
	if (e.off.includes(r.table) || o && !r.roads.some((e) => e.includes(o[0]) && e.includes(o[1]))) return 0;
	if (i?.some((e) => r.lands.includes(e)) || a?.some((t) => r.ends[t] <= p(e.ground, "near"))) return 1;
	let s = (n.lore ?? []).map((e) => t[e]).filter(Boolean);
	return s.some((e) => e.main.some((e) => r.lands.includes(e))) ? 1 : s.some((e) => e.also.some((e) => r.lands.includes(e))) ? p(e.ground, "also") : 0;
}
var h = (e) => !!(e.lore || e.lands || e.near);
function g(e, t, n, r, i) {
	if (n.bands && !n.bands.includes(i.levels.hash)) return 0;
	let a = (n.weight ?? 1) * (e.seasons.find((e) => e.id === r).kinds[n.kind] ?? 1);
	if (h(n)) a *= m(e, t, n, i);
	else if (n.faction) {
		let t = i.factions.get(n.faction);
		if (!t || n.tables && !n.tables.includes(i.table) && !(n.off_road && i.off)) return 0;
		t.reaches && (a *= p(e.ground, "reaches"));
	} else if (!n.tables?.includes(i.table)) return 0;
	let o = n.good ? void 0 : n.faction ? "bandits" : e.kinds.find((e) => e.id === n.kind)?.danger;
	return o ? a * e.types.find((e) => e.id === o).weight[i.levels[o] - 1] : a;
}
function _(e, t, n, r) {
	let i = (t) => p(e.chances, t), a = e.types.reduce((e, t) => e + t.chance[r.levels[t.id] - 1], 0) / e.types.length, o = Math.min(1, i("encounter") * e.seasons.find((e) => e.id === n).rate * a * (r.off ? p(e.ground, "off_road") : 1)), s = e.events.map((i) => [i.id, g(e, t, i, n, r)]).filter(([, e]) => e > 0), c = s.reduce((e, [, t]) => e + t, 0), l = c ? o : 0, u = Math.min(1, o + i("sign")), d = Math.min(1, u + i("legend")), f = e.finds.filter((n) => n.lore ? m(e, t, n, r) > 0 : n.tables?.includes(r.table)).map((e) => e.id), h = {
		encounter: l,
		sign: u - l,
		legend: d - u,
		find: f.length ? Math.min(1, d + i("find")) - d : 0
	};
	return {
		any: h.encounter + h.sign + h.legend + h.find,
		...h,
		events: Object.fromEntries(s.map(([e, t]) => [e, l * t / c])),
		finds: f
	};
}
// src/scripts/atlas/draw-danger.ts
var v, y = (e) => {
	v = e;
}, b = [
	"#f2d15c",
	"#ef8a2b",
	"#c22a1f"
], x = [
	"#b5121b",
	"#e2571c",
	"#f0a13a",
	"#f3d58a",
	"#f7f0d8"
], S = "#5b666b", C = {
	any: "Anything at all",
	encounter: "An encounter",
	sign: "A sign of one",
	legend: "Word of a legend",
	find: "A find by the road"
}, w = (e) => v.danger.types.some((t) => t.id === e), T = (e) => v.danger.types.find((t) => t.id === e), E = (e) => {
	let t = e * 100;
	return t < 9.95 ? t.toFixed(1).replace(/^0\./, ".") : String(Math.round(t));
}, D = (e, n, r) => ({
	bandits: function(e, n, r, i, a) {
		let s = l(e, n, r, i.zone, a), c = Number(e.base.get(t("zones", i.zone))?.bandits ?? 1);
		return o(i.bandits + s - c);
	}(e.atlas, v.danger, v.ground, n, r),
	nature: n.nature,
	hash: n.hash
}), O = (e, t, n, r) => _(v.encounters, v.ground.lives, r, {
	...t,
	levels: D(e, t, n),
	factions: u(e.atlas, v.ground, t, n)
}), k;
function A(e) {
	let { atlas: t, history: n, danger: r } = e, i = `${t.revision}|${n.year}|${r.season}`;
	return k?.for !== i && (k = {
		for: i,
		odds: new Map(Object.entries(v.ground.spots).map(([t, i]) => [t, O(e, i, n.year, r.season)]))
	}), k.odds;
}
var j = (e, t) => t in C ? e[t] : e.events[t] ?? 0, M = (e, n, r) => r === "bandits" ? l(e.atlas, v.danger, v.ground, n, e.history.year) : n.startsWith("place:") ? v.ground.towns[n.slice(6)]?.[r] : Number(e.atlas.get(t("zones", n))?.[r]);
function N(e, t) {
	if (!e || !t) return S;
	let n = [
		[
			242,
			209,
			92
		],
		[
			239,
			138,
			43
		],
		[
			194,
			42,
			31
		]
	], r = Math.min(1, e / t) * 2, i = Math.min(1, Math.floor(r));
	return `rgb(${n[i].map((e, t) => Math.round(e + (n[i + 1][t] - e) * (r - i))).join(" ")})`;
}
function P(e) {
	let { atlas: t, world: n, danger: { show: r, ground: o } } = e, s = w(r), c = (e) => o === e ? " is-chosen" : "", l = (e) => (r === "hash" ? x : b)[e - 1] ?? "#5b666b", u = i(t, n).filter(({ id: e }) => !e.startsWith("place:") || v.ground.towns[e.slice(6)]).map(({ id: t, shape: n }) => `${n} class="ground${s ? " is-held is-sure" : ""}${c(t)}" data-ground="${a(t)}"${s ? ` fill="${l(M(e, t, r))}" fill-opacity="${t.startsWith("place:") ? .8 : .55}"` : ""}/>`), d = s ? null : A(e), f = d ? Math.max(...[...d.values()].map((e) => j(e, r))) : 0, p = t.all("circles").filter(([, e]) => v.ground.spots[e.id]).map(([t, n]) => {
		let i = v.ground.spots[n.id], o = d ? j(d.get(String(n.id)), r) : 0, s = d ? N(o, f) : l(D(e, i, e.history.year)[r]);
		return `<g class="peril${c(t)}${d ? " has-odds" : ""}" data-ground="${a(t)}" transform="translate(${n.x} ${n.y})"><g class="fix"><circle class="hit" r="15"/><circle r="${d ? 11 : 6}" fill="${s}"/>${d && o ? `<text text-anchor="middle" y="3.5">${E(o)}</text>` : ""}</g></g>`;
	});
	return u.join("") + p.join("");
}
export { x as BAND, b as LEVEL, S as NONE, C as SUMS, A as allOdds, v as data, N as heat, w as isType, M as levelOf, D as levelsOf, y as loadDanger, P as perils, j as share, T as type };
