import { C as e, E as t, I as n, d as r, f as i, p as a, u as o, w as s, x as c } from "./words-4rpcFWJd.js";
import { a as l, i as u, n as d, o as f, r as p, t as m } from "./clock-awdIeffh.js";
import { i as h } from "./gates-3EiH-mSg.js";
import { n as g } from "./canvas-DXnvXbUl.js";
import { n as _, r as v } from "./sun-BU-r8Ql9.js";
import { t as y } from "./grounds-BgoogEIp.js";
import { t as b } from "./scene-BdzEiNur.js";
var x = {
	format: "vraki-life",
	version: 1,
	status: "draft",
	_about: [
		"What moves on the world map and in the towns: Flingas, Wingas, traders and the people in the streets (Deovandski, 2026-12-26).",
		"Nothing is saved. Where everybody is comes from the date alone, so every game that follows these rules sees the same Winga on the same road on the same day.",
		"says: a rule in words. basis: written (the lore already says it, with its source), ruled (Deovandski decided it) or proposed (it waits for Deovandski).",
		"The numbers beside a rule are what src/atlas/life.ts reads. README.md says how a game can follow them.",
		"Chances are for one departure a day, each way, 0 to 1. Lengths are in units of the world map (1.5 km), times in Vraki days."
	],
	flinga: {
		count: 7,
		leg: 14,
		stays: .4,
		stay_days: 5,
		circle: 26,
		from_hifuna: .15,
		fades: 10,
		winters: [1039],
		rules: [
			{
				id: "flinga-no-route",
				says: "Flingas have no migratory pattern: each one flies wherever it likes.",
				basis: "written",
				source: "World Lore › Beasts, Flinga"
			},
			{
				id: "flinga-circles",
				says: "Sometimes one flies over a city for days.",
				basis: "written",
				source: "World Lore › Beasts, Flinga"
			},
			{
				id: "flinga-never-lands",
				says: "Nobody has ever seen one land, so it never does here either.",
				basis: "written",
				source: "World Lore › Beasts, Flinga"
			},
			{
				id: "flinga-winter",
				says: "They are gone during Adrian, the winter, in most years. In 1039 A.G. they stayed.",
				basis: "written",
				source: "World Lore › Beasts, Flinga; World Timeline, 1039 A.G."
			},
			{
				id: "flinga-night",
				says: "They fly by day and by night.",
				basis: "proposed"
			},
			{
				id: "flinga-how-many",
				says: "Seven of them are in the sky over the map at a time, and one flies from one spot to the next in fourteen days.",
				basis: "proposed"
			}
		]
	},
	winga: {
		to_forway: .3,
		between: .01,
		own_line: 1,
		leaves: [.625, .6875],
		swap: .03,
		stays: .3,
		aside: 5,
		turns: 18,
		rules: [
			{
				id: "winga-embassies",
				says: "Wingas fly back and forth between the embassies, and between Wingarest and One Way Camp in Hifuna.",
				basis: "ruled",
				source: "World Lore › Embassies & Guilds, Embassies; World Lore Q&A › Travel, Q20 and T16"
			},
			{
				id: "winga-way",
				says: "They follow the main roads and the coast, and fly straight on a few ways of their own, such as by the Half-Cruro Guest Hut to Tastyleaf. They never fly over the open ocean or the open desert, where the Sunpathing Towers guide them.",
				basis: "ruled",
				source: "World Lore Q&A › Travel, T15, T16 and T18 to T20"
			},
			{
				id: "winga-mood",
				says: "The castle's mood has a way of its own, from Bahyum's village straight to Tolerideme.",
				basis: "ruled",
				source: "World Lore Q&A › Travel, T19"
			},
			{
				id: "winga-leaves",
				says: "They leave once a day, at Sunnulow.",
				basis: "ruled",
				source: "World Lore Q&A › Travel, Q19"
			},
			{
				id: "winga-speed",
				says: "A letter takes as many days as Winga mail takes in every game: winga_mail in world/travel.json, a day for every two road circles.",
				basis: "ruled",
				source: "World Lore Q&A › Travel, T13"
			},
			{
				id: "winga-relay",
				says: "Letters fly on through the night. At every rest stop and embassy on the way, the people there hand them to a fresh Winga. The day they land stays the same.",
				basis: "ruled",
				source: "World Lore Q&A › Travel, T22"
			},
			{
				id: "winga-pouch",
				says: "One Winga carries several letters, in the small pouch on its back. How many depends on what is written, and on what else is in the pouch.",
				basis: "ruled",
				source: "World Lore Q&A › Travel, T22 and Q25"
			},
			{
				id: "winga-swap",
				says: "Handing the letters over takes less than an hour. The Winga that brought them stays there for a few hours to rest.",
				basis: "proposed"
			},
			{
				id: "winga-guard",
				says: "Over every embassy, a guard on a Big Winga keeps watch.",
				basis: "written",
				source: "World Lore › Embassies & Guilds, Embassies"
			},
			{
				id: "winga-how-often",
				says: "On three days out of ten, one leaves each embassy for Forway, and one comes back. Between two other embassies it is one day in a hundred. With the castle's mood one leaves every day, because Bahyum's tracker is updated daily.",
				basis: "proposed"
			}
		]
	},
	trader: {
		main: .3,
		other: .09,
		cruro: .04,
		leaves: [0, .08],
		never_to: ["hifuna"],
		leaves_out: ["winga", "wood-people"],
		rules: [
			{
				id: "trader-pace",
				says: "A trader covers one road circle a day.",
				basis: "ruled",
				source: "World Lore › Economy, Travel; World Lore Q&A › Travel, T2"
			},
			{
				id: "trader-night",
				says: "They sleep at a road circle every night: by a campfire on land, in a bunk on the water.",
				basis: "ruled",
				source: "World Lore › Economy, Nights on the Road; World Lore Q&A › Travel, T2, T5 and T23"
			},
			{
				id: "trader-day",
				says: "They leave as the sun comes up, and reach the next circle as it goes down there.",
				basis: "proposed"
			},
			{
				id: "trader-boat",
				says: "On the circles of water they go by boat, and on land with an Egua and a wagon.",
				basis: "written",
				source: "World Lore › Economy, Travel"
			},
			{
				id: "trader-hifuna",
				says: "No trader goes to Hifuna: only adventurers, people getting banned and Forway guards do.",
				basis: "ruled",
				source: "World Lore › Economy, Travel; World Lore Q&A › Travel, T12"
			},
			{
				id: "trader-load",
				says: "A trader carries something their region has the comparative advantage in, from trade/trade.json, but no Winga and no Wood People.",
				basis: "proposed"
			},
			{
				id: "trader-how-often",
				says: "On three days out of ten, one leaves each end of a main road. On the other roads it is about one day in eleven, and to Cruro one in twenty-five.",
				basis: "proposed"
			}
		]
	},
	town: {
		walkers: [4, 70],
		a_walker_per: 600,
		speed: 9,
		home_at_night: .85,
		winga_takes: .2,
		wingas: [1, 2],
		rules: [
			{
				id: "town-walkers",
				says: "People walk the streets and stop here and there. A larger town has more of them.",
				basis: "proposed"
			},
			{
				id: "town-traders",
				says: "Traders come in by the ways out of town that the city view has, and leave by another. By a way of water, they come by boat.",
				basis: "proposed"
			},
			{
				id: "town-wingas",
				says: "In a town with an embassy, a Winga or two land at it and leave from it every day, at Sunnulow. On some days another one lands with letters for elsewhere, and a fresh one flies on with them.",
				basis: "proposed"
			},
			{
				id: "town-night",
				says: "As it gets dark most people go home, and only a few stay out. No trader sets out before the morning.",
				basis: "proposed"
			}
		]
	}
}, S = /* @__PURE__ */ new Set([
	"deep blue",
	"teal",
	"deep green"
]), C = (e) => `day ${e.toLocaleString("en")}`, w = (e) => {
	let t = Math.min(1, Math.max(0, e));
	return t * t * (3 - 2 * t);
}, T = (e, t) => {
	let n = Math.hypot(t[0] - e[0], t[1] - e[1]) || 1;
	return [(t[0] - e[0]) / n, (t[1] - e[1]) / n];
}, E = (e, t) => {
	let { when: n, far: r } = e, i = 1, a = 0;
	for (; i < n.length - 1 && n[i] <= t;) r[i] === r[i - 1] && a++, i++;
	let o = r[i] === r[i - 1], s = Math.min(1, Math.max(0, (t - n[i - 1]) / (n[i] - n[i - 1] || 1))), c = 1;
	return o ? c = 0 : (i > 1 && (c = Math.min(c, (t - n[i - 1]) / D)), i < n.length - 1 && (c = Math.min(c, (n[i] - t) / D))), {
		far: r[i - 1] + (r[i] - r[i - 1]) * s,
		rests: o,
		up: w(c),
		stops: a
	};
}, D = .03, O = (e) => `${e}${e % 100 > 10 && e % 100 < 14 ? "th" : [
	"th",
	"st",
	"nd",
	"rd"
][e % 10] ?? "th"}`, k = (e) => {
	let t = [0];
	for (let n = 1; n < e.length; n++) t.push(t[n - 1] + Math.hypot(e[n][0] - e[n - 1][0], e[n][1] - e[n - 1][1]));
	return t;
}, A = (e, t, n) => {
	let r = 1;
	for (; r < t.length - 1 && t[r] <= n;) r++;
	let [i, a] = [e[r - 1], e[r]], o = (n - t[r - 1]) / (t[r] - t[r - 1] || 1);
	return {
		i: r,
		spot: [i[0] + (a[0] - i[0]) * o, i[1] + (a[1] - i[1]) * o]
	};
}, j = class {
	ways = [];
	posts = [];
	today = null;
	times = /* @__PURE__ */ new Map();
	places;
	constructor(e) {
		this.places = e;
		let t = new Map(e.circles.map((e) => [Number(e.id), e])), { trader: n, winga: r } = x, i = (t, n) => e.main.some(([e, r]) => e === t && r === n || e === n && r === t);
		for (let [r, a] of e.roads.entries()) {
			let o = a.ids.filter((e) => t.has(e)), s = e.spot(a.from), c = e.spot(a.to);
			if (!s || !c || !o.length) continue;
			let l = o.map((e) => [Number(t.get(e).x), Number(t.get(e).y)]), u = o.map((e) => S.has(String(t.get(e).look))), d = [a.from, a.to].includes("cruro") ? n.cruro : i(a.from, a.to) ? n.main : n.other, f = (t, i, a, s, c, l) => {
				n.never_to.includes(i) || n.never_to.includes(t) || this.ways.push({
					id: `trader ${r} ${t} ${i}`,
					from: t,
					to: i,
					days: o.length,
					chance: d,
					line: a,
					far: k(a),
					boat: s,
					camps: c,
					afloat: c.filter((e, t) => l[t]),
					goods: e.goods(t).filter((e) => !n.leaves_out.includes(e.id)).map((e) => e.name)
				});
			}, p = (t, n, r) => {
				let i = e.wayIn?.(t, o[r]), a = i?.points ?? [n];
				return {
					line: a,
					by: a.map(() => i ? !i.land : u[r])
				};
			}, m = p(a.from, s, 0), h = p(a.to, c, o.length - 1), g = [
				...m.line.slice().reverse(),
				...l,
				...h.line
			], _ = [
				...m.by,
				...u.slice(1).map((e, t) => e || u[t]),
				...h.by
			], v = l.map((e, t) => m.line.length + t);
			f(a.from, a.to, g, _, v, u), f(a.to, a.from, g.slice().reverse(), _.slice().reverse(), v.map((e) => g.length - 1 - e).reverse(), u.slice().reverse());
		}
		let a = new Set(e.mail.rests.map(String)), o = (e) => e.flatMap((t, n) => n && n < e.length - 1 && a.has(String(t)) ? [n] : []);
		for (let t of e.mail.posts) for (let n of e.mail.posts) {
			let i = e.mail.days(t, n), a = e.mail.line(t, n);
			t === n || !i || a.length < 2 || this.posts.push({
				id: `winga ${t} ${n}`,
				from: t,
				to: n,
				days: i,
				chance: t === "forway" || n === "forway" ? r.to_forway : r.between,
				line: a,
				far: k(a),
				rests: o(a)
			});
		}
		for (let { from: t, to: n, days: i, carries: a } of e.mail.own) {
			let s = e.mail.line(t, n);
			this.posts.push({
				id: `winga ${t} ${n}`,
				from: t,
				to: n,
				days: i,
				chance: r.own_line,
				line: s,
				far: k(s),
				rests: o(s),
				carries: a
			});
		}
	}
	trips(e) {
		if (this.today?.whole === e) return this.today;
		let t = /* @__PURE__ */ new Map(), n = (n, r) => n.flatMap((n) => {
			let i = [];
			for (let a = e - n.days - 1; a <= e; a++) {
				let e = `${n.id} ${a}`, o = g(e);
				if (o() >= n.chance) continue;
				let s = o(), c = this.times.get(e) ?? r(n, a, s);
				t.set(e, c), i.push({
					way: n,
					day: a,
					left: c.when[0],
					load: o(),
					...c
				});
			}
			return i;
		});
		return this.today = {
			whole: e,
			traders: n(this.ways, (e, t, n) => this.traderTimes(e, t, n)),
			wingas: n(this.posts, (e, t, n) => this.wingaTimes(e, t, n))
		}, this.times = t, this.today;
	}
	light(e, t) {
		return this.places.sun?.(e, t) ?? [.25, .75];
	}
	traderTimes({ line: e, far: t, camps: n }, r, i) {
		let { leaves: a } = x.trader, o = [r + this.light(r, e[0])[0] + a[0] + i * (a[1] - a[0])], s = [0];
		n.forEach((n, i) => {
			o.push(r + i + this.light(r + i, e[n])[1], r + i + 1 + this.light(r + i + 1, e[n])[0]), s.push(t[n], t[n]);
		});
		let c = t[t.length - 1], l = s[s.length - 1], u = 0;
		for (let e = 1; e < o.length; e += 2) u += o[e] - o[e - 1];
		let d = this.light(r + n.length, e[e.length - 1])[1] + r + n.length;
		return o.push(Math.min(o[o.length - 1] + (c - l) * u / (l || 1), d)), s.push(c), {
			when: o,
			far: s
		};
	}
	wingaTimes({ far: e, rests: t, days: n }, r, i) {
		let { leaves: a, swap: o } = x.winga, s = [r + a[0] + i * (a[1] - a[0])], c = [0], l = s[0] + n, u = e[e.length - 1], d = u / (n - t.length * o);
		return t.forEach((t, n) => {
			let r = s[0] + e[t] / d + n * o;
			s.push(r, r + o), c.push(e[t], e[t]);
		}), {
			when: [...s, l],
			far: [...c, u]
		};
	}
	at(e, t) {
		return [
			...t.has("trader") ? this.traders(e) : [],
			...t.has("winga") ? this.wingas(e) : [],
			...t.has("flinga") ? this.flingas(e) : []
		];
	}
	*traders(e) {
		let { name: t } = this.places;
		for (let { way: n, ...r } of this.trips(Math.floor(e)).traders) {
			if (e < r.left || e >= r.when[r.when.length - 1]) continue;
			let { far: i, rests: a, stops: o } = E(r, e), { i: s, spot: c } = A(n.line, n.far, i), l = a ? n.afloat.includes(s - 1) : n.boat[s - 1], u = n.goods[Math.floor(r.load * n.goods.length)], d = a ? l ? ", asleep in a bunk" : ", at a campfire for the night" : l ? ", by boat" : "";
			yield {
				id: `${n.id} ${r.day}`,
				kind: "trader",
				at: c,
				to: T(n.line[s - 1], n.line[s]),
				boat: l,
				rests: a,
				up: 1,
				there: 1,
				says: () => `A trader ${u ? `carrying ${u} ` : ""}from ${t(n.from)} to ${t(n.to)}${d}: ${o < n.days ? `${C(o + 1)} of ${n.days}` : "the last stretch"}.`
			};
		}
	}
	*wingas(e) {
		let { name: t } = this.places;
		for (let { way: n, ...r } of this.trips(Math.floor(e)).wingas) {
			let i = (e - r.left) / n.days;
			if (i < 0 || i >= 1) continue;
			let { aside: a, turns: o } = x.winga, s = n.far[n.far.length - 1], { far: c, rests: l, up: u, stops: d } = E(r, e), f = r.far.slice(1, -1), p = (e) => {
				let t = Math.min(o, e, s - e, ...f.map((t) => Math.abs(t - e)));
				if (t <= 0) return A(n.line, n.far, e).spot;
				let [r, i, c] = [
					e - t,
					e,
					e + t
				].map((e) => A(n.line, n.far, e).spot), l = a * Math.min(1, t / o) / (2 * t);
				return [(r[0] + 2 * i[0] + c[0]) / 4 - (c[1] - r[1]) * l, (r[1] + 2 * i[1] + c[1]) / 4 + (c[0] - r[0]) * l];
			};
			yield {
				id: `winga ${n.from} ${n.to} ${r.day}`,
				kind: "winga",
				at: p(c),
				to: T(p(c), p(Math.min(s, c + 2))),
				boat: !1,
				rests: l,
				up: u,
				there: w(Math.min(i, 1 - i) * n.days * 12),
				says: () => `A Winga with ${n.carries ?? "mail"} from ${t(n.from)} to ${t(n.to)}${l ? ", at a stop where a fresh one takes over" : d ? `, the ${O(d + 1)} to carry it` : ""}: ${C(Math.floor(e - r.left) + 1)} of ${n.days}.`
			};
			for (let i = 1; i < r.when.length - 1; i += 2) {
				let a = e - r.when[i + 1];
				if (a < 0 || a >= x.winga.stays) continue;
				let o = p(r.far[i]);
				yield {
					id: `winga ${n.from} ${n.to} ${r.day} rests ${i}`,
					kind: "winga",
					at: o,
					to: T(p(r.far[i] - 2), o),
					boat: !1,
					rests: !0,
					up: 0,
					there: w((x.winga.stays - a) * 12),
					says: () => `A Winga at rest. Another one took its letters, and flew on to ${t(n.to)}.`
				};
			}
		}
	}
	spotOf(e, t) {
		let n = g(`flinga ${e} ${t}`), { cities: r, spot: i, size: a } = this.places, o = n(), s = r[Math.floor(n() * r.length)], c = i("hifuna");
		return o < x.flinga.stays && s && i(s) ? {
			at: i(s),
			stays: s
		} : o > 1 - x.flinga.from_hifuna && c ? {
			at: c,
			stays: null
		} : {
			at: [a[0] * (.04 + .92 * n()), a[1] * (.05 + .9 * n())],
			stays: null
		};
	}
	flight(e, t) {
		let { leg: n, stay_days: r, circle: i } = x.flinga, a = t / n + e / x.flinga.count, o = Math.floor(a), s = this.spotOf(e, o), c = s.stays ? r / n : 0, l = a - o, u = l < c ? 0 : (l - c) / (1 - c), [d, f, p, m] = [
			this.spotOf(e, o - 1).at,
			s.at,
			this.spotOf(e, o + 1).at,
			this.spotOf(e, o + 2).at
		], h = this.spotOf(e, o + 1).stays, g = s.stays && h ? w(u) : s.stays ? u * u * (2 - u) : h ? u + u * u - u * u * u : u, _ = (e) => {
			let t = s.stays ? 0 : (p[e] - d[e]) / 2, n = h ? 0 : (m[e] - f[e]) / 2, r = g * g, i = r * g;
			return (2 * i - 3 * r + 1) * f[e] + (i - 2 * r + g) * t + (3 * r - 2 * i) * p[e] + (i - r) * n;
		}, v = s.stays ? l < c ? 1 : 1 - w(u * 3) : 0, y = h ? w((u - .67) * 3) : 0, b = i * Math.max(v, y), S = t * 2 * Math.PI / .9 + e;
		return {
			at: [_(0) + Math.cos(S) * b, _(1) + Math.sin(S) * b * .6],
			stays: v === 1 ? s.stays : null
		};
	}
	inSky(e) {
		let { year: t, of: n } = p(e), { fades: r, winters: i } = x.flinga, a = d - m[3].days, o = n + e % 1;
		return i.includes(t) ? o < r && !i.includes(t - 1) ? w(o / r) : 1 : o >= a ? 1 - w((o - a) / r) : o < r && !i.includes(t - 1) ? w(o / r) : 1;
	}
	*flingas(e) {
		let t = this.inSky(e);
		if (!(t <= 0)) for (let n = 0; n < x.flinga.count; n++) {
			let { at: r, stays: i } = this.flight(n, e), a = this.flight(n, e + .01).at;
			yield {
				id: `flinga ${n}`,
				kind: "flinga",
				at: r,
				to: T(r, a),
				boat: !1,
				rests: !1,
				up: 1,
				there: t,
				says: () => i ? `A Flinga, flying over ${this.places.name(i)} for days.` : "A Flinga. Nobody knows where it is going."
			};
		}
	}
}, M = 4, N = 160, P = 100, F = {
	s: 1,
	p: 1,
	f: 2.5,
	o: 4
}, I = { w: 1 }, L = (e) => [e % N * M + M / 2, Math.floor(e / N) * M + M / 2], R = class {
	cells;
	streets = [];
	walkers = [];
	gates = [];
	ground;
	roll;
	constructor(e, t, n) {
		this.ground = t, this.roll = g(`town ${e}`), this.cells = t.walk.map((e) => e.replace(/(\d+)(\D)/g, (e, t, n) => n.repeat(Number(t)))).join("");
		for (let e = 0; e < this.cells.length; e++) this.cells[e] === "s" && this.streets.push(e);
		if (!this.streets.length) for (let e = 0; e < this.cells.length; e++) (this.cells[e] === "f" || this.cells[e] === "p") && this.streets.push(e);
		if (!this.streets.length) return;
		let [r, i] = x.town.walkers, a = Math.round(Math.min(i, Math.max(r, n / x.town.a_walker_per)));
		for (let t = 0; t < a; t++) this.walkers.push(this.somebody("people", g(`${e} ${t}`), this.street(this.roll)));
		for (let { kind: e, at: n } of t.exits) {
			let t = e === "boat", r = this.near(n, t ? I : F);
			r !== null && this.gates.push({
				cell: r,
				boat: t
			});
		}
		this.gates.slice(0, 8).forEach((t, n) => {
			n % 2 == 0 && this.walkers.push(this.somebody(t.boat ? "boat" : "wagon", g(`${e} trader ${n}`), t.cell));
		});
	}
	somebody(e, t, n) {
		let r = e === "people", i = L(n);
		return {
			look: e,
			who: Math.floor(t() * 6),
			pace: x.town.speed * (r ? .7 + t() * .6 : 1.15),
			off: r ? [t() * 3 - 1.5, t() * 3 - 1.5] : [0, 0],
			roll: t,
			path: [i],
			far: [0],
			start: 0,
			end: r ? t() * 6 : t() * 25,
			cell: n,
			stage: 0,
			stop: i,
			left: t() < .5
		};
	}
	street(e) {
		return this.streets[Math.floor(e() * this.streets.length)];
	}
	near([e, t], n) {
		let r = null, i = 64, a = Math.floor(e / M), o = Math.floor(t / M);
		for (let e = Math.max(0, o - 8); e <= Math.min(99, o + 8); e++) for (let t = Math.max(0, a - 8); t <= Math.min(159, a + 8); t++) {
			let s = (t - a) ** 2 + (e - o) ** 2;
			s < i && this.cells[e * N + t] in n && (i = s, r = e * N + t);
		}
		return r;
	}
	way(e, t, n) {
		let r = (/* @__PURE__ */ new Float32Array(16e3)).fill(1e400), i = (/* @__PURE__ */ new Int32Array(16e3)).fill(-1), a = [[e]], o = /* @__PURE__ */ new Uint8Array(16e3);
		r[e] = 0;
		for (let e = 0; e < a.length; e++) for (let s of a[e] ?? []) {
			if (o[s]) continue;
			if (o[s] = 1, t(s)) {
				let e = [s];
				for (; i[e[0]] >= 0;) e.unshift(i[e[0]]);
				return e;
			}
			let c = s % N, l = Math.floor(s / N);
			for (let t = -1; t <= 1; t++) for (let o = -1; o <= 1; o++) {
				let u = c + o, d = l + t, f = d * N + u, p = n[this.cells[f]];
				if (!o && !t || u < 0 || d < 0 || u >= N || d >= P || !p || o && t && (!n[this.cells[l * N + u]] || !n[this.cells[d * N + c]])) continue;
				let m = r[s] + p * (o && t ? 1.414 : 1);
				m < r[f] && (r[f] = m, i[f] = s, (a[Math.max(e, Math.floor(m * 2))] ??= []).push(f));
			}
		}
		return null;
	}
	next(e, t, n) {
		let r = e.look === "people", i = e.look === "boat", a = i ? I : F, o, s = r ? 1 + e.roll() * 7 : 8 + e.roll() * 10;
		if (!r && n > .4) {
			Object.assign(e, {
				start: t,
				end: t + 1 + e.roll() * 4,
				path: [e.stop],
				far: [0]
			});
			return;
		}
		if (r) {
			let t = this.street(e.roll);
			for (let n = 0; n < 12; n++) {
				let n = this.street(e.roll), r = (t) => Math.hypot(t % N - e.cell % N, Math.floor(t / N) - Math.floor(e.cell / N));
				(r(n) < r(t) && r(n) > 6 || r(t) < 6) && (t = n);
			}
			o = this.way(e.cell, (e) => e === t, a);
		} else if (e.stage === 0) {
			let t = i ? -1 : this.streets.reduce((t, n) => this.central(n, e.who) < this.central(t, e.who) ? n : t);
			(o = this.way(e.cell, i ? (e) => this.moored(e) : (e) => e === t, a)) && (e.stage = 1);
		} else {
			let t = this.gates.filter((e) => e.boat === i), n = t[Math.floor(e.roll() * t.length)].cell;
			o = this.way(e.cell, (e) => e === n, a), e.stage = 0, s = 6 + e.roll() * 20;
		}
		if (!o || o.length < 2) {
			e.start = t, e.end = t + 3 + e.roll() * 5, e.path = [e.stop], e.far = [0];
			return;
		}
		let c = o.map((t, n) => {
			let [r, i] = L(t);
			return n ? [r + e.off[0], i + e.off[1]] : e.stop;
		}), l = [0];
		for (let e = 1; e < c.length; e++) l.push(l[e - 1] + Math.hypot(c[e][0] - c[e - 1][0], c[e][1] - c[e - 1][1]));
		Object.assign(e, {
			path: c,
			far: l,
			start: t,
			end: t + l[l.length - 1] / e.pace + s,
			cell: o[o.length - 1],
			stop: c[c.length - 1]
		});
	}
	central(e, t) {
		return Math.abs(e % N - N / 2 - (t - 2.5) * 8) + Math.abs(Math.floor(e / N) - P / 2);
	}
	moored(e) {
		return [
			e - 1,
			e + 1,
			e - N,
			e + N
		].some((e) => "ps".includes(this.cells[e] ?? "x"));
	}
	at(e, t = {
		day: e / 20,
		sun: [.25, .75],
		dark: 0
	}) {
		let n = [], r = this.walkers.reduce((t, n) => e >= n.end && n.end < (t?.end ?? 1e400) ? n : t, null);
		r && this.next(r, e, t.dark);
		let i = this.walkers.filter((e) => e.look === "people").length * (1 - x.town.home_at_night * t.dark);
		for (let [t, r] of this.walkers.entries()) {
			let a = (e - r.start) * r.pace, o = r.far[r.far.length - 1], s = a < o, c = 1;
			for (; c < r.far.length - 1 && r.far[c] < a;) c++;
			let l = r.path[Math.min(c, r.path.length) - 1], u = r.path[c] ?? l, d = s ? (a - r.far[c - 1]) / (r.far[c] - r.far[c - 1] || 1) : 1;
			Math.abs(u[0] - l[0]) > .5 && (r.left = u[0] < l[0]);
			let f = Math.min(1, a / 14), p = r.look === "people" ? Math.min(1, Math.max(0, i - t)) : r.stage === 1 ? f : Math.min(1, Math.max(0, (o - a) / 14));
			p > 0 && n.push({
				look: r.look,
				who: r.who,
				at: [l[0] + (u[0] - l[0]) * d, l[1] + (u[1] - l[1]) * d],
				left: r.left,
				moves: s,
				high: 0,
				there: r.far.length > 1 || r.look === "people" ? p : r.stage
			});
		}
		return n.sort((e, t) => e.at[1] - t.at[1]).concat(this.wingas(e, t));
	}
	wingas(e, { day: t }) {
		let n = this.ground.embassy, { winga_takes: r, wingas: i } = x.town, [a, o] = x.winga.leaves, s = [];
		if (!n) return s;
		for (let e of [Math.floor(t) - 1, Math.floor(t)]) {
			let c = g(`mail ${e}`), l = [];
			for (let t of [!0, !1]) for (let n = Math.floor(i[0] + c() * (i[1] - i[0] + 1)); n > 0; n--) l.push({
				start: e + a + c() * (o - a) - (t ? r : 0),
				comes: t
			});
			if (c() < .5) {
				let t = e + c();
				l.push({
					start: t,
					comes: !0
				}, {
					start: t + r + x.winga.swap,
					comes: !1
				});
			}
			for (let { start: e, comes: i } of l) {
				let a = (t - e) / r, o = c() * 2 * Math.PI;
				if (a < 0 || a > 1) continue;
				let l = i ? 1 - a : a, u = 420 * l * l, d = Math.cos(o) < 0;
				s.push({
					look: "winga",
					who: 0,
					at: [n[0] + Math.cos(o) * u, n[1] + Math.sin(o) * u * .7],
					left: i ? !d : d,
					moves: !0,
					high: 60 * Math.min(1, l * 2.2),
					there: Math.min(1, (1 - l) * 4, l * 14)
				});
			}
		}
		let c = e * .45;
		return s.push({
			look: "guard",
			who: 0,
			at: [n[0] + Math.cos(c) * 46, n[1] + Math.sin(c) * 24],
			left: Math.sin(c) > 0,
			moves: !0,
			high: 48,
			there: 1
		}), s;
	}
};
// src/atlas/winga.ts
function z(e, t, n) {
	let r = t.winga_mail, i = new Map(e.places.map((e) => [e.id, e])), a = new Map([
		...e.places,
		...e.unnamed,
		...e.circles
	].map((e) => [e.id, [e.x, e.y]]));
	for (let e of r.rest_stops) e.x !== void 0 && e.y !== void 0 && a.set(e.id, [e.x, e.y]);
	let o = (e, t) => [String(e), String(t)].sort().join(" "), s = /* @__PURE__ */ new Map(), c = /* @__PURE__ */ new Map(), l = /* @__PURE__ */ new Set(), u = new Set(e.circles.map((e) => e.id)), d = (e, t, n) => {
		for (let [r, i] of [[t, n], [n, t]]) e.set(r, (e.get(r) ?? /* @__PURE__ */ new Set()).add(i));
	}, f = new Set(e.lanes.flatMap((e) => e.to ? [`${e.from}~${e.to}`] : []));
	for (let e of n) {
		if (e.on !== "air" && !e.roads.every((e) => f.has(e)) && d(s, e.a, e.b), !e.who.includes("winga")) continue;
		let t = (e.points ?? []).map((e) => {
			let t = `${e[0]},${e[1]}`;
			return a.set(t, e), u.add(t), t;
		}), n = [
			e.a,
			...t,
			e.b
		];
		for (let t = 1; t < n.length; t++) d(c, n[t - 1], n[t]), e.on === "air" && l.add(o(a.get(n[t - 1]), a.get(n[t])));
	}
	let p = r.outposts;
	for (let [e, t] of Object.entries(p)) d(c, e, t);
	let m = (e, t) => {
		let [n, r] = [a.get(e), a.get(t)];
		return n && r ? Math.hypot(n[0] - r[0], n[1] - r[1]) : 0;
	}, h = e.circles.filter((e) => s.has(e.id));
	for (let t of e.places) {
		if (s.has(t.id) || t.off_map || t.in || !["city", "village"].includes(t.kind)) continue;
		let e = h[0], n = 1e400;
		for (let r of h) {
			let i = m(r.id, t.id);
			(i < n || i === n && r.id < e.id) && (e = r, n = i);
		}
		e && d(s, t.id, e.id);
	}
	let g = /* @__PURE__ */ new Map([[s, /* @__PURE__ */ new Map()], [c, /* @__PURE__ */ new Map()]]), _ = (e, t) => {
		let n = g.get(t), r = n.get(e);
		if (r) return r;
		let i = /* @__PURE__ */ new Map([[e, {
			circles: 0,
			far: 0,
			before: null
		}]]), a = /* @__PURE__ */ new Set([e]), o = (e, t) => e.circles < t.circles || e.circles === t.circles && e.far < t.far;
		for (; a.size;) {
			let e;
			for (let t of a) (e === void 0 || o(i.get(t), i.get(e))) && (e = t);
			a.delete(e);
			let n = i.get(e);
			for (let r of t.get(e) ?? []) {
				let t = {
					circles: n.circles + +!!u.has(r),
					far: n.far + m(e, r),
					before: e
				}, s = i.get(r);
				(!s || o(t, s)) && (i.set(r, t), a.add(r));
			}
		}
		return n.set(e, i), i;
	}, v = (e) => i.get(e)?.in ?? e, y = (e, t) => _(v(e), c).get(v(t))?.circles, b = (e, t) => {
		let n = _(v(e), c), r = [];
		if (n.has(v(t))) for (let e = v(t); e !== null; e = n.get(e)?.before ?? null) r.unshift(e);
		return r;
	}, x = (e, t) => b(e, t).filter((e) => !(e in p)).map((e) => a.get(e)), S = [.../* @__PURE__ */ new Set(["forway", ...e.places.flatMap((e) => e.id.endsWith("-embassy") && e.in ? [e.in] : [])])].sort(), C = [...S, ...Object.keys(p)].sort(), w = (e) => {
		let t = v(e);
		if (C.includes(t) || !i.has(t)) return C.find((e) => e === t);
		let n = _(t, s);
		return S.filter((e) => n.has(e)).sort((e, r) => n.get(e).circles - n.get(r).circles || m(t, e) - m(t, r))[0];
	}, T = (e) => Math.max(r.min_days, Math.ceil(e / r.circles_per_day)), E = (e, t) => {
		if (![e, t].every((e) => C.includes(v(e)))) return;
		if (v(e) === v(t)) return r.same_town_days;
		let n = y(e, t);
		return n === void 0 ? void 0 : T(n);
	}, D = (r.own_lines ?? []).flatMap((e) => {
		let t = y(e.from, e.to);
		return t === void 0 ? [] : [{
			...e,
			circles: t,
			days: T(t)
		}];
	});
	return {
		towns: [...s.keys()].filter((e) => typeof e == "string" && i.has(e)).sort(),
		embassies: S,
		posts: C,
		nearest: w,
		circles: y,
		way: b,
		flies: (e) => c.has(e),
		line: x,
		net: () => {
			let e = /* @__PURE__ */ new Map(), t = C.flatMap((e, t) => C.slice(t + 1).map((t) => [e, t]));
			for (let [n, r] of [...t, ...D.map((e) => [e.from, e.to])]) x(n, r).forEach((t, n, r) => {
				if (!n) return;
				let i = o(r[n - 1], t);
				e.set(i, {
					from: r[n - 1],
					to: t,
					air: l.has(i)
				});
			});
			return [...e.values()];
		},
		own: D,
		rests: [...r.rest_stops.flatMap((e) => e.by), ...C].flatMap((e) => a.has(e) ? [a.get(e)] : []),
		spot: (e) => e.x === void 0 || e.y === void 0 ? a.get(e.kind === "winga-rest" ? e.by[0] : e.id) : [e.x, e.y],
		days: E,
		answer: (e, t) => {
			let n = E(e, t);
			return n === void 0 ? n : 2 * n || r.same_town_answer_days;
		}
	};
}
// src/scripts/atlas/life.ts
var B = {
	flinga: "flingas",
	winga: "wingas",
	trader: "traders"
}, V = "people", H = .8, U = 1.7, W = 5.5, G = .75, [K, q] = [.22, .45], J = (e, t = 0, n = 1) => Math.min(n, Math.max(t, e)), Y = (e, [t, n], r, i) => {
	let a = 24 * r;
	return e.flatMap(([e, o]) => {
		let s = [t + e * r, n + o * r];
		return s[0] > -a && s[1] > -a && s[0] < i.clientWidth + a && s[1] < i.clientHeight + a ? [{
			at: s,
			reach: a
		}] : [];
	});
}, X = class {
	day;
	playing;
	app;
	close;
	away = !1;
	paths = [];
	canvas;
	pen;
	box;
	seen;
	lying;
	painters = /* @__PURE__ */ new Set();
	index = null;
	sheets = /* @__PURE__ */ new Map();
	life = null;
	towns = /* @__PURE__ */ new Map();
	frame = 0;
	last = 0;
	seconds = 0;
	strolls = 0;
	sun;
	fires = [];
	drawn = [];
	constructor(e, t, n, r, o = !1) {
		this.app = e, this.close = o, this.seen = n, this.lying = r, this.sun = v(e.world);
		let { month: s, date: c, time: u } = p(f(/* @__PURE__ */ new Date()));
		this.day = e.guest?.day ?? l(1039, s, c) + u, this.playing = !e.still && e.guest?.clock !== !1 && !matchMedia("(prefers-reduced-motion: reduce)").matches, this.canvas = document.createElement("canvas"), this.canvas.className = "atlas__life", this.canvas.setAttribute("aria-hidden", "true"), t.after(this.canvas), this.pen = this.canvas.getContext("2d"), this.box = document.createElement("div"), this.box.className = "atlas__clock", this.box.innerHTML = `<button type="button" class="clock__play"></button><details><summary title="Choose another date"></summary><form>
      <label class="field"><span>Day</span><input name="date" inputmode="numeric" maxlength="3" autocomplete="off"></label>
      <label class="field"><span>Month</span><select name="month">${m.map((e, t) => `<option value="${t}">${e.name}, ${e.season.toLowerCase()}</option>`).join("")}</select></label>
      <label class="field"><span>Year, A.G.</span><input name="year" inputmode="numeric" maxlength="4" autocomplete="off"></label>
      <button class="main">Go to this date</button></form></details>
      <div class="clock__pace" role="group" aria-label="How fast the days go by"><button type="button" title="Slower" aria-label="Slower">−</button><button type="button" title="Back to ${a(20)}"></button><button type="button" title="Faster" aria-label="Faster">+</button></div>`, this.canvas.after(this.box), this.button.addEventListener("click", () => {
			this.playing = !this.playing, e.still = !this.playing, e.keepLook(), this.tell(), this.look();
		});
		let [d, h, g] = this.paces;
		for (let [t, n] of [
			[d, () => i(e.pace, -1)],
			[h, () => 20],
			[g, () => i(e.pace, 1)]
		]) t.addEventListener("click", () => {
			e.pace = n(), e.keepLook(), this.tell(), e.say(`${a(e.pace)[0].toUpperCase()}${a(e.pace).slice(1)} on the map.`);
		});
		let _ = this.box.querySelector("details"), y = this.box.querySelector("form");
		_.addEventListener("toggle", () => {
			_.open && this.fill(y);
		}), _.addEventListener("keydown", (e) => {
			e.key === "Escape" && (_.open = !1, _.querySelector("summary").focus(), e.stopPropagation());
		}), y.addEventListener("submit", (e) => {
			e.preventDefault(), this.goTo(y) && (_.open = !1);
		}), document.addEventListener("visibilitychange", () => this.look()), new ResizeObserver(() => this.look()).observe(t), new IntersectionObserver((e) => {
			this.away = !e[e.length - 1].isIntersecting, this.look();
		}).observe(t), this.tell();
	}
	get button() {
		return this.box.querySelector(".clock__play");
	}
	get paces() {
		return [...this.box.querySelectorAll(".clock__pace button")];
	}
	tell() {
		let [e, t, n] = this.paces;
		t.textContent = a(this.app.pace), e.setAttribute("aria-disabled", String(this.app.pace === o[0])), n.setAttribute("aria-disabled", String(this.app.pace === o[o.length - 1])), this.button.textContent = this.playing ? "❚❚" : "▶", this.button.setAttribute("aria-label", this.playing ? "Stop everything that moves" : "Let everything move"), this.button.title = this.playing ? "Pause" : "Play";
	}
	fill(e) {
		let { year: t, month: n, date: r } = p(this.day), i = (t, n) => {
			e.elements.namedItem(t).value = String(n);
		};
		i("year", t), i("month", n), i("date", r);
	}
	goTo(e) {
		let t = (t) => Number(e.elements.namedItem(t).value), n = t("year"), r = t("month"), i = t("date");
		return !Number.isInteger(n) || n < 1 || n > 9999 ? (this.app.say("The year is a number from 1 to 9999."), !1) : !Number.isInteger(i) || i < 1 || i > m[r].days ? (this.app.say(`${m[r].name} has ${m[r].days} days.`), !1) : (this.day = l(n, r, i) + .5, this.app.say(`This is what moves on ${u(this.day)}`), this.look(), !0);
	}
	add(e) {
		return this.painters.add(e), this.look(), () => {
			this.painters.delete(e), this.look();
		};
	}
	open() {
		if (this.index || this.frame < 0) return;
		this.frame = -1;
		let e = async (e) => {
			let t = await fetch(`${this.app.base}/data/${e}`, { cache: "no-cache" });
			if (!t.ok) throw Error(`${e}: ${t.status}`);
			return t.json();
		};
		Promise.all([e("life/index.json"), e("paths.json").catch(() => ({ paths: [] }))]).then(([e, { paths: t }]) => {
			this.index = e, this.paths = t, this.frame = 0, this.draw();
		}, (e) => {
			console.error(e), this.app.say("What moves on the map could not be loaded. Check your connection and reload the page.");
		});
	}
	sheet(e) {
		let { types: t } = this.index, n = t[this.app.detail]?.[e] ?? t.pixel[e], r = this.sheets.get(n.file);
		if (r) return r.ready ? r : null;
		let i = new Image(), a = {
			...n,
			image: i,
			ready: !1
		};
		return i.onload = () => {
			a.ready = !0, this.playing || this.look();
		}, i.src = `${this.app.base}/data/${n.file}`, this.sheets.set(n.file, a), null;
	}
	draw() {
		let { app: t } = this;
		if (this.life = null, this.box.hidden = !!t.side && b(t).inside || !!t.guest && (!t.guest.clock || c.every((e) => t.hidden.has(e))), this.index) {
			let { atlas: r } = t, i = r.all("zones"), a = /* @__PURE__ */ new Map(), o = (e) => {
				let t = r.get(n("places", e));
				return t && Number.isFinite(t.x) && Number.isFinite(t.y) ? [Number(t.x), Number(t.y)] : null;
			}, c = r.all("places").map(([, e]) => e), l = r.all("circles").map(([, e]) => e), u = t.travel.winga_mail;
			this.life = new j({
				spot: o,
				sun: (e, t) => this.sun.risesAndSets(e, t),
				wayIn: (e, t) => h(r, e, t),
				circles: l,
				roads: [...t.world.routes, ...t.world.lanes],
				size: t.world.size,
				name: (e) => s(r, n("places", e)),
				mail: u && this.paths.length ? z({
					places: c,
					circles: l,
					unnamed: r.all("unnamed").map(([, e]) => e),
					lanes: t.world.lanes
				}, { winga_mail: u }, this.paths) : {
					posts: [],
					days: () => void 0,
					line: () => [],
					own: [],
					rests: []
				},
				cities: c.filter((e) => e.kind === "city").map((e) => String(e.id)),
				main: t.travel.fares?.main_roads ?? [],
				goods: (t) => {
					let n = o(t), r = a.get(t) ?? (n && i.find(([, t]) => e(t.shapes, n))?.[1].economy) ?? [];
					return a.set(t, r), this.index.goods.filter((e) => e.holders.some((e) => r.includes(e)));
				}
			});
		}
		this.look();
	}
	look() {
		let { hidden: e, side: t } = this.app, n = !(t && b(this.app).inside) && ([...Object.values(B), V].some((t) => !e.has(t)) || this.painters.size > 0);
		this.canvas.hidden = !n, this.index ? !n || document.hidden || this.away ? (cancelAnimationFrame(this.frame), this.frame = 0, this.last = 0) : this.frame ||= requestAnimationFrame((e) => this.run(e)) : n && this.open();
	}
	run(e) {
		this.frame = 0;
		let t = this.seen(), n = this.playing && this.last ? Math.min(.1, (e - this.last) / 1e3) : 0;
		this.last = this.playing ? e : 0, this.seconds += r(n, this.app.pace), this.strolls += n * 20 / this.app.pace, this.day += n / this.app.pace, this.paint(t), this.playing && this.look();
	}
	paint(e) {
		let { canvas: t, pen: n, app: r } = this, i = Math.min(devicePixelRatio || 1, 2), { clientWidth: a, clientHeight: o } = t;
		(t.width !== Math.round(a * i) || t.height !== Math.round(o * i)) && (t.width = Math.round(a * i), t.height = Math.round(o * i)), n.setTransform(i, 0, 0, i, 0, 0), n.clearRect(0, 0, a, o), n.imageSmoothingEnabled = !1, this.drawn = [], this.fires = [];
		let s = ([t, n]) => [(t - e.x0) * e.k, (n - e.y0) * e.k], c = (t) => {
			for (let r of this.painters) r.place === t && (n.save(), r.paint(n, e, this.day, s), n.restore());
		};
		c("under");
		let l = this.lying().filter(({ size: t }) => t[0] * e.k / 640 >= G);
		if (!r.hidden.has(V)) for (let t of l) this.town(t, e, s);
		if (r.view === "world") {
			let t = new Set(Object.keys(B).filter((e) => !r.hidden.has(B[e])));
			for (let n of this.life?.at(this.day, t) ?? []) this.mover(n, e, s, r.hidden.has(V) ? [] : l);
		}
		c("over"), c("last"), n.globalAlpha = 1;
		let d = u(this.day), f = this.box.querySelector("summary");
		f.textContent !== d && (f.textContent = d);
	}
	sprite(e, t, [n, r], i, a, o) {
		let s = this.sheet(e);
		if (!s) return !1;
		let { pen: c } = this, l = Math.min(devicePixelRatio || 1, 2), u = (e) => Math.round(e * l) / l, d = this.index.types.pixel[e], f = d.w * i, p = d.h * i;
		return c.save(), c.translate(u(n), u(r)), a && c.scale(-1, 1), c.drawImage(s.image, t % s.frames * s.w, 0, s.w, s.h, u(-f / 2), u(o ? -p : -p / 2), f, p), c.restore(), !0;
	}
	shadow([e, t], n, r) {
		let { pen: i } = this;
		i.globalAlpha = .28 * r, i.fillStyle = "#0b0918", i.beginPath(), i.ellipse(e, t, n, n * .36, 0, 0, 7), i.fill();
	}
	mover(e, t, n, r) {
		let { pen: i, canvas: a } = this, [o, s] = n(e.at), { k: c } = t;
		if (o < -90 || s < -180 || o > a.clientWidth + 90 || s > a.clientHeight + 180) return;
		let l = e.there;
		if (e.kind !== "flinga") for (let { at: t, size: n } of r) l *= J((Math.max(Math.abs(e.at[0] - t[0]) / n[0], Math.abs(e.at[1] - t[1]) / n[1]) * 2 - .75) * 4);
		if (l <= .02) return;
		let u = this.close ? 1 : J((c - H) / .19999999999999996), d = e.kind === "flinga";
		if (u < 1) {
			let e = (d ? 3.2 : 2) * (c < .35 ? .85 : 1);
			i.globalAlpha = l * (1 - u), i.fillStyle = "rgba(255, 255, 255, .6)", i.beginPath(), i.arc(o, s, e + 1, 0, 7), i.fill(), i.fillStyle = "#0a0a0f", i.beginPath(), i.arc(o, s, e, 0, 7), i.fill();
		}
		let f = 14, p = e.kind === "trader" && e.rests && !e.boat;
		if (p && this.fires.push({
			at: [o, s],
			reach: 7 + 9 * u * (c >= W ? 3 : c >= U ? 2 : 1)
		}), u > 0) {
			let t = c >= U, n = c >= W ? 2 : 1, r = e.kind === "trader" ? e.boat ? "boat" : "wagon" : e.kind, a = this.index.types.pixel[t ? r : `${r}-small`], m = e.to[0] < 0, h = this.seconds + (e.id.length * 7 + e.id.charCodeAt(e.id.length - 1)) * .37, g = e.rests ? 0 : Math.floor(h * (d ? 7 : e.kind === "winga" ? 11 : 6)), _ = e.kind === "trader" ? 0 : a.h * n * (d ? .95 : .7) * Math.max(.55, e.up);
			this.shadow([o, s], a.w * n * (e.kind === "trader" ? .42 : .24), l * u), i.globalAlpha = l * u, this.sprite(t ? r : `${r}-small`, g, [o, s - _], n, m, e.kind === "trader"), p && this.fire([o + (m ? -1 : 1) * (a.w * n / 2 + 3 * n), s], n * (t ? 1.6 : 1)), f = Math.max(f, a.w * n / 2), this.drawn.push({
				at: [o, s - _ - (e.kind === "trader" ? a.h * n / 2 : 0)],
				r: f,
				says: e.says
			});
		} else this.drawn.push({
			at: [o, s],
			r: f,
			says: e.says
		});
	}
	fire([e, t], n) {
		let { pen: r } = this, i = Math.floor(this.seconds * 6) % 2, a = (i, a, o, s, c) => {
			r.fillStyle = i, r.fillRect(Math.round(e + a * n), Math.round(t - o * n), Math.ceil(s * n), Math.ceil(c * n));
		};
		a("#733e39", -2, 1, 5, 1), a("#f77622", -1, 3 + i, 3, 2 + i), a("#fee761", 0, 2, 1, 1);
	}
	lamps(e) {
		let t = [...this.fires];
		for (let { id: n, at: r, size: i } of this.lying()) {
			let a = i[0] * e.k / 640, o = (r[0] - i[0] / 2 - e.x0) * e.k, s = (r[1] - i[1] / 2 - e.y0) * e.k, c = Math.min(1, Math.max(0, (a - K) / (q - K))), l = c > 0 ? this.groundOf(n)?.lamps : void 0;
			for (let e of Y(l ?? [], [o, s], a, this.canvas)) t.push({
				...e,
				strength: c
			});
			c < 1 && t.push({
				at: [o + i[0] * e.k / 2, s + i[1] * e.k / 2],
				reach: Math.max(5, i[1] * e.k * .55),
				strength: 1 - c
			});
		}
		return t;
	}
	groundOf(e) {
		this.townOf(e);
		let t = this.towns.get(e);
		return typeof t == "object" ? t.ground : null;
	}
	townOf(e) {
		let t = y.get(e), n = this.towns.get(e);
		return t && (typeof n != "object" || n.ground !== t) ? this.settle(e, t) : n ? typeof n == "object" ? n.town : null : (this.towns.set(e, "coming"), fetch(`${this.app.base}/data/details/ground/${e}.json`).then(async (e) => e.ok ? await e.json() : null).then((t) => {
			this.towns.get(e) === "coming" && (t ? this.settle(e, t) : this.towns.set(e, "none"), this.playing || this.look());
		}, () => {
			this.towns.set(e, "none");
		}), null);
	}
	settle(e, t) {
		let { year: r } = p(this.day), i = new R(e, t, (this.app.atlas.get(n(`layout:${e}/head`, e))?.people ?? []).reduce((e, t) => e && Math.abs((e.year ?? r) - r) <= Math.abs((t.year ?? r) - r) ? e : t, null)?.count ?? 0);
		return this.towns.set(e, {
			ground: t,
			town: i
		}), i;
	}
	town({ id: e, at: t, size: r }, i, a) {
		let o = r[0] * i.k, c = r[1] * i.k, [l, u] = a([t[0] - r[0] / 2, t[1] - r[1] / 2]), { clientWidth: d, clientHeight: f } = this.canvas;
		if (l > d || u > f || l + o < 0 || u + c < 0) return;
		let p = o / 640, m = J((p - G) / .2), h = s(this.app.atlas, n(`layout:${e}/head`, e));
		for (let n of this.townOf(e)?.at(this.strolls, this.hour(t, e)) ?? []) this.stroller(n, [l + n.at[0] * p, u + n.at[1] * p], p, m, h);
	}
	hour(e, n) {
		let { app: r, day: i, sun: a } = this, o = r.view === "world" ? e : t(r.atlas, n) ?? [r.world.size[0] / 2, r.world.size[1] / 2];
		return {
			day: i,
			sun: a.risesAndSets(i, o) ?? [.25, .75],
			dark: _(a.seen(a.sun(i), o).height)
		};
	}
	stroller(e, [t, n], r, i, a) {
		let { pen: o } = this, s = e.there * i, c = e.look === "people", l = c ? "people" : `${e.look}-small`, u = this.index.types.pixel[l];
		if (c && r < 1.1) {
			o.globalAlpha = s, o.fillStyle = "#0a0a0f", o.fillRect(t - 1, n - 2, 2, 3);
			return;
		}
		let d = c ? Math.max(r, 1.7) : r, f = e.high * r, p = c ? e.who * 2 + (e.moves ? Math.floor(this.seconds * 5 + e.who) % 2 : 0) : e.moves ? Math.floor(this.seconds * (e.high ? 11 : 6)) : 0, m = e.high > 0;
		this.shadow([t, n], u.w * d / (m ? 5 : 2.4), s), o.globalAlpha = s, this.sprite(l, p, [t, n - f], d, e.left, !m);
		let h = {
			people: `Somebody in the streets of ${a}.`,
			wagon: `A trader in ${a}, with a wagon and an Egua.`,
			boat: `A trader's boat in ${a}.`,
			winga: `A Winga with mail, at the embassy of ${a}.`,
			guard: `A guard of Forway on a Big Winga, watching over the embassy of ${a}.`
		}[e.look];
		this.drawn.push({
			at: [t, n - f - (m ? 0 : u.h * d / 2)],
			r: Math.max(9, u.w * d / 2),
			says: () => h
		});
	}
	press([e, t]) {
		let n = null, r = 1;
		for (let i of this.drawn) {
			let a = Math.hypot(i.at[0] - e, i.at[1] - t) / i.r;
			a < r && (r = a, n = i);
		}
		return n && this.app.say(n.says()), !!n;
	}
};
export { X as LifeLayer, Y as lampsAt };
