import { i as e, o as t } from "./canvas-Vuiac7X3.js";
import { n, t as r } from "./loading-u0N_SVot.js";
import { C as i, E as a, I as o, d as s, f as c, p as l, u, w as d, x as f } from "./words-BPOQKKI2.js";
import { a as p, i as m, n as h, o as g, r as _, t as v } from "./clock-CumEJLiV.js";
import { i as y } from "./gates-CfDjh9Ci.js";
import { n as b, r as x } from "./sun-Bjnsyu38.js";
import { t as S } from "./grounds-BgoogEIp.js";
import { i as C, n as w } from "./place-weather-CW3hijQ_.js";
import { t as T } from "./scene-DiO_Ilxi.js";
// src/atlas/boats.ts
function E(e, t) {
	let n = new Map(t.flatMap((e) => e.line ? [[e.id, e]] : [])), r = (t) => {
		let n = o(typeof t == "number" ? "circles" : "places", t), [r, i] = [e.get(n), e.base.get(n)];
		return r?.x === i?.x && r?.y === i?.y;
	};
	return (e, t) => {
		let i = n.get(`${e}~${t}`), a = i ? void 0 : n.get(`${t}~${e}`);
		if (!(i ?? a) || !r(e) || !r(t)) return null;
		if (i) return {
			line: i.line,
			dry: i.dry ?? []
		};
		let { line: o, dry: s = [] } = a;
		return {
			line: o.slice().reverse(),
			dry: s.map((e) => o.length - e).reverse()
		};
	};
}
function D(e) {
	let t = new Set(e.flatMap((e) => e.on === "land" ? [e.id] : []));
	return (e, n) => t.has(`${e}~${n}`);
}
var O = {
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
				id: "winga-tower",
				says: "They fly right to the Sunpathing Tower, inn, lighthouse or village where they rest, and not to the road circle beside it.",
				basis: "ruled",
				source: "Deovandski, 2026-12-30: \"actually have that go into the towers where the wynga themselves goes there\""
			},
			{
				id: "winga-relay",
				says: "Letters fly on through the night. At every rest stop and embassy on the way, the people there hand them to a fresh Winga. The day they land stays the same.",
				basis: "ruled",
				source: "World Lore Q&A › Travel, T22"
			},
			{
				id: "winga-storms",
				says: "Each storm or snowfall on the way costs a letter a day. The Winga waits for it to pass, at the last stop before it, or it leaves a day later.",
				basis: "ruled",
				source: "World Lore Q&A › Travel, Q21 and Q22"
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
				id: "trader-tower",
				says: "In the desert they sleep in the Sunpathing Tower beside the road circle, and the road goes right to it.",
				basis: "ruled",
				source: "Deovandski, 2026-12-30: \"it would make more sense to actually have that go into the towers\""
			},
			{
				id: "trader-inn",
				says: "Where a road inn stands beside the circle, they sleep in it.",
				basis: "proposed"
			},
			{
				id: "trader-water",
				says: "A boat stays on the water. Where the map has no water between two circles of a waterway, they go by wagon.",
				basis: "proposed"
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
}, k = /* @__PURE__ */ new Set([
	"deep blue",
	"teal",
	"deep green"
]), A = (e) => `day ${e.toLocaleString("en")}`, j = (e) => {
	let t = Math.min(1, Math.max(0, e));
	return t * t * (3 - 2 * t);
}, M = (e, t) => {
	let n = Math.hypot(t[0] - e[0], t[1] - e[1]) || 1;
	return [(t[0] - e[0]) / n, (t[1] - e[1]) / n];
}, N = (e, t) => {
	let { when: n, far: r } = e, i = 1, a = 0;
	for (; i < n.length - 1 && n[i] <= t;) r[i] === r[i - 1] && a++, i++;
	let o = r[i] === r[i - 1], s = Math.min(1, Math.max(0, (t - n[i - 1]) / (n[i] - n[i - 1] || 1))), c = 1;
	return o ? c = 0 : (i > 1 && (c = Math.min(c, (t - n[i - 1]) / P)), i < n.length - 1 && (c = Math.min(c, (n[i] - t) / P))), {
		far: r[i - 1] + (r[i] - r[i - 1]) * s,
		rests: o,
		up: j(c),
		stops: a,
		waits: o ? n[i] - n[i - 1] : 0
	};
}, P = .03, ee = (e) => `${e}${e % 100 > 10 && e % 100 < 14 ? "th" : [
	"th",
	"st",
	"nd",
	"rd"
][e % 10] ?? "th"}`, F = (e) => {
	let t = [0];
	for (let n = 1; n < e.length; n++) t.push(t[n - 1] + Math.hypot(e[n][0] - e[n - 1][0], e[n][1] - e[n - 1][1]));
	return t;
}, I = (e, t, n) => {
	let r = 1;
	for (; r < t.length - 1 && t[r] <= n;) r++;
	let [i, a] = [e[r - 1], e[r]], o = (n - t[r - 1]) / (t[r] - t[r - 1] || 1);
	return {
		i: r,
		spot: [i[0] + (a[0] - i[0]) * o, i[1] + (a[1] - i[1]) * o]
	};
}, L = class {
	ways = [];
	posts = [];
	today = null;
	times = /* @__PURE__ */ new Map();
	places;
	constructor(e) {
		this.places = e;
		let t = new Map(e.circles.map((e) => [Number(e.id), e])), { trader: n, winga: r } = O, i = (t, n) => e.main.some(([e, r]) => e === t && r === n || e === n && r === t);
		for (let [r, a] of e.roads.entries()) {
			let o = a.ids.filter((e) => t.has(e)), s = e.spot(a.from), c = e.spot(a.to);
			if (!s || !c || !o.length) continue;
			let l = o.map((e) => [Number(t.get(e).x), Number(t.get(e).y)]), u = o.map((e) => k.has(String(t.get(e).look))), d = [a.from, a.to].includes("cruro") ? n.cruro : i(a.from, a.to) ? n.main : n.other, f = [], p = [], m = (e, t) => {
				let n = f[f.length - 1];
				n && n[0] === e[0] && n[1] === e[1] || (f.push(e), p.push(t));
			}, h = (t, n, r) => {
				let i = e.wayIn?.(t, o[r]), a = (i ? !i.land : u[r]) && !e.onLand?.(t, o[r]), s = e.boats?.(t, o[r]), c = i?.points.slice().reverse() ?? [n];
				if (!s) return {
					corners: [...c, l[r]],
					by: [...c.map(() => a), a]
				};
				let d = s.line.map((e, t) => a && !s.dry.includes(t));
				if (!i) return {
					corners: s.line,
					by: d
				};
				let f = a ? c.slice(0, 1) : c;
				return {
					corners: [...f, ...s.line],
					by: [...f.map(() => a), ...d]
				};
			}, g = o.length - 1, _ = h(a.from, s, 0), v = h(a.to, c, g), y = [], b = /* @__PURE__ */ new Map(), x = e.mail.resting?.(o, ["tower", "inn"]);
			_.corners.slice(0, -1).forEach((e, t) => m(e, _.by[t])), o.forEach((t, n) => {
				let r = n ? e.boats?.(o[n - 1], t) : null, i = u[n] ? void 0 : x?.get(n);
				r && r.line.slice(1, -1).forEach((e, t) => m(e, !r.dry.includes(t + 1)));
				let a = n ? r?.line.at(-1) ?? l[n] : _.corners[_.corners.length - 1], s = n ? (u[n] || u[n - 1]) && !r?.dry.includes(r.line.length - 1) : _.by[_.by.length - 1];
				m(i ? e.mail.spot(i) : a, s), y.push(f.length - 1), i && b.set(f.length - 1, i.id);
			}), v.corners.slice(0, -1).reverse().forEach((e, t, n) => m(e, v.by[n.length - t]));
			let S = f.length - 1, C = p.slice(1), w = y.filter((e, t) => u[t] && (C[e - 1] || C[e])), T = (e) => S - e, E = (t, i, a) => {
				n.never_to.includes(i) || n.never_to.includes(t) || this.ways.push({
					id: `trader ${r} ${t} ${i}`,
					from: t,
					to: i,
					days: o.length,
					chance: d,
					...a,
					far: F(a.line),
					goods: e.goods(t).filter((e) => !n.leaves_out.includes(e.id)).map((e) => e.name)
				});
			};
			E(a.from, a.to, {
				line: f,
				boat: C,
				camps: y,
				afloat: w,
				roofs: b
			}), E(a.to, a.from, {
				line: f.slice().reverse(),
				boat: C.slice().reverse(),
				camps: y.map(T).reverse(),
				afloat: w.map(T),
				roofs: new Map([...b].map(([e, t]) => [T(e), t]))
			});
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
				far: F(a),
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
				far: F(s),
				rests: o(s),
				carries: a
			});
		}
	}
	trips(t) {
		if (this.today?.whole === t) return this.today;
		let n = /* @__PURE__ */ new Map(), r = (r, i, a) => r.flatMap((r) => {
			let o = [];
			for (let s = t - r.days * i - 1; s <= t; s++) {
				let t = `${r.id} ${s}`, i = e(t);
				if (i() >= r.chance) continue;
				let c = i(), l = this.times.get(t) ?? a(r, s, c);
				n.set(t, l), o.push({
					way: r,
					day: s,
					sent: s + l.when[0] % 1,
					left: l.when[0],
					load: i(),
					...l
				});
			}
			return o;
		});
		return this.today = {
			whole: t,
			traders: r(this.ways, 1, (e, t, n) => this.traderTimes(e, t, n)),
			wingas: r(this.posts, this.places.held ? 2 : 1, (e, t, n) => this.wingaTimes(e, t, n))
		}, this.times = n, this.today;
	}
	light(e, t) {
		return this.places.sun?.(e, t) ?? [.25, .75];
	}
	traderTimes({ line: e, far: t, camps: n }, r, i) {
		let { leaves: a } = O.trader, o = [r + this.light(r, e[0])[0] + a[0] + i * (a[1] - a[0])], s = [0];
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
	wingaTimes({ from: e, to: t, far: n, rests: r, days: i }, a, o) {
		let { leaves: s, swap: c } = O.winga, l = a + s[0] + o * (s[1] - s[0]), u = n[n.length - 1], d = u / (i - r.length * c), f = (this.places.held?.(e, t, a) ?? []).map((e) => r.findLastIndex((t) => n[t] <= u * e / i)), p = (e) => f.filter((t) => t === e).length, m = p(-1), h = [l + m], g = [0];
		return r.forEach((e, t) => {
			let r = l + m + n[e] / d + t * c;
			m += p(t), h.push(r, r + c + p(t)), g.push(n[e], n[e]);
		}), {
			when: [...h, l + m + i],
			far: [...g, u]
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
			let { far: i, rests: a, stops: o } = N(r, e), { i: s, spot: c } = I(n.line, n.far, i), l = a ? n.afloat.includes(s - 1) : n.boat[s - 1], u = n.goods[Math.floor(r.load * n.goods.length)], d = a ? n.roofs.get(s - 1) : void 0, f = d ? `, at ${t(d)} for the night` : a ? l ? ", asleep in a bunk" : ", at a campfire for the night" : l ? ", by boat" : "";
			yield {
				id: `${n.id} ${r.day}`,
				kind: "trader",
				at: c,
				to: M(n.line[s - 1], n.line[s]),
				boat: l,
				rests: a,
				roof: !!d,
				up: 1,
				there: 1,
				says: () => `A trader ${u ? `carrying ${u} ` : ""}from ${t(n.from)} to ${t(n.to)}${f}: ${o < n.days ? `${A(o + 1)} of ${n.days}` : "the last stretch"}.`
			};
		}
	}
	*wingas(e) {
		let { name: t } = this.places;
		for (let { way: n, ...r } of this.trips(Math.floor(e)).wingas) {
			let i = r.when[r.when.length - 1];
			if (e < r.left || e >= i) continue;
			let { aside: a, turns: o } = O.winga, s = n.far[n.far.length - 1], { far: c, rests: l, up: u, stops: d, waits: f } = N(r, e), p = r.far.slice(1, -1), m = (e) => {
				let t = Math.min(o, e, s - e, ...p.map((t) => Math.abs(t - e)));
				if (t <= 0) return I(n.line, n.far, e).spot;
				let [r, i, c] = [
					e - t,
					e,
					e + t
				].map((e) => I(n.line, n.far, e).spot), l = a * Math.min(1, t / o) / (2 * t);
				return [(r[0] + 2 * i[0] + c[0]) / 4 - (c[1] - r[1]) * l, (r[1] + 2 * i[1] + c[1]) / 4 + (c[0] - r[0]) * l];
			};
			yield {
				id: `winga ${n.from} ${n.to} ${r.day}`,
				kind: "winga",
				at: m(c),
				to: M(m(c), m(Math.min(s, c + 2))),
				boat: !1,
				rests: l,
				up: u,
				there: j(Math.min(e - r.left, i - e) * 12),
				says: () => `A Winga with ${n.carries ?? "mail"} from ${t(n.from)} to ${t(n.to)}${f >= 1 ? ", waiting for a storm to pass" : l ? ", at a stop where a fresh one takes over" : d ? `, the ${ee(d + 1)} to carry it` : ""}: ${A(Math.floor(e - r.sent) + 1)} of ${Math.round(i - r.sent)}.`
			};
			for (let i = 1; i < r.when.length - 1; i += 2) {
				let a = e - r.when[i + 1];
				if (a < 0 || a >= O.winga.stays) continue;
				let o = m(r.far[i]);
				yield {
					id: `winga ${n.from} ${n.to} ${r.day} rests ${i}`,
					kind: "winga",
					at: o,
					to: M(m(r.far[i] - 2), o),
					boat: !1,
					rests: !0,
					up: 0,
					there: j((O.winga.stays - a) * 12),
					says: () => `A Winga at rest. Another one took its letters, and flew on to ${t(n.to)}.`
				};
			}
		}
	}
	spotOf(t, n) {
		let r = e(`flinga ${t} ${n}`), { cities: i, spot: a, size: o } = this.places, s = r(), c = i[Math.floor(r() * i.length)], l = a("hifuna");
		return s < O.flinga.stays && c && a(c) ? {
			at: a(c),
			stays: c
		} : s > 1 - O.flinga.from_hifuna && l ? {
			at: l,
			stays: null
		} : {
			at: [o[0] * (.04 + .92 * r()), o[1] * (.05 + .9 * r())],
			stays: null
		};
	}
	flight(e, t) {
		let { leg: n, stay_days: r, circle: i } = O.flinga, a = t / n + e / O.flinga.count, o = Math.floor(a), s = this.spotOf(e, o), c = s.stays ? r / n : 0, l = a - o, u = l < c ? 0 : (l - c) / (1 - c), [d, f, p, m] = [
			this.spotOf(e, o - 1).at,
			s.at,
			this.spotOf(e, o + 1).at,
			this.spotOf(e, o + 2).at
		], h = this.spotOf(e, o + 1).stays, g = s.stays && h ? j(u) : s.stays ? u * u * (2 - u) : h ? u + u * u - u * u * u : u, _ = (e) => {
			let t = s.stays ? 0 : (p[e] - d[e]) / 2, n = h ? 0 : (m[e] - f[e]) / 2, r = g * g, i = r * g;
			return (2 * i - 3 * r + 1) * f[e] + (i - 2 * r + g) * t + (3 * r - 2 * i) * p[e] + (i - r) * n;
		}, v = s.stays ? l < c ? 1 : 1 - j(u * 3) : 0, y = h ? j((u - .67) * 3) : 0, b = i * Math.max(v, y), x = t * 2 * Math.PI / .9 + e;
		return {
			at: [_(0) + Math.cos(x) * b, _(1) + Math.sin(x) * b * .6],
			stays: v === 1 ? s.stays : null
		};
	}
	inSky(e) {
		let { year: t, of: n } = _(e), { fades: r, winters: i } = O.flinga, a = h - v[3].days, o = n + e % 1;
		return i.includes(t) ? o < r && !i.includes(t - 1) ? j(o / r) : 1 : o >= a ? 1 - j((o - a) / r) : o < r && !i.includes(t - 1) ? j(o / r) : 1;
	}
	*flingas(e) {
		let t = this.inSky(e);
		if (!(t <= 0)) for (let n = 0; n < O.flinga.count; n++) {
			let { at: r, stays: i } = this.flight(n, e), a = this.flight(n, e + .01).at;
			yield {
				id: `flinga ${n}`,
				kind: "flinga",
				at: r,
				to: M(r, a),
				boat: !1,
				rests: !1,
				up: 1,
				there: t,
				says: () => i ? `A Flinga, flying over ${this.places.name(i)} for days.` : "A Flinga. Nobody knows where it is going."
			};
		}
	}
}, R = 4, z = 160, B = 100, V = {
	s: 1,
	p: 1,
	f: 2.5,
	o: 4
}, H = { w: 1 }, U = (e) => [e % z * R + R / 2, Math.floor(e / z) * R + R / 2], W = class {
	cells;
	streets = [];
	walkers = [];
	gates = [];
	ground;
	roll;
	constructor(t, n, r) {
		this.ground = n, this.roll = e(`town ${t}`), this.cells = n.walk.map((e) => e.replace(/(\d+)(\D)/g, (e, t, n) => n.repeat(Number(t)))).join("");
		for (let e = 0; e < this.cells.length; e++) this.cells[e] === "s" && this.streets.push(e);
		if (!this.streets.length) for (let e = 0; e < this.cells.length; e++) (this.cells[e] === "f" || this.cells[e] === "p") && this.streets.push(e);
		if (!this.streets.length) return;
		let [i, a] = O.town.walkers, o = Math.round(Math.min(a, Math.max(i, r / O.town.a_walker_per)));
		for (let n = 0; n < o; n++) this.walkers.push(this.somebody("people", e(`${t} ${n}`), this.street(this.roll)));
		for (let { kind: e, at: t } of n.exits) {
			let n = e === "boat", r = this.near(t, n ? H : V);
			r !== null && this.gates.push({
				cell: r,
				boat: n
			});
		}
		this.gates.slice(0, 8).forEach((n, r) => {
			r % 2 == 0 && this.walkers.push(this.somebody(n.boat ? "boat" : "wagon", e(`${t} trader ${r}`), n.cell));
		});
	}
	somebody(e, t, n) {
		let r = e === "people", i = U(n);
		return {
			look: e,
			who: Math.floor(t() * 6),
			pace: O.town.speed * (r ? .7 + t() * .6 : 1.15),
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
		let r = null, i = 64, a = Math.floor(e / R), o = Math.floor(t / R);
		for (let e = Math.max(0, o - 8); e <= Math.min(99, o + 8); e++) for (let t = Math.max(0, a - 8); t <= Math.min(159, a + 8); t++) {
			let s = (t - a) ** 2 + (e - o) ** 2;
			s < i && this.cells[e * z + t] in n && (i = s, r = e * z + t);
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
			let c = s % z, l = Math.floor(s / z);
			for (let t = -1; t <= 1; t++) for (let o = -1; o <= 1; o++) {
				let u = c + o, d = l + t, f = d * z + u, p = n[this.cells[f]];
				if (!o && !t || u < 0 || d < 0 || u >= z || d >= B || !p || o && t && (!n[this.cells[l * z + u]] || !n[this.cells[d * z + c]])) continue;
				let m = r[s] + p * (o && t ? 1.414 : 1);
				m < r[f] && (r[f] = m, i[f] = s, (a[Math.max(e, Math.floor(m * 2))] ??= []).push(f));
			}
		}
		return null;
	}
	next(e, t, n) {
		let r = e.look === "people", i = e.look === "boat", a = i ? H : V, o, s = r ? 1 + e.roll() * 7 : 8 + e.roll() * 10;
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
				let n = this.street(e.roll), r = (t) => Math.hypot(t % z - e.cell % z, Math.floor(t / z) - Math.floor(e.cell / z));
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
			let [r, i] = U(t);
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
		return Math.abs(e % z - z / 2 - (t - 2.5) * 8) + Math.abs(Math.floor(e / z) - B / 2);
	}
	moored(e) {
		return [
			e - 1,
			e + 1,
			e - z,
			e + z
		].some((e) => "ps".includes(this.cells[e] ?? "x"));
	}
	at(e, t = {
		day: e / 60,
		sun: [.25, .75],
		dark: 0
	}) {
		let n = [], r = this.walkers.reduce((t, n) => e >= n.end && n.end < (t?.end ?? 1e400) ? n : t, null);
		r && this.next(r, e, t.dark);
		let i = this.walkers.filter((e) => e.look === "people").length * (1 - O.town.home_at_night * t.dark);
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
	wingas(t, { day: n }) {
		let r = this.ground.embassy, { winga_takes: i, wingas: a } = O.town, [o, s] = O.winga.leaves, c = [];
		if (!r) return c;
		for (let t of [Math.floor(n) - 1, Math.floor(n)]) {
			let l = e(`mail ${t}`), u = [];
			for (let e of [!0, !1]) for (let n = Math.floor(a[0] + l() * (a[1] - a[0] + 1)); n > 0; n--) u.push({
				start: t + o + l() * (s - o) - (e ? i : 0),
				comes: e
			});
			if (l() < .5) {
				let e = t + l();
				u.push({
					start: e,
					comes: !0
				}, {
					start: e + i + O.winga.swap,
					comes: !1
				});
			}
			for (let { start: e, comes: t } of u) {
				let a = (n - e) / i, o = l() * 2 * Math.PI;
				if (a < 0 || a > 1) continue;
				let s = t ? 1 - a : a, u = 420 * s * s, d = Math.cos(o) < 0;
				c.push({
					look: "winga",
					who: 0,
					at: [r[0] + Math.cos(o) * u, r[1] + Math.sin(o) * u * .7],
					left: t ? !d : d,
					moves: !0,
					high: 60 * Math.min(1, s * 2.2),
					there: Math.min(1, (1 - s) * 4, s * 14)
				});
			}
		}
		let l = t * .45;
		return c.push({
			look: "guard",
			who: 0,
			at: [r[0] + Math.cos(l) * 46, r[1] + Math.sin(l) * 24],
			left: Math.sin(l) > 0,
			moves: !0,
			high: 48,
			there: 1
		}), c;
	}
}, G = 8, te = (e, t, n) => (r, i) => e.held_by.includes(t.at(r, G, i[0], i[1], n(i)).kind);
function ne(e, t, n, r) {
	let { circles_per_day: i, storm_days: a } = t, o = [];
	for (let t = 0; t * i < e.length; t++) e.slice(t * i, (t + 1) * i).some((e) => r(n + t + o.length, e)) && o.push(...Array(a).fill(t));
	return o;
}
function re(e, t, n) {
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
		for (let t = 1; t < n.length; t++) d(c, n[t - 1], n[t]), e.on === "air" && l.add(o(n[t - 1], n[t]));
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
	}, x = (e, t) => b(e, t).flatMap((e) => u.has(e) ? [a.get(e)] : []), S = (e) => e.x === void 0 || e.y === void 0 ? a.get(e.kind === "winga-rest" ? e.by[0] : e.id) : [e.x, e.y], C = (e, t) => {
		let n = /* @__PURE__ */ new Map(), i = (t, n) => {
			let [[r, i], [o, s]] = [S(t), a.get(e[n])];
			return (t.kind === "tower" ? 0 : 1e4) + Math.hypot(r - o, i - s);
		};
		for (let o of r.rest_stops) {
			if (!S(o) || t && !t.includes(o.kind)) continue;
			let r = -1;
			e.forEach((e, t) => {
				o.by.includes(e) && a.has(e) && (r < 0 || i(o, t) < i(o, r)) && (r = t);
			});
			let s = n.get(r);
			r >= 0 && (!s || i(o, r) < i(s, r)) && n.set(r, o);
		}
		return n;
	}, w = (e, t) => {
		let n = b(e, t).filter((e) => !(e in p)), r = C(n);
		return n.map((e, t) => {
			let i = t && t < n.length - 1 ? r.get(t) : void 0;
			return {
				stop: e,
				at: i ? S(i) : a.get(e)
			};
		});
	}, T = (e, t) => w(e, t).map((e) => e.at), E = [.../* @__PURE__ */ new Set(["forway", ...e.places.flatMap((e) => e.id.endsWith("-embassy") && e.in ? [e.in] : [])])].sort(), D = [...E, ...Object.keys(p)].sort(), O = (e) => {
		let t = v(e);
		if (D.includes(t) || !i.has(t)) return D.find((e) => e === t);
		let n = _(t, s);
		return E.filter((e) => n.has(e)).sort((e, r) => n.get(e).circles - n.get(r).circles || m(t, e) - m(t, r))[0];
	}, k = (e) => Math.max(r.min_days, Math.ceil(e / r.circles_per_day)), A = (e, t) => {
		if (![e, t].every((e) => D.includes(v(e)))) return;
		if (v(e) === v(t)) return r.same_town_days;
		let n = y(e, t);
		return n === void 0 ? void 0 : k(n);
	}, j = (r.own_lines ?? []).flatMap((e) => {
		let t = y(e.from, e.to);
		return t === void 0 ? [] : [{
			...e,
			circles: t,
			days: k(t)
		}];
	});
	return {
		towns: [...s.keys()].filter((e) => typeof e == "string" && i.has(e)).sort(),
		embassies: E,
		posts: D,
		nearest: O,
		circles: y,
		way: b,
		flies: (e) => c.has(e),
		line: T,
		net: () => {
			let e = /* @__PURE__ */ new Map(), t = D.flatMap((e, t) => D.slice(t + 1).map((t) => [e, t]));
			for (let [n, r] of [...t, ...j.map((e) => [e.from, e.to])]) w(n, r).forEach((t, n, r) => {
				if (!n) return;
				let i = r[n - 1];
				e.set(o(i.at, t.at), {
					from: i.at,
					to: t.at,
					air: l.has(o(i.stop, t.stop))
				});
			});
			return [...e.values()];
		},
		own: j,
		stops: x,
		held: (e, t, n, i) => ne(x(e, t), r, n, i),
		resting: C,
		rests: [...r.rest_stops.map(S), ...D.flatMap((e) => a.has(e) ? [a.get(e)] : [])].filter(Boolean),
		spot: S,
		days: A,
		answer: (e, t) => {
			let n = A(e, t);
			return n === void 0 ? n : 2 * n || r.same_town_answer_days;
		}
	};
}
// src/scripts/atlas/life.ts
var K = {
	flinga: "flingas",
	winga: "wingas",
	trader: "traders"
}, q = "people", ie = .8, J = 1.7, Y = 5.5, X = .75, [Z, ae] = [.22, .45], Q = (e, t = 0, n = 1) => Math.min(n, Math.max(t, e)), $ = (e, [t, n], r, i) => {
	let a = r * Q(24 * Math.sqrt(45 / e.length), 8, 24);
	return e.flatMap(([e, o]) => {
		let s = [t + e * r, n + o * r];
		return s[0] > -a && s[1] > -a && s[0] < i.clientWidth + a && s[1] < i.clientHeight + a ? [{
			at: s,
			reach: a
		}] : [];
	});
}, oe = class {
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
	sun;
	fires = [];
	drawn = [];
	constructor(e, t, n, r, i = !1) {
		this.app = e, this.close = i, this.seen = n, this.lying = r, this.sun = x(e.world);
		let { month: a, date: o, time: s } = _(g(/* @__PURE__ */ new Date()));
		this.day = e.guest?.day ?? p(1039, a, o) + s, this.playing = !e.still && e.guest?.clock !== !1 && !matchMedia("(prefers-reduced-motion: reduce)").matches, this.canvas = document.createElement("canvas"), this.canvas.className = "atlas__life", this.canvas.setAttribute("aria-hidden", "true"), t.after(this.canvas), this.pen = this.canvas.getContext("2d"), this.box = document.createElement("div"), this.box.className = "atlas__clock", this.box.innerHTML = `<button type="button" class="clock__play"></button><details><summary title="Choose another date"></summary><form>
      <label class="field"><span>Day</span><input name="date" inputmode="numeric" maxlength="3" autocomplete="off"></label>
      <label class="field"><span>Month</span><select name="month">${v.map((e, t) => `<option value="${t}">${e.name}, ${e.season.toLowerCase()}</option>`).join("")}</select></label>
      <label class="field"><span>Year, A.G.</span><input name="year" inputmode="numeric" maxlength="4" autocomplete="off"></label>
      <button class="main">Go to this date</button></form></details>
      <div class="clock__pace" dir="ltr" role="group" aria-label="How fast the days go by" style="--usual: ${u.indexOf(60) / (u.length - 1)}">
        <span>Slow</span><button type="button" title="Back to ${l(60)}"></button><span>Fast</span>
        <small>${c(u[0])}</small><input type="range" min="0" max="${u.length - 1}" step="1" aria-label="Speed, from slow to fast"><small>${c(u[u.length - 1])}</small></div>`, this.canvas.after(this.box), this.button.addEventListener("click", () => {
			this.playing = !this.playing, e.still = !this.playing, e.keepLook(), this.tell(), this.look();
		});
		let d = (t) => {
			e.pace = t, e.keepLook(), this.tell();
		};
		this.speed.addEventListener("input", () => d(u[Number(this.speed.value)])), this.reading.addEventListener("click", () => d(60));
		let f = this.box.querySelector("details"), m = this.box.querySelector("form");
		f.addEventListener("toggle", () => {
			f.open && this.fill(m);
		}), f.addEventListener("keydown", (e) => {
			e.key === "Escape" && (f.open = !1, f.querySelector("summary").focus(), e.stopPropagation());
		}), m.addEventListener("submit", (e) => {
			e.preventDefault(), this.goTo(m) && (f.open = !1);
		}), document.addEventListener("visibilitychange", () => this.look()), new ResizeObserver(() => this.look()).observe(t), new IntersectionObserver((e) => {
			this.away = !e[e.length - 1].isIntersecting, this.look();
		}).observe(t), this.tell();
	}
	pause() {
		this.playing && (this.playing = !1, this.tell(), this.look());
	}
	get button() {
		return this.box.querySelector(".clock__play");
	}
	get speed() {
		return this.box.querySelector(".clock__pace input");
	}
	get reading() {
		return this.box.querySelector(".clock__pace button");
	}
	tell() {
		this.reading.textContent = l(this.app.pace), this.speed.value = String(u.indexOf(this.app.pace)), this.speed.setAttribute("aria-valuetext", l(this.app.pace)), this.button.textContent = this.playing ? "❚❚" : "▶", this.button.setAttribute("aria-label", this.playing ? "Stop everything that moves" : "Let everything move"), this.button.title = this.playing ? "Pause" : "Play";
	}
	fill(e) {
		let { year: t, month: n, date: r } = _(this.day), i = (t, n) => {
			e.elements.namedItem(t).value = String(n);
		};
		i("year", t), i("month", n), i("date", r);
	}
	goTo(e) {
		let t = (t) => Number(e.elements.namedItem(t).value), n = t("year"), r = t("month"), i = t("date");
		return !Number.isInteger(n) || n < 1 || n > 9999 ? (this.app.say("The year is a number from 1 to 9999."), !1) : !Number.isInteger(i) || i < 1 || i > v[r].days ? (this.app.say(`${v[r].name} has ${v[r].days} days.`), !1) : (this.day = p(n, r, i) + .5, this.app.say(`This is what moves on ${m(this.day)}`), this.look(), !0);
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
		r("what moves", Promise.all([e("life/index.json"), e("paths.json").catch(() => ({ paths: [] }))])).then(([e, { paths: t }]) => {
			this.index = e, this.paths = t, this.frame = 0, this.draw();
		}, (e) => {
			console.error(e), this.app.say("What moves on the map could not be loaded. Check your connection and reload the page.");
		});
	}
	sheet(e) {
		let { types: t } = this.index, r = t[this.app.detail]?.[e] ?? t.pixel[e], i = this.sheets.get(r.file);
		if (i) return i.ready ? i : null;
		let a = new Image(), o = {
			...r,
			image: a,
			ready: !1
		};
		return a.onload = () => {
			o.ready = !0, this.playing || this.look();
		}, n("what moves", `${this.app.base}/data/${r.file}`), a.src = `${this.app.base}/data/${r.file}`, this.sheets.set(r.file, o), null;
	}
	draw() {
		let { app: e } = this;
		if (this.life = null, this.box.hidden = !!e.side && T(e).inside || !!e.guest && (!e.guest.clock || f.every((t) => e.hidden.has(t))), this.index) {
			let { atlas: t } = e, n = t.all("zones"), r = /* @__PURE__ */ new Map(), a = (e) => {
				let n = t.get(o("places", e));
				return n && Number.isFinite(n.x) && Number.isFinite(n.y) ? [Number(n.x), Number(n.y)] : null;
			}, s = t.all("places").map(([, e]) => e), c = t.all("circles").map(([, e]) => e), l = e.travel.winga_mail, u = l && this.paths.length ? re({
				places: s,
				circles: c,
				unnamed: t.all("unnamed").map(([, e]) => e),
				lanes: e.world.lanes
			}, { winga_mail: l }, this.paths) : null, f = l && te(l, w, C(e));
			this.life = new L({
				spot: a,
				sun: (e, t) => this.sun.risesAndSets(e, t),
				wayIn: (e, n) => y(t, e, n),
				boats: E(t, this.paths),
				onLand: D(this.paths),
				circles: c,
				roads: [...e.world.routes, ...e.world.lanes],
				size: e.world.size,
				name: (e) => d(t, o("places", e)),
				mail: u ?? {
					posts: [],
					days: () => void 0,
					line: () => [],
					own: [],
					rests: []
				},
				held: u && f ? (e, t, n) => u.held(e, t, n, f) : void 0,
				cities: s.filter((e) => e.kind === "city").map((e) => String(e.id)),
				main: e.travel.fares?.main_roads ?? [],
				goods: (e) => {
					let t = a(e), o = r.get(e) ?? (t && n.find(([, e]) => i(e.shapes, t))?.[1].economy) ?? [];
					return r.set(e, o), this.index.goods.filter((e) => e.holders.some((e) => o.includes(e)));
				}
			});
		}
		this.look();
	}
	look() {
		let { hidden: e, side: t } = this.app, n = !(t && T(this.app).inside) && ([...Object.values(K), q].some((t) => !e.has(t)) || this.painters.size > 0);
		this.canvas.hidden = !n, this.index ? !n || document.hidden || this.away ? (cancelAnimationFrame(this.frame), this.frame = 0, this.last = 0) : this.frame ||= requestAnimationFrame((e) => this.run(e)) : n && this.open();
	}
	run(e) {
		this.frame = 0;
		let t = this.seen(), n = this.playing && this.last ? Math.min(.1, (e - this.last) / 1e3) : 0;
		this.last = this.playing ? e : 0, this.seconds += s(n, this.app.pace), this.day += n / this.app.pace, this.paint(t), this.playing && this.look();
	}
	paint(e) {
		let { canvas: t, pen: n, app: r } = this, i = Math.min(devicePixelRatio || 1, 2), { clientWidth: a, clientHeight: o } = t;
		(t.width !== Math.round(a * i) || t.height !== Math.round(o * i)) && (t.width = Math.round(a * i), t.height = Math.round(o * i)), n.setTransform(i, 0, 0, i, 0, 0), n.clearRect(0, 0, a, o), n.imageSmoothingEnabled = !1, this.drawn = [], this.fires = [];
		let s = ([t, n]) => [(t - e.x0) * e.k, (n - e.y0) * e.k], c = (t) => {
			for (let r of this.painters) r.place === t && (n.save(), r.paint(n, e, this.day, s), n.restore());
		};
		c("under");
		let l = this.lying().filter(({ size: t }) => t[0] * e.k / 640 >= X);
		if (!r.hidden.has(q)) for (let t of l) this.town(t, e, s);
		if (r.view === "world") {
			let t = new Set(Object.keys(K).filter((e) => !r.hidden.has(K[e])));
			for (let n of this.life?.at(this.day, t) ?? []) this.mover(n, e, s, r.hidden.has(q) ? [] : l);
		}
		c("over"), c("last"), n.globalAlpha = 1;
		let u = m(this.day), d = this.box.querySelector("summary");
		d.textContent !== u && (d.textContent = u);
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
		if (e.kind !== "flinga") for (let { at: t, size: n } of r) l *= Q((Math.max(Math.abs(e.at[0] - t[0]) / n[0], Math.abs(e.at[1] - t[1]) / n[1]) * 2 - .75) * 4);
		if (l <= .02) return;
		let u = this.close ? 1 : Q((c - ie) / .19999999999999996), d = e.kind === "flinga";
		if (u < 1) {
			let e = (d ? 3.2 : 2) * (c < .35 ? .85 : 1);
			i.globalAlpha = l * (1 - u), i.fillStyle = "rgba(255, 255, 255, .6)", i.beginPath(), i.arc(o, s, e + 1, 0, 7), i.fill(), i.fillStyle = "#0a0a0f", i.beginPath(), i.arc(o, s, e, 0, 7), i.fill();
		}
		let f = 14, p = e.kind === "trader" && e.rests && !e.boat && !e.roof;
		if (p && this.fires.push({
			at: [o, s],
			reach: 7 + 9 * u * (c >= Y ? 3 : c >= J ? 2 : 1),
			fire: !0
		}), u > 0) {
			let t = c >= J, n = c >= Y ? 2 : 1, r = e.kind === "trader" ? e.boat ? "boat" : "wagon" : e.kind, a = this.index.types.pixel[t ? r : `${r}-small`], m = e.to[0] < 0, h = this.seconds + (e.id.length * 7 + e.id.charCodeAt(e.id.length - 1)) * .37, g = e.rests ? 0 : Math.floor(h * (d ? 7 : e.kind === "winga" ? 11 : 6)), _ = e.kind === "trader" ? 0 : a.h * n * (d ? .95 : .7) * Math.max(.55, e.up);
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
		let n = [...this.fires];
		for (let { id: r, at: i, size: a } of this.lying()) {
			let o = a[0] * e.k / 640, s = (i[0] - a[0] / 2 - e.x0) * e.k, c = (i[1] - a[1] / 2 - e.y0) * e.k, l = Math.min(1, Math.max(0, (o - Z) / (ae - Z))), u = l > 0 ? this.groundOf(r)?.lamps : void 0, d = t.lamps.torches.includes(r);
			for (let e of $(u ?? [], [s, c], o, this.canvas)) n.push({
				...e,
				strength: l,
				fire: d
			});
			l < 1 && n.push({
				at: [s + a[0] * e.k / 2, c + a[1] * e.k / 2],
				reach: Math.max(5, a[1] * e.k * .55),
				strength: 1 - l,
				fire: d
			});
		}
		return n;
	}
	groundOf(e) {
		this.townOf(e);
		let t = this.towns.get(e);
		return typeof t == "object" ? t.ground : null;
	}
	townOf(e) {
		let t = S.get(e), n = this.towns.get(e);
		return t && (typeof n != "object" || n.ground !== t) ? this.settle(e, t) : n ? typeof n == "object" ? n.town : null : (this.towns.set(e, "coming"), r("the towns", fetch(`${this.app.base}/data/details/ground/${e}.json`)).then(async (e) => e.ok ? await e.json() : null).then((t) => {
			this.towns.get(e) === "coming" && (t ? this.settle(e, t) : this.towns.set(e, "none"), this.playing || this.look());
		}, () => {
			this.towns.set(e, "none");
		}), null);
	}
	settle(e, t) {
		let { year: n } = _(this.day), r = new W(e, t, (this.app.atlas.get(o(`layout:${e}/head`, e))?.people ?? []).reduce((e, t) => e && Math.abs((e.year ?? n) - n) <= Math.abs((t.year ?? n) - n) ? e : t, null)?.count ?? 0);
		return this.towns.set(e, {
			ground: t,
			town: r
		}), r;
	}
	town({ id: e, at: t, size: n }, r, i) {
		let a = n[0] * r.k, s = n[1] * r.k, [c, l] = i([t[0] - n[0] / 2, t[1] - n[1] / 2]), { clientWidth: u, clientHeight: f } = this.canvas;
		if (c > u || l > f || c + a < 0 || l + s < 0) return;
		let p = a / 640, m = Q((p - X) / .2), h = d(this.app.atlas, o(`layout:${e}/head`, e));
		for (let n of this.townOf(e)?.at(this.seconds, this.hour(t, e)) ?? []) this.stroller(n, [c + n.at[0] * p, l + n.at[1] * p], p, m, h);
	}
	hour(e, t) {
		let { app: n, day: r, sun: i } = this, o = n.view === "world" ? e : a(n.atlas, t) ?? [n.world.size[0] / 2, n.world.size[1] / 2];
		return {
			day: r,
			sun: i.risesAndSets(r, o) ?? [.25, .75],
			dark: b(i.seen(i.sun(r), o).height)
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
export { oe as LifeLayer, $ as lampsAt };
