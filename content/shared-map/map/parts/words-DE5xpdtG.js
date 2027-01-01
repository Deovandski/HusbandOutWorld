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
], r = (e, t) => `${e}/${t}`;
function i(e) {
	let t = e.lastIndexOf("/");
	return {
		list: e.slice(0, t),
		id: e.slice(t + 1)
	};
}
function a(e) {
	let t = /^layout:([^/]+)\/(\w+)$/.exec(e);
	return t ? {
		place: t[1],
		part: t[2]
	} : null;
}
function o(e, t) {
	if (e === t) return !0;
	if (typeof e != "object" || typeof t != "object" || !e || !t || Array.isArray(e) !== Array.isArray(t)) return !1;
	let n = e, r = t, i = Object.keys(n), a = Object.keys(r);
	return i.length === a.length && i.every((e) => e in r && o(n[e], r[e]));
}
function s(e, t) {
	let n = {}, r = {}, i = [];
	for (let a of /* @__PURE__ */ new Set([...Object.keys(e), ...Object.keys(t)])) a in e && a in t && o(e[a], t[a]) || (a in e && (n[a] = e[a]), a in t ? r[a] = t[a] : i.push(a));
	return {
		was: n,
		now: r,
		drop: i
	};
}
var c = class {
	base;
	commitId;
	edits = /* @__PURE__ */ new Map();
	done = [];
	undone = [];
	revision = 0;
	onchange = () => {};
	constructor(t, i = "") {
		this.base = function(t) {
			let i = /* @__PURE__ */ new Map(), a = (e, t) => {
				for (let n of t ?? []) {
					let t = r(e, n.id);
					if (i.has(t)) throw Error(`Two items are called ${t}`);
					i.set(t, n);
				}
			};
			a("places", t.world.places), a("unnamed", t.world.unnamed), a("circles", t.world.circles), a("zones", t.zones?.zones), a("unplaced", t.unplaced);
			for (let e of n) a(e, t.factions?.[e]);
			a("bandits", t.bandits), a("backers", t.backers), a("elevation", t.elevation && [t.elevation]);
			for (let n of t.layouts ?? []) {
				let t = { id: n.id };
				for (let [r, i] of Object.entries(n)) e.includes(r) || (t[r] = i);
				i.set(r(`layout:${n.id}/head`, n.id), t);
				for (let t of e) a(`layout:${n.id}/${t}`, n[t]);
			}
			return i;
		}(t), this.commitId = i;
	}
	get(e) {
		let t = this.edits.get(e);
		return t ? t.now ?? void 0 : this.base.get(e);
	}
	has(e) {
		return this.get(e) !== void 0;
	}
	all(e) {
		let t = [], n = (t) => i(t).list === e;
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
			let n = a(i(t).list);
			n?.part === "head" && this.has(t) && e.add(n.place);
		}
		return [...e];
	}
	frame(e) {
		return this.get(r(`layout:${e}/head`, e))?.frame;
	}
	freeId(e, t) {
		let n = t, i = 2;
		for (; this.base.has(r(e, n)) || this.has(r(e, n));) n = `${t}-${i++}`;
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
			o(this.get(e) ?? null, r) || (n.before.set(e, t), n.after.set(e, this.tidy(e, {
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
		return o(this.base.get(e) ?? null, t.now) && !t.note ? void 0 : t;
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
			let { list: t } = i(e.key), n = (e.now ?? e.was).id, r = e.note ? { note: e.note } : {};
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
			let { was: a, now: o, drop: c } = s(e.was, e.now);
			return {
				in: t,
				id: n,
				do: "change",
				was: a,
				now: o,
				...c.length ? { drop: c } : {},
				...r
			};
		});
		return {
			format: "vraki-atlas",
			version: 1,
			about: "Changes made in Vraki Atlas, to be made official. Apply with `node tools/apply.ts <this file>` in the vraki-atlas repository.",
			made: e.toISOString(),
			base: this.commitId,
			changes: t
		};
	}
	load(e, t = "Open a file") {
		if (!e || e.format !== "vraki-atlas" || !Array.isArray(e.changes)) throw Error("This is not a file saved by Vraki Atlas.");
		if (e.version !== 1) throw Error(`This file is version ${String(e.version)}, and this page reads version 1.`);
		for (let t of e.changes) {
			if (typeof t?.in != "string" || t.id === void 0 || ![
				"add",
				"change",
				"remove"
			].includes(t.do)) throw Error("A change in this file is damaged.");
			if (t.do !== "remove" && (typeof t.now != "object" || !t.now)) throw Error(`The change to ${t.in}/${t.id} says nothing new.`);
		}
		let n = /* @__PURE__ */ new Map();
		for (let t of e.changes) {
			let e = r(t.in, t.id), i = l(this.base.get(e) ?? null, t), a = this.tidy(e, {
				now: i.now,
				note: t.note,
				...i.clash.length ? { clash: i.clash } : {}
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
function l(e, t) {
	if (t.do === "remove") return {
		now: null,
		clash: []
	};
	if (t.do === "add") {
		let n = t.now;
		return {
			now: n,
			clash: e && !o(e, n) ? Object.keys(s(e, n).now) : []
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
			return !o(e[r], i) && !o(e[r], n[r]);
		})
	};
}
// src/atlas/factions.ts
var u = 1039;
[...Array.from({ length: 143 }, (e, t) => 680 + t * 5), u].sort((e, t) => e - t);
var d = /* @__PURE__ */ new WeakMap();
function f(e) {
	let t = d.get(e);
	if (t?.revision === e.revision) return t.book;
	let n = (t) => e.all(t).map(([, e]) => e), r = new Map(n("factions").map((e) => [e.id, e])), i = (e) => e.filter((e) => r.has(e.faction)), a = {
		factions: r,
		holds: i(n("holds")),
		byGround: /* @__PURE__ */ new Map(),
		events: i(n("events")),
		bases: i(n("bases"))
	};
	for (let e of a.holds) a.byGround.set(e.ground, [...a.byGround.get(e.ground) ?? [], e]);
	return d.set(e, {
		revision: e.revision,
		book: a
	}), a;
}
var p = (e, t) => String(e.get(t.startsWith("place:") ? r("places", t.slice(6)) : r("zones", t))?.name ?? t.replace("place:", ""));
function m(e, t) {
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
var h = .25, g = (e) => e < .25 ? 0 : Math.max(1, Math.round(e));
function _(e, t, n) {
	let r = t.years.findIndex(([e]) => e >= n), i = t.years[r]?.[0], a = i === n ? n : t.years[r - 1]?.[0];
	return t.ruled.includes(i) && t.ruled.includes(a) ? "ruled" : t.written.some(([e, t]) => n >= e && n <= t) ? "written" : e.ruling === "approved" && !t.proposed?.some(([e, t]) => n >= e && n <= t) ? "ruled" : "proposed";
}
function v(e, t, n, r, i = null) {
	return (e.byGround.get(t) ?? []).filter((e) => !i || e.faction === i).map((t) => {
		let i = e.factions.get(t.faction);
		return {
			faction: i,
			hold: t,
			level: function(e, t, n, r) {
				if (e.ruling === "rejected" || r === "old" && e.new) return 0;
				let i = m(t.years, n);
				return i < .25 || r === "settled" && _(e, t, n) === "proposed" ? 0 : i;
			}(i, t, n, r),
			basis: _(i, t, n)
		};
	}).filter((e) => e.level > 0).sort((e, t) => t.level - e.level);
}
// src/atlas/actions.ts
var y = [
	"ground",
	"districts",
	"buildings"
];
function b(e, t) {
	let n = e.get(r("places", t)) ?? e.all("places").find(([, e]) => e.marker === t)?.[1];
	return String(n?.name ?? e.get(r(`layout:${t}/head`, t))?.name ?? `Unnamed village ${t.replace("unnamed-", "")}`);
}
function x(e, t, n) {
	let o = n ?? e.get(t) ?? e.base.get(t), { list: s, id: c } = i(t), l = a(s);
	if (!o) return c;
	if (s === "circles") return `Road circle ${c}`;
	if (s === "unnamed") return `Unnamed village ${c.replace("unnamed-", "")}`;
	if (s === "notes") return `Note: ${String(o.text || "empty").slice(0, 40)}`;
	if (s === "factions") return String(o.name);
	if (s === "holds" || s === "bases" || s === "events") {
		let t = x(e, r("factions", String(o.faction)));
		return s === "events" ? `${t}, ${o.year ?? "no date"}` : `${t} in ${s === "holds" ? p(e, String(o.ground)) : x(e, r("places", String(o.place)))}`;
	}
	if (l?.part === "head") return `Layout of ${b(e, l.place)}`;
	if (typeof o.ref == "string") {
		let t = e.get(r("places", o.ref));
		if (t) return String(t.name);
	}
	return l?.part === "exits" && !o.name && Array.isArray(o.leads) && o.leads.length ? `To ${o.leads.map((t) => x(e, r("places", String(t)))).join(" and ")}` : String(o.name || String(o.kind ?? "").replaceAll("-", " ") || c);
}
function S(e, t) {
	let n = e.get(r("places", t)) ?? e.get(r("unnamed", t)) ?? e.all("places").find(([, e]) => e.marker === t)?.[1];
	return n ? [n.x, n.y] : null;
}
function C(e, [t, n]) {
	let r = !1;
	for (let i of e) for (let e = 0, a = i.length - 1; e < i.length; a = e++) {
		let [o, s] = i[e], [c, l] = i[a];
		s > n != l > n && t < (c - o) * (n - s) / (l - s) + o && (r = !r);
	}
	return r;
}
function w(e) {
	return Array.isArray(e.at) ? e.at : typeof e.x == "number" && typeof e.y == "number" ? [e.x, e.y] : null;
}
// src/atlas/layers.ts
var T = (e) => e.sort((e, t) => e.order - t.order), E = T([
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
		id: "elevation",
		title: "Heights and depths",
		order: 71,
		group: "colour",
		view: "world",
		off: !0,
		own: !0,
		later: !0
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
		id: "models",
		title: "3D models",
		order: 53,
		group: "places",
		view: "both",
		off: !0,
		own: !0,
		later: !0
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
T([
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
]), E.filter((e) => e.byYear).map((e) => e.id);
var D = E.filter((e) => e.moves).map((e) => e.id);
function O(e = {}) {
	let { layers: t, hidden: n } = e, r = ({ id: r, off: i, byYear: a, elsewhere: o, later: s }) => o ? !1 : t ? t[r] ?? !i : s ? !i : a ? !!e[r] : Array.isArray(n) ? !n.includes(r) : !i;
	return new Set(E.filter((e) => !r(e)).map((e) => e.id));
}
// src/atlas/towns.ts
var k = (e, t) => t === "summer" ? e : `${e}-${t}`, A = {
	village: 44,
	unnamed: 28
};
function j(e, t, { from: n, scale: r, size: i }) {
	let a = e.frame(t), o = S(e, t);
	if (!a || !o) return null;
	if (a.space === "local") {
		let e = t.startsWith("unnamed-"), n = e ? A.unnamed : A.village;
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
function M(e, t, n, r) {
	let i = (e + .5) / n * 2 - 1, a = (t + .5) / r * 2 - 1, o = (i ** 4 + a ** 4) ** .25, s = Math.min(1, Math.max(0, (1 - o) / .32));
	return s * s * (3 - 2 * s);
}
// src/atlas/travel.ts
var N = (e, t) => e.private_only?.places.includes(t) ?? !1, P = (e, t) => N(e, t.from) || N(e, t.to), F = (e, t) => !t.via && (e.fares?.main_roads ?? []).some(([e, n]) => e === t.from && n === t.to || e === t.to && n === t.from), 
// src/atlas/pace.ts
I = [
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
], L = (e) => e < 120 ? `${e} s` : `${e / 60} min`, R = (e) => `1 day = ${L(e)}`, z = (e, t) => e * Math.min(2, Math.max(.4, 60 / t)), 
// src/atlas/pixel/inside.ts
B = {
	sides: [],
	points: [],
	doors: [],
	floors: [],
	rooms: [],
	joins: [],
	ways: [],
	towns: []
}, 
// src/scripts/atlas/start.ts
V = (e) => async (t) => {
	let n = await fetch(`${e}/data/${t}`, { cache: "no-cache" });
	if (!n.ok) throw Error(`${t}: ${n.status}`);
	return n.json();
};
function H({ official: e, world: t, travel: n, drafts: r }, i) {
	let { zones: a, layouts: o, unplaced: s, factions: l, bandits: d, backers: f, elevation: p } = r;
	return {
		atlas: new c({
			world: t,
			zones: a,
			layouts: o,
			unplaced: s,
			factions: l,
			bandits: d,
			backers: f,
			elevation: p
		}, e.commit),
		world: t,
		travel: n,
		official: e,
		base: i,
		view: "world",
		selected: null,
		corner: null,
		armed: null,
		hidden: O(),
		still: !1,
		pace: 60,
		background: "plain",
		detail: "pixel",
		zooming: "static",
		weather: "full",
		details: function(e, t) {
			let n = { ...e };
			for (let { id: r, over: i } of t) i && (n[r] = {
				...Object.fromEntries(Object.entries(n[i] ?? {}).map(([e, t]) => [e, {
					...t,
					stand: !0
				}])),
				...e[r]
			});
			return n;
		}(r.details, r.kinds),
		kinds: r.kinds,
		whole: r.whole,
		second: r.second ?? B,
		side: null,
		looks: r.pixel ?? {
			places: {},
			things: {}
		},
		zoneBy: "kind",
		year: null,
		history: {
			year: u,
			show: "all",
			faction: null,
			ground: null,
			event: null,
			world: l?.world ?? []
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
var U = /* @__PURE__ */ new Map();
function W(e, t) {
	let n = U.get(e);
	if (n) return n;
	let r = t();
	return U.set(e, r), r.catch(() => U.delete(e)), r;
}
async function G(e) {
	if (e) try {
		return await W(e, async () => {
			let t = await fetch(e, { cache: "no-cache" });
			if (!t.ok) throw Error(`${e}: ${t.status}`);
			return await t.json();
		});
	} catch (e) {
		console.error(e);
	}
}
var K = (e, t) => (e ?? new URL("..", t).href).replace(/\/$/, ""), q = /* @__PURE__ */ new Map(), J = (...e) => e.map((e) => {
	let t = q.get(e);
	return t || ((t = new CSSStyleSheet()).replaceSync(e), q.set(e, t)), t;
}), Y = (e) => String(e ?? "").replace(/[&<>"']/g, (e) => `&#${e.charCodeAt(0)};`), 
// src/shared-map/words.ts
X = {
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
}, Z = (e) => (t = {}) => (n, r = {}) => (t[n] ?? e[n]).replace(/\{(\w+)\}/g, (e, t) => r[t] ?? e), Q = Z(X);
export { f as A, C, w as D, S as E, t as F, r as I, a as L, m as M, g as N, h as O, e as P, o as R, y as S, b as T, M as _, W as a, E as b, H as c, z as d, L as f, A as g, P as h, Y as i, v as j, u as k, V as l, F as m, Z as n, G as o, R as p, K as r, J as s, Q as t, I as u, k as v, x as w, D as x, j as y, i as z };
