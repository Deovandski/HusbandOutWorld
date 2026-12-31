import { D as e, F as t, I as n, L as r, P as i, R, S, T as s, h, w, z as u } from "./words-B11-yT0j.js";
import { n as d, r as f, t as p } from "./gates-ChUNqXRP.js";
// src/atlas/districts.ts
var m = (e, t) => t?.kind === "district" && r(u(e).list)?.part === "districts", c = (e) => e.all("places").filter(([, e]) => e.kind === "city").flatMap(([t]) => ((e, t) => e.all(`layout:${t}/districts`).filter(([, e]) => (e.kind === "district" || e.kind === "level") && Array.isArray(e.points) && !!e.name))(e, u(t).id));
function g(e) {
	let t = 0, n = 0, r = 0;
	return e.forEach((i, R) => {
		let S = e[(R + 1) % e.length], s = i[0] * S[1] - S[0] * i[1];
		t += s, n += (i[0] + S[0]) * s, r += (i[1] + S[1]) * s;
	}), t ? [n / (3 * t), r / (3 * t)] : e[0];
}
// src/atlas/enter.ts
var _ = (e) => e.sides.filter((t) => !!t.at && !!t.of && !e.doors.some((e) => e.to === t.id));
function v(e, t, n) {
	let r = e.all(`layout:${t}/buildings`).find(([, e]) => e.kind === n.side)?.[1]?.points;
	if (!r?.length) return null;
	let i = (e) => (Math.min(...e) + Math.max(...e)) / 2;
	return [i(r.map((e) => e[0])), i(r.map((e) => e[1]))];
}
// src/scripts/atlas/draw.ts
var y = (e) => String(e ?? "").replace(/[&<>"']/g, (e) => `&#${e.charCodeAt(0)};`), b = {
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
}, x = {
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
}, o = (e, t) => x[String(t)] ?? x[e] ?? "#999", C = ({ base: e }, t, [n, r], i = "") => `<image class="${i}" href="${y(`${e}/data/${t}`)}" width="${n}" height="${r}" preserveAspectRatio="none"/>`, l = (e, t) => e.length ? `M${e.map((e) => e.join(" ")).join("L")}${t ? "Z" : ""}` : "", T = (e) => e.map((e) => l(e, !0)).join(""), E = [
	"#e8563a",
	"#4f7be0",
	"#f0c23c",
	"#a04fc4",
	"#35b8b0",
	"#f28a30",
	"#ef7ab8",
	"#6fbf4a"
], D = (e) => E[e % E.length], O = ([e, t]) => `transform="translate(${e} ${t})"`, k = (e, t) => e.selected === t ? " is-selected" : "", A = "<path d=\"M-5 6V-3A5 5 0 0 1 5-3V6Z\"/>", j = (e, t) => /landmark|place/.test(e) ? A : `<g transform="scale(1.4)">${t || "<circle r=\"5\"/>"}</g><path class="pin__door" d="M-2.6 4V-1.2A2.6 2.6 0 0 1 2.6-1.2V4Z"/>`;
function M(e, t, n, r, i, R, S = "") {
	let s = R.ways?.has(e), h = s ? j(r, S) : S || "<circle r=\"5\"/>";
	return `<g class="pin ${r}${s ? " pin--way" : ""}${k(R, e)}" data-key="${y(e)}" ${O(n)}><g class="fix"><circle class="hit" r="15"/>${h}<text x="${s ? 11 : 9}" y="4">${y(i)}</text></g><title>${y(i)}${s ? ": press to go in, hold to select" : ""}</title></g>`;
}
var N = (e, t) => `<g class="pin pin--place pin--still" ${O(e)}><g class="fix"><circle r="5"/><text x="9" y="4">${y(t)}</text></g></g>`, P = (e, t, n) => `<g class="pin pin--door" data-door="${y(t)}" ${O(e)}><g class="fix"><circle class="hit" r="15"/>${A}<text x="9" y="4">${y(n)}</text></g><title>${y(n)}: press to go through</title></g>`;
function F(e, t) {
	let n = b[t.zoneBy] ?? b.kind;
	return e.all("zones").map(([e, r]) => {
		let i = r.label;
		return `<g class="zone${k(t, e)}" data-key="${y(e)}"><path d="${T(r.shapes)}" fill="${n[String(r[t.zoneBy])] ?? "#999"}"/><g ${O(i)}><g class="fix"><text class="zone__name" text-anchor="middle">${y(r.name)}</text></g></g></g>`;
	}).join("");
}
var I = "<path d=\"M-7 6V-1A7 7 0 0 1 7-1V6H3V-1A3 3 0 0 0-3-1V6Z\"/>", L = (e) => `pin--gate${e.kind === "dock" ? " pin--dock" : ""}`;
function a(t, n, i, R, S) {
	let s = [...n.routes, ...n.lanes].map((e) => `<path class="road${h(i, e) ? " road--private" : ""}" d="${l(d(t, e), !1)}"/>`), w = p(t).filter(([e]) => r(u(e).list)?.place !== S).map(([, e]) => `<g class="pin ${L(e)} pin--still" ${O(e.at)}><g class="fix">${I}<text x="10" y="4">${y(e.name)}</text></g></g>`), f = t.all("circles").map(([t, r]) => M(t, r, e(r), "pin--circle", String(r.id), R, `<circle r="4.5" fill="${n.looks[String(r.look)] ?? "#fff"}"/>`));
	return s.join("") + f.join("") + w.join("");
}
function z(e) {
	let t = {};
	return c(e).map(([e, n]) => {
		let { list: r } = u(e), i = t[r] = (t[r] ?? -1) + 1;
		return `<g class="district${n.basis === "proposed" ? " is-proposed" : ""}"><path d="${l(n.points, !0)}" fill="${D(i)}"/><g ${O(g(n.points))}><g class="fix"><text class="zone__name" text-anchor="middle">${y(n.name)}</text></g></g></g>`;
	}).join("");
}
var B = (e, t) => (t.small_roads ?? []).map((t) => `<path class="road road--small road--${t.kind}" d="${l(f(e, t), !1)}"/>`).join("");
function V(t, n, r) {
	let i = {
		cities: "",
		villages: "",
		pois: "",
		landmarks: "",
		unnamed: ""
	}, R = {
		city: "cities",
		village: "villages",
		poi: "pois",
		landmark: "landmarks",
		water: "pois"
	}, S = {
		city: "<rect x=\"-6\" y=\"-6\" width=\"12\" height=\"12\" rx=\"2\"/>",
		poi: "<path d=\"M0-7 7 0 0 7-7 0Z\"/>",
		water: "<path d=\"M0-7 7 0 0 7-7 0Z\"/>",
		landmark: "<circle r=\"4\"/>",
		village: "<circle r=\"5\"/>"
	};
	for (let [r, s] of t.all("places")) {
		let t = String(s.kind);
		i[R[t] ?? "pois"] += M(r, s, e(s), `pin--${t}`, String(s.name), n, S[t]);
	}
	for (let [r, R] of t.all("unnamed")) i.unnamed += M(r, R, e(R), "pin--unnamed", "?", n, "<circle r=\"5\"/>");
	if (n.ways) for (let e of _(r)) i.pois += P(e.at, e.id, `${s(t, e.of)}: its lighthouse`);
	return i;
}
function H(e, t, n) {
	return e.all("notes").filter(([, e]) => e.view === t).map(([e, t]) => M(e, t, t.at, "pin--note", String(t.text || "Note").slice(0, 40), n, "<path d=\"M-7-7H7V7H0L-7 7Z\"/>")).join("");
}
var U = (e, t) => t === null || (typeof e.from != "number" || e.from <= t) && (typeof e.to != "number" || e.to >= t);
function W(r, s, h, u) {
	let d = [], f = /* @__PURE__ */ new Set(), p = 0;
	for (let e of i) for (let [i, u] of r.all(`layout:${s}/${e}`)) {
		if (u.ref && f.add(u.ref), !U(u, h.year) || m(i, u) && !h.districts) continue;
		let c = h.districts && e === "districts" && (u.kind === "district" || u.kind === "level");
		if (t.includes(e)) {
			if (!Array.isArray(u.at) || e === "exits" && r.all(`layout:${s}/gates`).some(([, e]) => R(e.at, u.at))) continue;
			let t = typeof u.ref == "string" ? r.get(n("places", u.ref)) : void 0, S = t?.n ? `${String(t.n)}. ` : "";
			d.push(M(i, u, u.at, e === "exits" ? "pin--exit" : e === "gates" ? L(u) : "pin--place", S + w(r, i, u), h, e === "exits" ? "<path d=\"M-6 6 0-7 6 6Z\"/>" : e === "gates" ? I : void 0));
			continue;
		}
		let _ = u.points, v = typeof u.closed == "boolean" ? u.closed : S.includes(e), b = l(_, v), x = c ? D(p++) : o(e, u.kind), C = u.basis === "proposed" ? " is-proposed" : "", T = v && e !== "ways" && e !== "walls";
		d.push(`<g class="part part--${e}${c ? " part--district" : ""}${T ? " is-area" : ""}${C}${k(h, i)}" data-key="${y(i)}"><path class="hit" d="${b}"/><path class="part__line" d="${b}" ${T ? `fill="${x}" stroke="${x}"` : `stroke="${x}"`}/><title>${y(w(r, i, u))}</title>` + (e === "districts" && u.name ? `<g ${O(c ? g(_) : G(_))}><g class="fix"><text class="zone__name" text-anchor="middle">${y(u.name)}</text></g></g>` : "") + "</g>");
	}
	if (h.ways) for (let e of _(u)) {
		let t = e.of === s && v(r, s, e);
		t && d.push(P(t, e.id, "Its lighthouse"));
	}
	if (r.frame(s)?.space === "world") for (let [t, n] of r.all("places")) n.in === s && !f.has(n.id) && d.push(M(t, n, e(n), "pin--landmark", String(n.name), h));
	return d.join("");
}
function G(e) {
	let t = e.map((e) => e[0]), n = e.map((e) => e[1]);
	return [(Math.min(...t) + Math.max(...t)) / 2, (Math.min(...n) + Math.max(...n)) / 2];
}
function K(e, t) {
	if (!t) return null;
	if (Array.isArray(t.shapes)) return {
		rings: t.shapes,
		closed: !0
	};
	let n = r(u(e).list)?.part ?? "";
	return Array.isArray(t.points) ? {
		rings: [t.points],
		closed: typeof t.closed == "boolean" ? t.closed : S.includes(n)
	} : null;
}
export { H as a, K as c, B as d, F as f, N as i, T as l, y as n, C as o, m as p, W as r, V as s, z as t, a as u };
