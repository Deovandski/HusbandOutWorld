import { D as e, F as t, I as n, L as r, P as i, R as a, S as o, T as s, h as c, w as l, z as u } from "./words-BPOQKKI2.js";
import { n as d, r as f, t as p } from "./gates-CfDjh9Ci.js";
// src/atlas/districts.ts
var m = (e, t) => t?.kind === "district" && r(u(e).list)?.part === "districts", h = (e, t) => e.all(`layout:${t}/districts`).filter(([, e]) => (e.kind === "district" || e.kind === "level") && Array.isArray(e.points) && !!e.name), g = (e) => e.all("places").filter(([, e]) => e.kind === "city").flatMap(([t]) => h(e, u(t).id));
function _(e) {
	let t = 0, n = 0, r = 0;
	return e.forEach((i, a) => {
		let o = e[(a + 1) % e.length], s = i[0] * o[1] - o[0] * i[1];
		t += s, n += (i[0] + o[0]) * s, r += (i[1] + o[1]) * s;
	}), t ? [n / (3 * t), r / (3 * t)] : e[0];
}
// src/atlas/enter.ts
var v = (e) => e.sides.filter((t) => !!t.at && !!t.of && !e.doors.some((e) => e.to === t.id));
function y(e, t, n) {
	let r = e.all(`layout:${t}/buildings`).find(([, e]) => e.kind === n.side)?.[1]?.points;
	if (!r?.length) return null;
	let i = (e) => (Math.min(...e) + Math.max(...e)) / 2;
	return [i(r.map((e) => e[0])), i(r.map((e) => e[1]))];
}
// src/scripts/atlas/draw.ts
var b = (e) => String(e ?? "").replace(/[&<>"']/g, (e) => `&#${e.charCodeAt(0)};`), x = {
	kind: {
		fresh: "#38b6d8",
		salt: "#2456b8",
		highland: "#a08a78",
		swamp: "#4b6b2c",
		open: "#e0b83e",
		forest: "#2f8f46"
	},
	hash: {
		1: "#b5121b",
		2: "#e2571c",
		3: "#f0a13a",
		4: "#f3d58a",
		5: "#f7f0d8"
	},
	nature: {
		1: "#f2d15c",
		2: "#ef8a2b",
		3: "#c22a1f"
	},
	bandits: {
		1: "#f2d15c",
		2: "#ef8a2b",
		3: "#c22a1f"
	}
}, S = {
	ground: "#cdbf9d",
	districts: "#8f6ad8",
	ways: "#fff3cf",
	walls: "#3a3230",
	buildings: "#c65b3c",
	water: "#4aa8dc",
	river: "#4aa8dc",
	canal: "#4aa8dc",
	dock: "#c9a26b",
	quay: "#c9a26b",
	boardwalk: "#c9a26b",
	bridge: "#c9a26b",
	island: "#9fb86a",
	green: "#8fbf5a",
	field: "#b8b04a",
	stairs: "#e8a35a",
	trail: "#d9c08a",
	"main-street": "#ffd34d",
	"main-road": "#ffd34d",
	"ring-road": "#ffd34d",
	ruin: "#8d867c",
	"ruined-house": "#8d867c",
	"bandit-camp": "#b5342a",
	lighthouse: "#f2f2f2"
}, C = (e, t) => S[String(t)] ?? S[e] ?? "#999", w = ({ base: e }, t, [n, r], i = "") => `<image class="${i}" href="${b(`${e}/data/${t}`)}" width="${n}" height="${r}" preserveAspectRatio="none"/>`, T = (e, t) => e.length ? `M${e.map((e) => e.join(" ")).join("L")}${t ? "Z" : ""}` : "", E = (e) => e.map((e) => T(e, !0)).join(""), D = [
	"#e8563a",
	"#4f7be0",
	"#f0c23c",
	"#a04fc4",
	"#35b8b0",
	"#f28a30",
	"#ef7ab8",
	"#6fbf4a"
], O = (e) => D[e % D.length], k = ([e, t]) => `transform="translate(${e} ${t})"`, A = (e, t) => e.selected === t ? " is-selected" : "", j = "<path d=\"M-5 6V-3A5 5 0 0 1 5-3V6Z\"/>", M = (e, t) => /landmark|place/.test(e) ? j : `<g transform="scale(1.4)">${t || "<circle r=\"5\"/>"}</g><path class="pin__door" d="M-2.6 4V-1.2A2.6 2.6 0 0 1 2.6-1.2V4Z"/>`;
function N(e, t, n, r, i, a, o = "") {
	let s = a.ways?.has(e), c = s ? M(r, o) : o || "<circle r=\"5\"/>";
	return `<g class="pin ${r}${s ? " pin--way" : ""}${A(a, e)}" data-key="${b(e)}" ${k(n)}><g class="fix"><circle class="hit" r="15"/>${c}<text x="${s ? 11 : 9}" y="4">${b(i)}</text></g><title>${b(i)}${s ? ": press to go in, hold to select" : ""}</title></g>`;
}
var P = (e, t) => `<g class="pin pin--place pin--still" ${k(e)}><g class="fix"><circle r="5"/><text x="9" y="4">${b(t)}</text></g></g>`, F = (e, t, n) => `<g class="pin pin--door" data-door="${b(t)}" ${k(e)}><g class="fix"><circle class="hit" r="15"/>${j}<text x="9" y="4">${b(n)}</text></g><title>${b(n)}: press to go through</title></g>`;
function I(e, t) {
	let n = x[t.zoneBy] ?? x.kind;
	return e.all("zones").map(([e, r]) => {
		let i = r.label;
		return `<g class="zone${A(t, e)}" data-key="${b(e)}"><path d="${E(r.shapes)}" fill="${n[String(r[t.zoneBy])] ?? "#999"}"/><g ${k(i)}><g class="fix"><text class="zone__name" text-anchor="middle">${b(r.name)}</text></g></g></g>`;
	}).join("");
}
var L = "<path d=\"M-7 6V-1A7 7 0 0 1 7-1V6H3V-1A3 3 0 0 0-3-1V6Z\"/>", R = (e) => `pin--gate${e.kind === "dock" ? " pin--dock" : ""}`;
function z(t, n, i, a, o) {
	let s = [...n.routes, ...n.lanes].map((e) => `<path class="road${c(i, e) ? " road--private" : ""}" d="${T(d(t, e), !1)}"/>`), l = p(t).filter(([e]) => r(u(e).list)?.place !== o).map(([, e]) => `<g class="pin ${R(e)} pin--still" ${k(e.at)}><g class="fix">${L}<text x="10" y="4">${b(e.name)}</text></g></g>`), f = t.all("circles").map(([t, r]) => N(t, r, e(r), "pin--circle", String(r.id), a, `<circle r="4.5" fill="${n.looks[String(r.look)] ?? "#fff"}"/>`));
	return s.join("") + f.join("") + l.join("");
}
function B(e) {
	let t = {};
	return g(e).map(([e, n]) => {
		let { list: r } = u(e), i = t[r] = (t[r] ?? -1) + 1;
		return `<g class="district${n.basis === "proposed" ? " is-proposed" : ""}"><path d="${T(n.points, !0)}" fill="${O(i)}"/><g ${k(_(n.points))}><g class="fix"><text class="zone__name" text-anchor="middle">${b(n.name)}</text></g></g></g>`;
	}).join("");
}
var V = (e, t) => (t.small_roads ?? []).map((t) => `<path class="road road--small road--${t.kind}" d="${T(f(e, t), !1)}"/>`).join("");
function H(t, n, r) {
	let i = {
		cities: "",
		villages: "",
		pois: "",
		landmarks: "",
		unnamed: ""
	}, a = {
		city: "cities",
		village: "villages",
		poi: "pois",
		landmark: "landmarks",
		water: "pois"
	}, o = {
		city: "<rect x=\"-6\" y=\"-6\" width=\"12\" height=\"12\" rx=\"2\"/>",
		poi: "<path d=\"M0-7 7 0 0 7-7 0Z\"/>",
		water: "<path d=\"M0-7 7 0 0 7-7 0Z\"/>",
		landmark: "<circle r=\"4\"/>",
		village: "<circle r=\"5\"/>"
	};
	for (let [r, s] of t.all("places")) {
		let t = String(s.kind);
		i[a[t] ?? "pois"] += N(r, s, e(s), `pin--${t}`, String(s.name), n, o[t]);
	}
	for (let [r, a] of t.all("unnamed")) i.unnamed += N(r, a, e(a), "pin--unnamed", "?", n, "<circle r=\"5\"/>");
	if (n.ways) for (let e of v(r)) i.pois += F(e.at, e.id, `${s(t, e.of)}: its lighthouse`);
	return i;
}
function U(e, t, n) {
	return e.all("notes").filter(([, e]) => e.view === t).map(([e, t]) => N(e, t, t.at, "pin--note", String(t.text || "Note").slice(0, 40), n, "<path d=\"M-7-7H7V7H0L-7 7Z\"/>")).join("");
}
var W = (e, t) => t === null || (typeof e.from != "number" || e.from <= t) && (typeof e.to != "number" || e.to >= t);
function G(r, s, c, u) {
	let d = [], f = /* @__PURE__ */ new Set(), p = 0;
	for (let e of i) for (let [i, u] of r.all(`layout:${s}/${e}`)) {
		if (u.ref && f.add(u.ref), !W(u, c.year) || m(i, u) && !c.districts) continue;
		let h = c.districts && e === "districts" && (u.kind === "district" || u.kind === "level");
		if (t.includes(e)) {
			if (!Array.isArray(u.at) || e === "exits" && r.all(`layout:${s}/gates`).some(([, e]) => a(e.at, u.at))) continue;
			let t = typeof u.ref == "string" ? r.get(n("places", u.ref)) : void 0, o = t?.n ? `${String(t.n)}. ` : "";
			d.push(N(i, u, u.at, e === "exits" ? "pin--exit" : e === "gates" ? R(u) : "pin--place", o + l(r, i, u), c, e === "exits" ? "<path d=\"M-6 6 0-7 6 6Z\"/>" : e === "gates" ? L : void 0));
			continue;
		}
		let g = u.points, v = typeof u.closed == "boolean" ? u.closed : o.includes(e), y = T(g, v), x = h ? O(p++) : C(e, u.kind), S = u.basis === "proposed" ? " is-proposed" : "", w = v && e !== "ways" && e !== "walls";
		d.push(`<g class="part part--${e}${h ? " part--district" : ""}${w ? " is-area" : ""}${S}${A(c, i)}" data-key="${b(i)}"><path class="hit" d="${y}"/><path class="part__line" d="${y}" ${w ? `fill="${x}" stroke="${x}"` : `stroke="${x}"`}/><title>${b(l(r, i, u))}</title>` + (e === "districts" && u.name ? `<g ${k(h ? _(g) : K(g))}><g class="fix"><text class="zone__name" text-anchor="middle">${b(u.name)}</text></g></g>` : "") + "</g>");
	}
	if (c.ways) for (let e of v(u)) {
		let t = e.of === s && y(r, s, e);
		t && d.push(F(t, e.id, "Its lighthouse"));
	}
	if (r.frame(s)?.space === "world") for (let [t, n] of r.all("places")) n.in === s && !f.has(n.id) && d.push(N(t, n, e(n), "pin--landmark", String(n.name), c));
	return d.join("");
}
function K(e) {
	let t = e.map((e) => e[0]), n = e.map((e) => e[1]);
	return [(Math.min(...t) + Math.max(...t)) / 2, (Math.min(...n) + Math.max(...n)) / 2];
}
function q(e, t) {
	if (!t) return null;
	if (Array.isArray(t.shapes)) return {
		rings: t.shapes,
		closed: !0
	};
	let n = r(u(e).list)?.part ?? "";
	return Array.isArray(t.points) ? {
		rings: [t.points],
		closed: typeof t.closed == "boolean" ? t.closed : o.includes(n)
	} : null;
}
export { U as a, q as c, V as d, I as f, P as i, E as l, b as n, w as o, m as p, G as r, H as s, B as t, z as u };
