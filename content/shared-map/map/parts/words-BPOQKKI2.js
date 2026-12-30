// src/atlas/model.ts
var e = [
	"ground",
	"districts",
	"ways",
	"walls",
	"buildings",
	"places",
	"exits",
	"gates"
], t = [
	"places",
	"exits",
	"gates"
], n = [
	"factions",
	"holds",
	"events",
	"bases"
], r = "Changes made in Vraki Atlas, to be made official. Apply with `node tools/apply.ts <this file>` in the vraki-atlas repository.", i = (e, t) => `${e}/${t}`;
function a(e) {
	let t = e.lastIndexOf("/");
	return {
		list: e.slice(0, t),
		id: e.slice(t + 1)
	};
}
function o(e) {
	let t = /^layout:([^/]+)\/(\w+)$/.exec(e);
	return t ? {
		place: t[1],
		part: t[2]
	} : null;
}
function s(e, t) {
	if (e === t) return !0;
	if (typeof e != "object" || typeof t != "object" || !e || !t || Array.isArray(e) !== Array.isArray(t)) return !1;
	let n = e, r = t, i = Object.keys(n), a = Object.keys(r);
	return i.length === a.length && i.every((e) => e in r && s(n[e], r[e]));
}
function c(t) {
	let r = /* @__PURE__ */ new Map(), a = (e, t) => {
		for (let n of t ?? []) {
			let t = i(e, n.id);
			if (r.has(t)) throw Error(`Two items are called ${t}`);
			r.set(t, n);
		}
	};
	a("places", t.world.places), a("unnamed", t.world.unnamed), a("circles", t.world.circles), a("zones", t.zones?.zones), a("unplaced", t.unplaced);
	for (let e of n) a(e, t.factions?.[e]);
	a("bandits", t.bandits), a("backers", t.backers);
	for (let n of t.layouts ?? []) {
		let t = { id: n.id };
		for (let [r, i] of Object.entries(n)) e.includes(r) || (t[r] = i);
		r.set(i(`layout:${n.id}/head`, n.id), t);
		for (let t of e) a(`layout:${n.id}/${t}`, n[t]);
	}
	return r;
}
function l(e, t) {
	let n = {}, r = {}, i = [];
	for (let a of /* @__PURE__ */ new Set([...Object.keys(e), ...Object.keys(t)])) a in e && a in t && s(e[a], t[a]) || (a in e && (n[a] = e[a]), a in t ? r[a] = t[a] : i.push(a));
	return {
		was: n,
		now: r,
		drop: i
	};
}
var u = class {
	base;
	commitId;
	edits = /* @__PURE__ */ new Map();
	done = [];
	undone = [];
	revision = 0;
	onchange = () => {};
	constructor(e, t = "") {
		this.base = c(e), this.commitId = t;
	}
	get(e) {
		let t = this.edits.get(e);
		return t ? t.now ?? void 0 : this.base.get(e);
	}
	has(e) {
		return this.get(e) !== void 0;
	}
	all(e) {
		let t = [], n = (t) => a(t).list === e;
		for (let [e, r] of this.base) {
			if (!n(e)) continue;
			let i = this.edits.get(e), a = i ? i.now : r;
			a && t.push([e, a]);
		}
		for (let [e, r] of this.edits) r.now && !this.base.has(e) && n(e) && t.push([e, r.now]);
		return t;
	}
	layouts() {
		let e = /* @__PURE__ */ new Set();
		for (let t of [...this.base.keys(), ...this.edits.keys()]) {
			let n = o(a(t).list);
			n?.part === "head" && this.has(t) && e.add(n.place);
		}
		return [...e];
	}
	frame(e) {
		return this.get(i(`layout:${e}/head`, e))?.frame;
	}
	freeId(e, t) {
		let n = t, r = 2;
		for (; this.base.has(i(e, n)) || this.has(i(e, n));) n = `${t}-${r++}`;
		return n;
	}
	commit(e, t) {
		let n = {
			label: e,
			at: Date.now(),
			before: /* @__PURE__ */ new Map(),
			after: /* @__PURE__ */ new Map()
		};
		for (let [e, r] of Object.entries(t)) {
			let t = this.edits.get(e);
			s(this.get(e) ?? null, r) || (n.before.set(e, t), n.after.set(e, this.tidy(e, {
				...t,
				now: r
			})));
		}
		this.push(n);
	}
	note(e, t) {
		let n = this.edits.get(e);
		if ((n?.note ?? "") === t) return;
		let r = this.tidy(e, {
			now: this.get(e) ?? null,
			...n,
			note: t || void 0
		});
		this.push({
			label: `Note on ${e}`,
			at: Date.now(),
			before: /* @__PURE__ */ new Map([[e, n]]),
			after: /* @__PURE__ */ new Map([[e, r]])
		});
	}
	noteOf(e) {
		return this.edits.get(e)?.note ?? "";
	}
	tidy(e, t) {
		return s(this.base.get(e) ?? null, t.now) && !t.note ? void 0 : t;
	}
	push(e) {
		if (!e.after.size) return;
		let t = this.done.at(-1);
		if (t && t.label === e.label && e.at - t.at < 900 && [...e.after.keys()].every((e) => t.after.has(e))) {
			for (let [n, r] of e.after) t.after.set(n, r);
			t.at = e.at;
		} else this.done.push(e);
		this.done.length > 300 && this.done.shift(), this.undone = [], this.put(e.after);
	}
	put(e) {
		for (let [t, n] of e) n ? this.edits.set(t, n) : this.edits.delete(t);
		this.revision++, this.onchange();
	}
	get canUndo() {
		return this.done.at(-1)?.label ?? "";
	}
	get canRedo() {
		return this.undone.at(-1)?.label ?? "";
	}
	undo() {
		let e = this.done.pop();
		e && (this.undone.push(e), this.put(e.before));
	}
	redo() {
		let e = this.undone.pop();
		e && (e.at = 0, this.done.push(e), this.put(e.after));
	}
	takeBack(e) {
		let t = new Map(e.map((e) => [e, this.edits.get(e)]).filter(([, e]) => e));
		this.push({
			label: "Take back",
			at: 0,
			before: new Map(t),
			after: new Map([...t.keys()].map((e) => [e, void 0]))
		});
	}
	changes() {
		let e = [];
		for (let [t, n] of this.edits) {
			let r = this.base.get(t) ?? null;
			(r || n.now) && e.push({
				key: t,
				was: r,
				now: n.now,
				note: n.note ?? "",
				clash: n.clash ?? [],
				do: r ? n.now ? "change" : "remove" : "add"
			});
		}
		return e;
	}
	toFile(e = /* @__PURE__ */ new Date()) {
		let t = this.changes().map((e) => {
			let { list: t } = a(e.key), n = (e.now ?? e.was).id, r = e.note ? { note: e.note } : {};
			if (e.do === "add") return {
				in: t,
				id: n,
				do: "add",
				now: e.now,
				...r
			};
			if (e.do === "remove") return {
				in: t,
				id: n,
				do: "remove",
				was: e.was,
				...r
			};
			let { was: i, now: o, drop: s } = l(e.was, e.now);
			return {
				in: t,
				id: n,
				do: "change",
				was: i,
				now: o,
				...s.length ? { drop: s } : {},
				...r
			};
		});
		return {
			format: "vraki-atlas",
			version: 1,
			about: r,
			made: e.toISOString(),
			base: this.commitId,
			changes: t
		};
	}
	load(e, t = "Open a file") {
		d(e);
		let n = /* @__PURE__ */ new Map();
		for (let t of e.changes) {
			let e = i(t.in, t.id), r = f(this.base.get(e) ?? null, t), a = this.tidy(e, {
				now: r.now,
				note: t.note,
				...r.clash.length ? { clash: r.clash } : {}
			});
			(a || this.edits.has(e)) && n.set(e, a);
		}
		this.push({
			label: t,
			at: 0,
			before: new Map([...n.keys()].map((e) => [e, this.edits.get(e)])),
			after: n
		});
	}
	replaceWith(e) {
		this.edits.clear(), this.revision++, this.load(e), this.forgetSteps(), this.onchange();
	}
	forgetSteps() {
		this.done = [], this.undone = [];
	}
};
function d(e) {
	let t = e;
	if (!t || t.format !== "vraki-atlas" || !Array.isArray(t.changes)) throw Error("This is not a file saved by Vraki Atlas.");
	if (t.version !== 1) throw Error(`This file is version ${String(t.version)}, and this page reads version 1.`);
	for (let e of t.changes) {
		if (typeof e?.in != "string" || e.id === void 0 || ![
			"add",
			"change",
			"remove"
		].includes(e.do)) throw Error("A change in this file is damaged.");
		if (e.do !== "remove" && (typeof e.now != "object" || !e.now)) throw Error(`The change to ${e.in}/${e.id} says nothing new.`);
	}
}
function f(e, t) {
	if (t.do === "remove") return {
		now: null,
		clash: []
	};
	if (t.do === "add") {
		let n = t.now;
		return {
			now: n,
			clash: e && !s(e, n) ? Object.keys(l(e, n).now) : []
		};
	}
	if (!e) return {
		now: {
			...t.was ?? {},
			...t.now,
			id: t.id
		},
		clash: ["removed from the official map"]
	};
	let n = {
		...e,
		...t.now
	};
	for (let e of t.drop ?? []) delete n[e];
	return {
		now: n,
		clash: [...Object.keys(t.now ?? {}), ...t.drop ?? []].filter((r) => {
			let i = t.was?.[r];
			return !s(e[r], i) && !s(e[r], n[r]);
		})
	};
}
var p = 1039;
[...Array.from({ length: 143 }, (e, t) => 680 + t * 5), p].sort((e, t) => e - t);
var m = /* @__PURE__ */ new WeakMap();
function h(e) {
	let t = m.get(e);
	if (t?.revision === e.revision) return t.book;
	let n = (t) => e.all(t).map(([, e]) => e), r = new Map(n("factions").map((e) => [e.id, e])), i = (e) => e.filter((e) => r.has(e.faction)), a = {
		factions: r,
		holds: i(n("holds")),
		byGround: /* @__PURE__ */ new Map(),
		events: i(n("events")),
		bases: i(n("bases"))
	};
	for (let e of a.holds) a.byGround.set(e.ground, [...a.byGround.get(e.ground) ?? [], e]);
	return m.set(e, {
		revision: e.revision,
		book: a
	}), a;
}
var g = (e) => e.startsWith("place:") ? i("places", e.slice(6)) : i("zones", e), _ = (e, t) => String(e.get(g(t))?.name ?? t.replace("place:", ""));
function v(e, t) {
	for (let n = 0; n < e.length; n++) {
		let [r, i] = e[n];
		if (t === r) return i;
		if (t < r) {
			if (!n) return 0;
			let [a, o] = e[n - 1];
			return o + (i - o) * (t - a) / (r - a);
		}
	}
	return 0;
}
var y = .25, b = (e) => e < .25 ? 0 : Math.max(1, Math.round(e));
function x(e, t, n) {
	let r = t.years.findIndex(([e]) => e >= n), i = t.years[r]?.[0], a = i === n ? n : t.years[r - 1]?.[0];
	return t.ruled.includes(i) && t.ruled.includes(a) ? "ruled" : t.written.some(([e, t]) => n >= e && n <= t) ? "written" : e.ruling === "approved" && !t.proposed?.some(([e, t]) => n >= e && n <= t) ? "ruled" : "proposed";
}
function S(e, t, n, r) {
	if (e.ruling === "rejected" || r === "old" && e.new) return 0;
	let i = v(t.years, n);
	return i < .25 || r === "settled" && x(e, t, n) === "proposed" ? 0 : i;
}
function C(e, t, n, r, i = null) {
	return (e.byGround.get(t) ?? []).filter((e) => !i || e.faction === i).map((t) => {
		let i = e.factions.get(t.faction);
		return {
			faction: i,
			hold: t,
			level: S(i, t, n, r),
			basis: x(i, t, n)
		};
	}).filter((e) => e.level > 0).sort((e, t) => t.level - e.level);
}
// src/atlas/actions.ts
var w = [
	"ground",
	"districts",
	"buildings"
];
function T(e, t) {
	let n = e.get(i("places", t)) ?? e.all("places").find(([, e]) => e.marker === t)?.[1];
	return String(n?.name ?? e.get(i(`layout:${t}/head`, t))?.name ?? `Unnamed village ${t.replace("unnamed-", "")}`);
}
function E(e, t, n) {
	let r = n ?? e.get(t) ?? e.base.get(t), { list: s, id: c } = a(t), l = o(s);
	if (!r) return c;
	if (s === "circles") return `Road circle ${c}`;
	if (s === "unnamed") return `Unnamed village ${c.replace("unnamed-", "")}`;
	if (s === "notes") return `Note: ${String(r.text || "empty").slice(0, 40)}`;
	if (s === "factions") return String(r.name);
	if (s === "holds" || s === "bases" || s === "events") {
		let t = E(e, i("factions", String(r.faction)));
		return s === "events" ? `${t}, ${r.year ?? "no date"}` : `${t} in ${s === "holds" ? _(e, String(r.ground)) : E(e, i("places", String(r.place)))}`;
	}
	if (l?.part === "head") return `Layout of ${T(e, l.place)}`;
	if (typeof r.ref == "string") {
		let t = e.get(i("places", r.ref));
		if (t) return String(t.name);
	}
	return l?.part === "exits" && !r.name && Array.isArray(r.leads) && r.leads.length ? `To ${r.leads.map((t) => E(e, i("places", String(t)))).join(" and ")}` : String(r.name || String(r.kind ?? "").replaceAll("-", " ") || c);
}
function D(e, t) {
	let n = e.get(i("places", t)) ?? e.get(i("unnamed", t)) ?? e.all("places").find(([, e]) => e.marker === t)?.[1];
	return n ? [n.x, n.y] : null;
}
function O(e, [t, n]) {
	let r = !1;
	for (let i of e) for (let e = 0, a = i.length - 1; e < i.length; a = e++) {
		let [o, s] = i[e], [c, l] = i[a];
		s > n != l > n && t < (c - o) * (n - s) / (l - s) + o && (r = !r);
	}
	return r;
}
function ee(e) {
	return Array.isArray(e.at) ? e.at : typeof e.x == "number" && typeof e.y == "number" ? [e.x, e.y] : null;
}
// src/atlas/layers.ts
var k = (e) => e.sort((e, t) => e.order - t.order), A = k([
	{
		id: "bahyum-meter",
		title: "Bahyum-meter, at the Moody Castle up close",
		order: 180,
		group: "sky",
		view: "both",
		own: !0
	},
	{
		id: "banners",
		title: "Banners and city names",
		order: 5,
		group: "places",
		view: "world",
		off: !0,
		elsewhere: !0
	},
	{
		id: "cities",
		title: "Cities",
		order: 10,
		group: "places",
		view: "world"
	},
	{
		id: "creatures",
		title: "Creatures and plants, one at a time",
		order: 78,
		group: "colour",
		view: "world",
		off: !0
	},
	{
		id: "danger",
		title: "Danger and encounters, by year",
		order: 90,
		group: "colour",
		view: "world",
		off: !0,
		byYear: !0
	},
	{
		id: "daylight",
		title: "Day and night",
		order: 160,
		group: "sky",
		view: "both",
		moves: !0
	},
	{
		id: "districts",
		title: "Districts",
		order: 55,
		group: "places",
		view: "both",
		off: !0
	},
	{
		id: "economy",
		title: "Economic regions",
		order: 74,
		group: "colour",
		view: "world",
		off: !0
	},
	{
		id: "factions",
		title: "Factions, by year",
		order: 80,
		group: "colour",
		view: "world",
		off: !0,
		byYear: !0
	},
	{
		id: "flingas",
		title: "Flingas",
		order: 110,
		group: "moves",
		view: "world",
		moves: !0
	},
	{
		id: "landmarks",
		title: "Landmarks in cities",
		order: 50,
		group: "places",
		view: "world"
	},
	{
		id: "lands",
		title: "Land regions",
		order: 76,
		group: "colour",
		view: "world",
		off: !0
	},
	{
		id: "mail-ways",
		title: "Mail ways and rest stops",
		order: 67,
		group: "ways",
		view: "world",
		off: !0,
		own: !0,
		later: !0
	},
	{
		id: "measures",
		title: "Distances and heights",
		order: 68,
		group: "ways",
		view: "world",
		off: !0
	},
	{
		id: "notes",
		title: "Notes",
		order: 100,
		group: "places",
		view: "both",
		own: !0
	},
	{
		id: "numbers",
		title: "Circle numbers, also from far away",
		order: 62,
		group: "ways",
		view: "world",
		off: !0,
		later: !0
	},
	{
		id: "people",
		title: "People in the towns",
		order: 140,
		group: "moves",
		view: "both",
		moves: !0
	},
	{
		id: "pois",
		title: "Points of interest",
		order: 40,
		group: "places",
		view: "world"
	},
	{
		id: "roads",
		title: "Roads and circles",
		order: 60,
		group: "ways",
		view: "both",
		off: !0
	},
	{
		id: "seasons",
		title: "Seasons",
		order: 145,
		group: "sky",
		view: "both",
		moves: !0
	},
	{
		id: "shops",
		title: "Shops and markets",
		order: 52,
		group: "places",
		view: "world",
		off: !0,
		own: !0,
		later: !0
	},
	{
		id: "small-roads",
		title: "Small roads to villages",
		order: 65,
		group: "ways",
		view: "both",
		off: !0
	},
	{
		id: "time-keeper",
		title: "Time Keeper",
		order: 170,
		group: "sky",
		view: "both",
		own: !0
	},
	{
		id: "traders",
		title: "Traders",
		order: 130,
		group: "moves",
		view: "world",
		moves: !0
	},
	{
		id: "trip-planner",
		title: "Trip planner",
		order: 69,
		group: "ways",
		view: "world",
		off: !0,
		own: !0,
		later: !0
	},
	{
		id: "unnamed",
		title: "Unnamed villages (?)",
		order: 30,
		group: "places",
		view: "world"
	},
	{
		id: "villages",
		title: "Villages",
		order: 20,
		group: "places",
		view: "world"
	},
	{
		id: "water",
		title: "Water regions",
		order: 72,
		group: "colour",
		view: "world",
		off: !0
	},
	{
		id: "weather",
		title: "Weather",
		order: 150,
		group: "sky",
		view: "both",
		moves: !0
	},
	{
		id: "wingas",
		title: "Wingas",
		order: 120,
		group: "moves",
		view: "world",
		moves: !0
	},
	{
		id: "zones",
		title: "Zones",
		order: 70,
		group: "colour",
		view: "world",
		off: !0
	}
]);
k([
	{
		id: "add",
		title: "Add",
		order: 50,
		count: "n-waiting"
	},
	{
		id: "backers",
		title: "Backers",
		order: 40
	},
	{
		id: "changes",
		title: "Changes",
		order: 70,
		count: "n-changes"
	},
	{
		id: "danger",
		title: "Danger",
		order: 30
	},
	{
		id: "factions",
		title: "Factions",
		order: 20
	},
	{
		id: "layers",
		title: "Layers",
		order: 10
	},
	{
		id: "selected",
		title: "Selected",
		order: 60
	}
]), A.filter((e) => e.byYear).map((e) => e.id);
var j = A.filter((e) => e.moves).map((e) => e.id);
function M(e = {}) {
	let { layers: t, hidden: n } = e, r = ({ id: r, off: i, byYear: a, elsewhere: o, later: s }) => o ? !1 : t ? t[r] ?? !i : s ? !i : a ? !!e[r] : Array.isArray(n) ? !n.includes(r) : !i;
	return new Set(A.filter((e) => !r(e)).map((e) => e.id));
}
// src/atlas/towns.ts
var N = (e, t) => t === "summer" ? e : `${e}-${t}`;
function P(e, t) {
	let n = { ...e };
	for (let { id: r, over: i } of t) i && (n[r] = {
		...Object.fromEntries(Object.entries(n[i] ?? {}).map(([e, t]) => [e, {
			...t,
			stand: !0
		}])),
		...e[r]
	});
	return n;
}
var F = {
	village: 44,
	unnamed: 28
};
function I(e, t, { from: n, scale: r, size: i }) {
	let a = e.frame(t), o = D(e, t);
	if (!a || !o) return null;
	if (a.space === "local") {
		let e = t.startsWith("unnamed-"), n = e ? F.unnamed : F.village;
		return {
			at: o,
			size: [n, n * i[1] / i[0]],
			least: e ? 16 : 26
		};
	}
	let s = [n[0] + i[0] / 2 / r, n[1] + i[1] / 2 / r], [c, l] = [i[0] / r, i[1] / r];
	if (a.space === "world") return {
		at: s,
		size: [c, l],
		least: 60
	};
	let u = a.on_map;
	if (!u) return null;
	let d = Math.sqrt(Math.abs(u[0] * u[4] - u[1] * u[3]));
	return {
		at: [u[0] * s[0] + u[1] * s[1] + u[2], u[3] * s[0] + u[4] * s[1] + u[5]],
		size: [c * d, l * d],
		least: 60
	};
}
function L(e, t, n, r) {
	let i = (e + .5) / n * 2 - 1, a = (t + .5) / r * 2 - 1, o = (i ** 4 + a ** 4) ** .25, s = Math.min(1, Math.max(0, (1 - o) / .32));
	return s * s * (3 - 2 * s);
}
// src/atlas/travel.ts
var R = (e, t) => e.private_only?.places.includes(t) ?? !1, z = (e, t) => R(e, t.from) || R(e, t.to), B = (e, t) => !t.via && (e.fares?.main_roads ?? []).some(([e, n]) => e === t.from && n === t.to || e === t.to && n === t.from), V = [
	300,
	240,
	180,
	120,
	90,
	60,
	45,
	30,
	20,
	15,
	10,
	5
], H = (e) => e < 120 ? `${e} s` : `${e / 60} min`, U = (e) => `1 day = ${H(e)}`, W = (e, t) => e * Math.min(2, Math.max(.4, 60 / t)), G = {
	sides: [],
	points: [],
	doors: [],
	floors: [],
	rooms: [],
	joins: [],
	ways: [],
	towns: []
}, K = (e) => async (t) => {
	let n = await fetch(`${e}/data/${t}`, { cache: "no-cache" });
	if (!n.ok) throw Error(`${t}: ${n.status}`);
	return n.json();
};
function q({ official: e, world: t, travel: n, drafts: r }, i) {
	let { zones: a, layouts: o, unplaced: s, factions: c, bandits: l, backers: d } = r;
	return {
		atlas: new u({
			world: t,
			zones: a,
			layouts: o,
			unplaced: s,
			factions: c,
			bandits: l,
			backers: d
		}, e.commit),
		world: t,
		travel: n,
		official: e,
		base: i,
		view: "world",
		selected: null,
		corner: null,
		armed: null,
		hidden: M(),
		still: !1,
		pace: 60,
		background: "plain",
		detail: "pixel",
		zooming: "static",
		weather: "full",
		details: P(r.details, r.kinds),
		kinds: r.kinds,
		whole: r.whole,
		second: r.second ?? G,
		side: null,
		looks: r.pixel ?? {
			places: {},
			things: {}
		},
		zoneBy: "kind",
		year: null,
		history: {
			year: p,
			show: "all",
			faction: null,
			ground: null,
			event: null,
			world: c?.world ?? []
		},
		danger: {
			show: "bandits",
			season: "spring",
			ground: null
		},
		region: {
			land: "forests",
			creature: ""
		},
		game: {
			backer: null,
			lane: ""
		}
	};
}
// src/shared-map/loads.ts
var J = /* @__PURE__ */ new Map();
function Y(e, t) {
	let n = J.get(e);
	if (n) return n;
	let r = t();
	return J.set(e, r), r.catch(() => J.delete(e)), r;
}
async function X(e) {
	if (e) try {
		return await Y(e, async () => {
			let t = await fetch(e, { cache: "no-cache" });
			if (!t.ok) throw Error(`${e}: ${t.status}`);
			return await t.json();
		});
	} catch (e) {
		console.error(e);
	}
}
var Z = (e, t) => (e ?? new URL("..", t).href).replace(/\/$/, ""), Q = /* @__PURE__ */ new Map(), te = (...e) => e.map((e) => {
	let t = Q.get(e);
	return t || ((t = new CSSStyleSheet()).replaceSync(e), Q.set(e, t)), t;
}), ne = (e) => String(e ?? "").replace(/[&<>"']/g, (e) => `&#${e.charCodeAt(0)};`), re = {
	map: "Map. Drag it or use the arrow keys to move it, press a place to pick it. Plus and minus zoom.",
	loading: "Loading the map…",
	failed: "The map could not be loaded. Check your connection and reload the page.",
	hint: "Press a place to see its name.",
	wheel: "Press the map first, and the wheel zooms it.",
	closer: "Zoom in",
	further: "Zoom out",
	fit: "Show everything",
	full: "Fill the screen",
	layers: "Layers",
	find: "Find a place",
	found: "What was found",
	none: "Nothing on the map has that name.",
	everyone: "Every faction",
	more: "Read more",
	"more-about": "Read about {name}",
	spoilers: "with spoilers",
	zone: "Zone: {zone}",
	held: "Here: {factions}",
	nobody: "No faction holds this ground",
	once: "Once here: {factions}",
	routes: "On the road {routes}",
	home: "Lives in {regions}",
	also: "Found in {regions} too",
	lives: "Lives here",
	"lives-also": "Found here too",
	"hash-band": "Hash: {band}",
	level: "{danger}: {level}",
	"layer-banners": "Banners and city names",
	"layer-cities": "Cities",
	"layer-creatures": "Creatures and plants",
	"layer-danger": "Danger",
	"layer-daylight": "Day and night",
	"layer-districts": "Districts",
	"layer-economy": "Economic regions",
	"layer-factions": "Factions",
	"layer-flingas": "Flingas",
	"layer-landmarks": "Landmarks in cities",
	"layer-lands": "Land regions",
	"layer-measures": "Distances and heights",
	"layer-numbers": "Circle numbers",
	"layer-people": "People in the towns",
	"layer-pois": "Points of interest",
	"layer-roads": "Roads and circles",
	"layer-seasons": "Seasons",
	"layer-small-roads": "Small roads to villages",
	"layer-towns": "Pictures of the towns",
	"layer-traders": "Traders",
	"layer-unnamed": "Unnamed villages",
	"layer-villages": "Villages",
	"layer-water": "Water regions",
	"layer-weather": "Weather",
	"layer-wingas": "Wingas",
	"layer-zones": "Zones",
	"layers-colour": "Colours over the map",
	"layers-moves": "What moves",
	"layers-places": "Places",
	"layers-sky": "Seasons and sky",
	"layers-ways": "Roads and travel",
	"land-forests": "Forests",
	"land-highlands": "Highlands",
	"land-lowlands": "Lowlands",
	"land-open-land": "Open land",
	"land-swamps": "Swamps",
	"group-beasts": "Beasts",
	"group-fauna": "Fauna",
	"group-flora": "Flora",
	"kind-creatures": "Creature or plant",
	"kind-economy": "Economic region",
	"kind-factions": "Faction",
	"kind-lands": "Land region",
	"kind-circle": "Road circle",
	"kind-city": "City",
	"kind-landmark": "Landmark",
	"kind-poi": "Point of interest",
	"kind-unnamed": "Village without a name",
	"kind-village": "Village",
	"kind-water": "Water region",
	"kind-zone": "Zone",
	"danger-bandits": "Bandits",
	"danger-hash": "Hash",
	"danger-nature": "Nature"
}, $ = (e) => (t = {}) => (n, r = {}) => (t[n] ?? e[n]).replace(/\{(\w+)\}/g, (e, t) => r[t] ?? e), ie = $(re);
export { h as A, O as C, ee as D, D as E, t as F, i as I, o as L, v as M, b as N, y as O, e as P, s as R, w as S, T, L as _, Y as a, A as b, q as c, W as d, H as f, F as g, z as h, ne as i, C as j, p as k, K as l, B as m, $ as n, X as o, U as p, Z as r, te as s, ie as t, V as u, N as v, E as w, j as x, I as y, a as z };
