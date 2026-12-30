import { D as e, a as t, i as n, l as r, m as i, n as a, o, r as s, s as c, z as l } from "./parts/words-Cl1QzL03.js";
// src/atlas/trip.ts
var u = "p", d = "c", f = "e", p = (e, t) => `${e}:${t}`, m = (e) => e.slice(2).split("@")[0], h = (e) => e[0] === d, g = "no shared boat", _ = class {
	map;
	rules;
	place = /* @__PURE__ */ new Map();
	circle = /* @__PURE__ */ new Map();
	at = /* @__PURE__ */ new Map();
	inns = /* @__PURE__ */ new Map();
	joined = /* @__PURE__ */ new Map();
	roads = [];
	edges = /* @__PURE__ */ new Map();
	constructor(e, t) {
		this.map = e, this.rules = t;
		for (let t of e.places) this.place.set(t.id, t);
		for (let t of e.circles) this.circle.set(t.id, t), this.at.set(p(d, t.id), t);
		for (let t of e.inns) this.inns.set(t.circle, [...this.inns.get(t.circle) ?? [], t]);
		for (let t of e.roads) {
			let e = {
				...t,
				n: this.roads.length
			}, n = p(u, t.from), r = t.lane ? p(f, `${t.to}@${e.n}`) : p(u, t.to), i = [
				n,
				...t.ids.map((e) => p(d, e)),
				r
			];
			this.roads.push(e);
			for (let t = 1; t < i.length; t++) this.link(i[t - 1], i[t], e);
			this.at.set(n, this.place.get(t.from)), t.lane ? (this.at.set(r, this.circle.get(t.ids.at(-1)) ?? this.place.get(t.to)), this.edges.set(t.to, [...this.edges.get(t.to) ?? [], r])) : this.at.set(r, this.place.get(t.to));
		}
		this.seat();
	}
	link(e, t, n) {
		for (let [r, i] of [[e, t], [t, e]]) this.joined.set(r, [...this.joined.get(r) ?? [], {
			node: i,
			road: n
		}]);
	}
	seat() {
		let e = /* @__PURE__ */ new Set();
		for (let t of this.roads) if (!t.lane) for (let n of [
			p(u, t.from),
			p(u, t.to),
			...t.ids.map((e) => p(d, e))
		]) e.add(n);
		for (let t of [...this.roads]) {
			let n = p(u, t.from);
			if (!t.lane || e.has(n)) continue;
			let r = this.place.get(t.from), i, a = 1e400;
			for (let t of e) {
				let e = h(t) ? this.km(this.at.get(t), r) : 1e400;
				e < a && ([i, a] = [t, e]);
			}
			if (!i) continue;
			let o = {
				from: t.from,
				to: t.from,
				ids: [],
				link: !0,
				n: this.roads.length
			};
			this.roads.push(o), this.link(n, i, o), e.add(n);
		}
	}
	km(e, t) {
		return Math.hypot(e.x - t.x, e.y - t.y) * this.map.kmPerPixel;
	}
	reaches = (e) => !!e && this.joined.has(p(u, e.id));
	attach(e) {
		let t = e.place;
		if (t) {
			if (t.off_map) return (this.edges.get(t.id) ?? []).map((e) => ({
				node: e,
				km: 0
			}));
			if (this.reaches(t)) return [{
				node: p(u, t.id),
				km: 0
			}];
			let e = t.in && this.place.get(t.in);
			if (e) return this.attach({
				place: e,
				x: e.x,
				y: e.y
			});
		}
		let n = [...this.at].filter(([e]) => e[0] !== f && this.joined.has(e)).map(([t, n]) => ({
			node: t,
			km: this.km(e, n)
		})).sort((e, t) => e.km - t.km);
		return n.length && n[0].km <= this.rules.off_road.join_km ? [{
			node: n[0].node,
			km: 0
		}] : n.slice(0, 4);
	}
	trip(e, t, n) {
		let r = this.find(e, t), i = this.rules.private_only?.places ?? [], a = ({ place: e }) => !!e && (i.includes(e.id) || i.includes(e.in ?? "")), o = (n) => n.steps.some((n) => n.road.private || (a(e) || a(t)) && h(n.node) && !!this.circle.get(m(n.node)).water), s = (e) => e.steps.filter((e) => h(e.node) && !e.road.link).length;
		if (!r || !(n.id === "shared" || n.land_only) || !o(r)) return r;
		let c = this.find(e, t, !0);
		return !c || c.direct || o(c) ? g : {
			...c,
			shorter: s(c) > s(r)
		};
	}
	find(e, t, n = !1) {
		let { fares: r, off_road: i } = this.rules, a = i.km_per_day, o = this.attach(e), s = this.attach(t);
		if (!o.length || !s.length) return null;
		let c = /* @__PURE__ */ new Map();
		for (let e of s) c.set(e.node, Math.min(c.get(e.node) ?? 1e400, e.km));
		let l = 1e6, u = /* @__PURE__ */ new Map(), d = /* @__PURE__ */ new Set(), f = [], p = (e, t) => `${e}|${t?.n ?? ""}`, m = (e) => {
			let t = p(e.node, e.road), n = u.get(t);
			n && n.cost <= e.cost || (u.set(t, e), f.push(t));
		};
		for (let e of o) m({
			node: e.node,
			kmStart: e.km,
			cost: e.km / a * l
		});
		for (; f.length;) {
			f.sort((e, t) => u.get(e).cost - u.get(t).cost);
			let e = f.shift();
			if (d.has(e)) continue;
			d.add(e);
			let t = u.get(e);
			for (let { node: e, road: i } of this.joined.get(t.node) ?? []) {
				if (d.has(p(e, i)) || n && i.private) continue;
				let a = h(e) && !i.link, o = t.road && t.road !== i && h(t.node) && !i.link && !t.road.link;
				m({
					node: e,
					road: i,
					before: t,
					kmStart: t.kmStart,
					cost: t.cost + (a ? l + (i.main ? r.main : r.other) : 0) + (o ? 1e3 : 0)
				});
			}
		}
		let g, _ = 1e400;
		for (let e of u.values()) {
			let t = c.get(e.node);
			if (t === void 0) continue;
			let n = e.cost + t / a * l;
			n < _ && ([g, _] = [e, n]);
		}
		let v = !this.reaches(e.place) && !this.reaches(t.place) && !t.place?.off_map ? this.km(e, t) : 1e400;
		if (v / a * l < _) return {
			steps: [],
			kmStart: v,
			kmEnd: 0,
			direct: !0
		};
		if (!g) return null;
		let y = [], b = g.node, { kmStart: x } = g, S = g;
		for (; S.before; S = S.before) y.unshift({
			node: S.node,
			road: S.road
		});
		return {
			first: S.node,
			steps: y,
			kmStart: x,
			kmEnd: c.get(b),
			last: b
		};
	}
	legs(e) {
		let t = [];
		for (let { node: n, road: r } of e.steps) {
			if (r.link) continue;
			let e = t.at(-1);
			e?.road !== r && t.push(e = {
				road: r,
				circles: [],
				start: n
			}), h(n) ? e.circles.push(this.circle.get(m(n))) : e.end = n;
		}
		let n = [];
		for (let e of t) e.circles.length || !n.length ? n.push(e) : n.at(-1).end = e.end;
		let r = e.first;
		for (let e of n) e.start = r, r = e.end ?? p(d, e.circles.at(-1).id);
		return n;
	}
};
function v(e, t, n, r) {
	return (e.crossings ?? []).flatMap((e) => {
		let i = ({ from: t, to: n }) => {
			let r = t === e.place ? n : n === e.place ? t : "";
			return (e.sides ?? []).findIndex((e) => e.includes(r));
		};
		return t.slice(1).flatMap((a, o) => {
			let s = i(t[o].road), c = i(a.road);
			if (t[o].end !== p(u, e.place) || s < 0 || c < 0 || s === c) return [];
			let l = !!e.walk_free && !!n.land_only && !n.fare, d = e.wagon && e.wagon_ways?.includes(n.id) ? e.wagon : 0, f = l ? 0 : e.person, m = e.walk_minutes_to;
			return {
				id: e.id,
				name: e.name,
				person: f,
				wagon: d,
				walk: l,
				walk_name: l ? e.walk_name ?? "" : "",
				minutes: l ? Number(m?.[c] ?? 0) : 0,
				up: l && c < s,
				pearls: f * r + d,
				q: e.status === "proposed" ? e.q : e.sides_status === "proposed" ? e.sides_q : void 0
			};
		});
	});
}
function y(e, t, n) {
	let { rules: r } = e, { fares: i, nights: a, eguas: o, food: s, off_road: c, stage: l } = r, u = r.ways.find((e) => e.id === n.way) ?? r.ways[0], d = r.ways.find((e) => e.id === "shared"), f = o.kinds.find((e) => e.id === n.egua) ?? o.kinds[0], p = a.tiers.find((e) => e.id === n.sleep), g = Math.max(1, Math.min(99, Math.floor(Number(n.people)) || 1)), _ = Math.max(1, Number(n.pace) || 1), y = /* @__PURE__ */ new Set(), b = (e) => void (e.status === "proposed" && y.add(e.q)), x = [], S = {
		sea: 0,
		lake: 0,
		swamp: 0
	}, C = [], w = [
		0,
		0,
		0
	], T = 0, E = 0, D = 0;
	b(u);
	for (let n of t.steps) {
		if (!h(n.node) || n.road.link) continue;
		let t = e.circle.get(m(n.node)), r = n.road.main ? i.main : i.other;
		if (n.road.main && b({
			status: i.main_roads_status,
			q: i.main_roads_q
		}), u.egua && b({
			status: o.fare_status,
			q: o.fare_q
		}), T += r * (u.land_only && t.water ? d.fare : u.egua ? f.fare : u.fare), x.push(t.id), t.danger) {
			let [e, n, r] = t.danger;
			w[0] = Math.max(w[0], e), w[1] = Math.max(w[1], n), r && (w[2] = w[2] ? Math.min(w[2], r) : r);
		}
		if (t.water) {
			S[t.water]++;
			continue;
		}
		E++;
		let s = e.inns.get(t.id);
		s && (C.push(...s), p && !u.bunk && (D += p.price * (p.id === "pearl" ? 1 : a.road_markup) * g, b(a)));
	}
	let O = t.kmStart + t.kmEnd;
	O > 0 && b(c), n.food && b(s);
	let k = O > 0 ? Math.ceil(O / c.km_per_day) : 0, A = u.extra_night_every ? Math.floor(E / u.extra_night_every) : 0, j = x.length * l.days_per_circle * _ + A + k, M = x.length * l.nights_per_circle * _ + A + k, N = t.direct ? [] : e.legs(t), P = v(r, N, u, g);
	for (let e of P) y.add(e.q);
	let F = {
		fares: Math.round(T * g),
		escort: (u.escort ?? 0) * x.length,
		inns: Math.round(D),
		upkeep: u.egua ? o.upkeep * M * g : 0,
		food: n.food ? s.per_day * j * g : 0,
		crossings: P.reduce((e, t) => e + t.pearls, 0)
	}, { private_only: I } = r;
	return t.shorter && u.land_only && b({
		status: I?.walk_status,
		q: I?.walk_q
	}), {
		path: t,
		legs: N,
		way: u,
		people: g,
		circles: x,
		water: S,
		km: Math.round(O),
		days: j,
		nights: M,
		inns: C,
		cost: {
			...F,
			total: Object.values(F).reduce((e, t) => e + t, 0)
		},
		crossings: P,
		danger: w,
		open: [...y].filter((e) => e !== void 0).sort()
	};
}
var b = 100;
function x(e, t, n, r) {
	if (t.direct) return S([[n.x, n.y], [r.x, r.y]]);
	let { at: i, map: a } = e, o = (e) => [i.get(e).x, i.get(e).y], s = (e, t) => Math.hypot(e[0] - t[0], e[1] - t[1]), c = [t.first, ...t.steps.map((e) => e.node)], l = (e, t) => !!e.place && t === p(u, e.place.id), d = l(n, c[0]) ? [] : [[n.x, n.y]];
	return c.forEach((e, t) => {
		let n = c[t - 1], r = c[t + 1], i = n && r && h(n) && h(r);
		if (e[0] === u && i && s(o(n), o(r)) <= b) return;
		let l = !n && !r, f = (t) => {
			if (!t) return [];
			let i = e[0] === u && h(t) ? a.gates[`${m(e)}~${m(t)}`] : void 0;
			return i || (l = !0), !i || n && r && i.length === 1 && s(i[0], o(t)) < 20 ? [] : i;
		}, p = f(n), g = f(r);
		d.push(...p, ...l ? [o(e)] : [], ...[...g].reverse());
	}), (t.kmEnd || r.place?.in && !l(r, c.at(-1))) && d.push([r.x, r.y]), S(d);
}
var S = (e) => e.filter((t, n) => !n || t[0] !== e[n - 1][0] || t[1] !== e[n - 1][1]), C = (e) => e.slice(1).reduce((t, n, r) => t + Math.hypot(n[0] - e[r][0], n[1] - e[r][1]), 0);
function w(e, t) {
	if (t >= 1) return e;
	let n = C(e) * t, r = [e[0]];
	for (let t = 1; t < e.length; t++) {
		let [i, a] = [e[t - 1], e[t]], o = Math.hypot(a[0] - i[0], a[1] - i[1]);
		if (o >= n) {
			let e = o ? n / o : 0;
			return [...r, [i[0] + (a[0] - i[0]) * e, i[1] + (a[1] - i[1]) * e]];
		}
		r.push(a), n -= o;
	}
	return r;
}
function T([e, t], [n, r], i) {
	let a = 0, o = 1;
	for (let [s, c, l] of [[
		n - e,
		i[0] - e,
		i[2] - e
	], [
		r - t,
		i[1] - t,
		i[3] - t
	]]) if (s) a = Math.max(a, Math.min(c / s, l / s)), o = Math.min(o, Math.max(c / s, l / s));
	else if (c > 0 || l < 0) return null;
	return a <= o ? [a, o] : null;
}
function E(e, { box: t, gap: n, size: r, shift: i, shown: a }) {
	let o = C(e) * a, s = [], c = (e) => e.toFixed(2), l = 0;
	for (let a = 1; a < e.length; a++) {
		let u = e[a - 1], d = e[a], f = Math.hypot(d[0] - u[0], d[1] - u[1]), p = T(u, d, [
			t[0] - r,
			t[1] - r,
			t[2] + r,
			t[3] + r
		]);
		if (p) {
			let e = (d[0] - u[0]) / f, t = (d[1] - u[1]) / f, a = Math.min(o, l + p[1] * f);
			for (let d = Math.ceil((l + p[0] * f - i) / n); d * n + i < a; d++) {
				let a = d * n + i, f = r * Math.max(0, Math.min(1, a / n, (o - a) / n));
				if (a < 0 || !f) continue;
				let p = u[0] + e * (a - l), m = u[1] + t * (a - l), h = (n, r) => `${c(p + (e * n - t * r) * f)} ${c(m + (t * n + e * r) * f)}`;
				s.push(`M${h(-1, -1.4)}L${h(.6, 0)}L${h(-1, 1.4)}`);
			}
		}
		l += f;
	}
	return s.join("");
}
// src/shared-map/draw-trip.ts
var D = 26, O = 5, k = 24, A = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
function j(e, t, n) {
	let r = e.groups.trip, i = (e) => `M${w(t, e).map(([e, t]) => `${e} ${t}`).join("L")}`, a = ([e, t], n, r) => `<g transform="translate(${e} ${t})"><circle class="fix trip__${n}" r="${r}"/></g>`;
	r.innerHTML = `${n.map((e) => a(e, "stop", 8)).join("")}
<path class="trip__edge"/><path class="trip__lane"/><path class="trip__chevrons"/>
${a(t[0], "from", 7)}${a(t.at(-1), "to", 7)}`;
	let o = r.querySelector(".trip__chevrons"), s = r.querySelectorAll(".trip__edge, .trip__lane"), c = A() ? 0 : Math.min(1600, 300 + C(t) / 4), l = 0, u = 0, d = !0, f = 0, p = 0, m = (n) => {
		u = 0;
		let { x0: r, y0: a, x1: d, y1: m, k: g } = e.seen();
		f += p ? Math.min(100, n - p) : 0, p = n;
		let _ = 1 - (1 - (c ? Math.min(1, f / c) : 1)) ** 3, v = D / g;
		if (_ !== l) for (let e of s) e.setAttribute("d", i(_));
		l = _, o.setAttribute("d", E(t, {
			box: [
				r,
				a,
				d,
				m
			],
			gap: v,
			size: O / g,
			shift: c ? f * k / 1e3 % D / g : v / 2,
			shown: _
		})), c && h();
	}, h = () => void (d && !u && (u = requestAnimationFrame(m))), g = new IntersectionObserver((e) => {
		(d = e.at(-1).isIntersecting) ? h() : (cancelAnimationFrame(u), u = p = 0);
	});
	return g.observe(e.svg), e.onmove = h, h(), () => {
		d = !1, cancelAnimationFrame(u), g.disconnect(), e.onmove = () => {}, r.innerHTML = "";
	};
}
// src/shared-map/travel.css?inline
var M = ":host{--paper:var(--vraki-map-paper,#f4f6f6);--ink:var(--vraki-map-ink,#15191b);--rule:var(--vraki-map-rule,#cdd5d6);--accent:var(--vraki-map-accent,#0b6d73);--on-accent:var(--vraki-map-on-accent,#fff);--sans:var(--vraki-map-font,\"Segoe UI\", system-ui, -apple-system, Roboto, sans-serif);--quiet:color-mix(in srgb, var(--ink) 72%, var(--paper));color:var(--ink);font:15px/1.45 var(--sans);text-align:start;margin-block:0 16px;display:block}:host([hidden]),[hidden]{display:none!important}*{box-sizing:border-box}:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:4px}.unseen{clip-path:inset(50%);width:1px;height:1px;position:absolute;overflow:hidden}details{border:1px solid var(--rule);background:var(--paper);border-radius:10px}summary{cursor:pointer;align-items:center;gap:14px;min-height:48px;padding:10px 16px;list-style:none;display:flex}summary::-webkit-details-marker{display:none}h2{margin:0;font-size:1.2em}.short{text-align:end;text-overflow:ellipsis;white-space:nowrap;min-width:0;color:var(--quiet);flex:1;font-size:.93em;overflow:hidden}[open] .short{visibility:hidden}.turn{color:var(--accent);flex:none;transition:transform .2s}[open] .turn{transform:rotate(180deg)}.body{padding:0 16px 14px;container-type:inline-size}.lead,.note{color:var(--quiet);margin:0 0 10px;font-size:.95em}a{color:var(--accent)}button,select,input:not([type=checkbox]){min-width:0;min-height:42px;font:inherit;color:var(--ink);background:var(--paper);border:1px solid var(--rule);border-radius:8px;padding:6px 11px}button{cursor:pointer;min-width:42px}button:hover{border-color:var(--accent)}.go,[aria-pressed=true]{background:var(--accent);border-color:var(--accent);color:var(--on-accent)}.go{font-weight:700}.ends{grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:end;gap:10px;display:grid}.field{gap:3px;min-width:0;display:grid}.field>:is(label,span){color:var(--quiet);font-size:.88em;font-weight:600}.end{gap:5px;display:flex}.end input{flex:1;width:0}.end button{place-items:center;padding:0;display:grid}.choices{flex-wrap:wrap;align-items:end;gap:10px 16px;margin-top:12px;display:flex}input[type=number]{width:80px}.tick{cursor:pointer;align-items:center;gap:8px;min-height:42px;display:inline-flex}.tick input{width:18px;height:18px;accent-color:var(--accent);margin:0}.buttons{flex-wrap:wrap;gap:8px;margin-top:12px;display:flex}@container (width<=560px){.ends{grid-template-columns:minmax(0,1fr)}[data-do=swap]{justify-self:center}}.found{margin-top:14px}.found p{margin:8px 0}h3{margin:14px 0 4px;font-size:1em}.there{flex-wrap:wrap;align-items:center;gap:5px 8px;font-size:1.07em;display:flex}.chev{background:#1b1d22;border-radius:99px;align-items:center;gap:2px;height:18px;padding:0 8px;display:inline-flex}.chev i{border:2px solid #fff;border-width:2px 2px 0 0;width:7px;height:7px;animation:1.2s linear infinite ride;transform:rotate(45deg)}:host(:dir(rtl)) .chev i{transform:rotate(-135deg)}.chev i:nth-child(2){animation-delay:.2s}.chev i:nth-child(3){animation-delay:.4s}@keyframes ride{0%,to{opacity:.15}40%{opacity:1}}@media (prefers-reduced-motion:reduce){.chev i{animation:none}.turn{transition:none}}.big{flex-wrap:wrap;gap:8px;display:flex}.big div{border:1px solid var(--rule);color:var(--quiet);border-radius:8px;flex:100px;padding:7px 12px;font-size:.93em}.big b{color:var(--ink);font-variant-numeric:tabular-nums;font-size:1.7em;line-height:1.15;display:block}table{border-collapse:collapse;width:100%;max-width:560px;margin-top:10px}th,td{border-bottom:1px solid var(--rule);text-align:start;padding:5px 7px;font-weight:400}td{text-align:end;font-variant-numeric:tabular-nums}.total :is(th,td){border:0;font-weight:700}small{color:var(--quiet);font-size:.93em}ol{margin:0;padding-inline-start:22px}li{margin:3px 0}", N = {
	"deep blue": "sea",
	teal: "lake",
	"deep green": "swamp"
};
function P({ world: e, travel: t, drafts: n }, r) {
	let a = (e, n) => ({
		from: e.from,
		to: e.to,
		ids: e.ids.map(String),
		main: !n && i(t, e),
		private: r.private.includes(`${e.from}~${e.to}`),
		lane: n
	}), o = {};
	for (let { id: e, gates: t } of n.layouts) for (let n of t ?? []) for (let t of n.joins) t.startsWith(`${e}~`) && (o[t] = [...n.bends?.[t.slice(e.length + 1)] ?? [], n.at]);
	return {
		kmPerPixel: e.scale.km_per_px,
		places: e.places,
		circles: e.circles.map((e) => ({
			id: String(e.id),
			x: Number(e.x),
			y: Number(e.y),
			water: N[String(e.look)],
			danger: r.danger[String(e.id)]
		})),
		roads: [...e.routes.map((e) => a(e)), ...e.lanes.filter((e) => e.from && e.to).map((e) => a(e, !0))],
		inns: r.inns,
		gates: o
	};
}
// src/shared-map/trip-text.ts
var F = class {
	roads;
	t;
	names;
	lang;
	to;
	alike = /* @__PURE__ */ new Set();
	constructor(e, t, n = {}, { lang: r, rtl: i } = {}) {
		[this.roads, this.t, this.names, this.lang, this.to] = [
			e,
			t,
			n,
			r,
			i ? " ← " : " → "
		];
		let a = /* @__PURE__ */ new Map();
		for (let t of e.map.places) {
			let e = this.here(t), n = this.english(t), r = a.get(e);
			r === void 0 ? a.set(e, n) : r !== n && this.alike.add(e);
		}
	}
	name = (e, t) => this.names[e] ?? t;
	place = (e) => this.name(`places/${e.id}`, e.name);
	city = (e) => e.in ? this.roads.place.get(e.in) : void 0;
	here(e) {
		let t = this.city(e);
		return t ? `${this.place(e)} (${this.place(t)})` : this.place(e);
	}
	english(e) {
		let t = this.city(e);
		return t ? `${e.name} (${t.name})` : e.name;
	}
	label(e) {
		let t = this.here(e);
		return this.alike.has(t) ? `${t} (${e.name})` : t;
	}
	end = (e) => e.place ? this.label(e.place) : `X ${e.x}, Y ${e.y}`;
	node(e) {
		let t = m(e), n = this.roads.place.get(t);
		return e[0] === "c" ? `#${t}` : n ? this.place(n) : t;
	}
	number = (e) => e.toLocaleString(this.lang);
	count = (e, t, n) => `${this.number(e)} ${this.t(e === 1 ? t : n)}`;
	money(e, t = "") {
		if (!e) return this.t("trip-free");
		let n = e, r = [], i = (e) => this.count(e, "trip-pearl", "trip-pearls");
		for (let e of this.roads.rules.balls) {
			let t = Math.floor(n / e.pearls);
			!t || e.pearls <= 1 || (r.push(`${this.number(t)} ${this.name(`balls/${e.id}`, e.name)}`), n -= t * e.pearls);
		}
		let a = r.length ? ` (${[...r, ...n ? [i(n)] : []].join(", ")})` : "";
		return `${i(e)}${a}${t && ` ${t}`}`;
	}
	hours = (e) => `${this.number(Math.round(e / 30) / 2)} ${this.t("trip-hours")}`;
	walk = (e) => this.name(`crossings/${e.id}/walk`, e.walk_name);
	short = (e, t, n) => `${this.end(e)} › ${this.end(t)} · ${this.count(n.days, "trip-day", "trip-days")} · ${this.money(n.cost.total)}`;
	full(e, t, r) {
		let { t: i } = this, { path: a, legs: o, cost: s, way: c, water: l, crossings: u } = r, d = l.sea + l.lake + l.swamp, f = (e) => `<p class="note">${n(e)}</p>`, p = (e, t, r) => `<div><b>${n(this.number(e))}</b>${n(i(e === 1 ? t : r))}</div>`, m = [this.end(e), ...o.flatMap((e) => e.end ? [this.node(e.end)] : [])], h = this.end(t);
		m.at(-1) !== h && !(t.place && this.place(t.place) === m.at(-1)) && m.push(h);
		let g = m.map((e, t) => `${t ? "<span class=\"chev\" aria-hidden=\"true\"><i></i><i></i><i></i></span><span class=\"unseen\"> › </span>" : ""}<b>${n(e)}</b>`).join(""), _ = this.name(`ways/${c.id}`, c.name), v = d && c.water_name ? ` / ${this.name(`ways/${c.id}/water`, c.water_name)}` : "", y = [
			[
				i("trip-fares"),
				`${_}${v}`,
				s.fares,
				!0
			],
			[
				i("trip-escort"),
				"",
				s.escort
			],
			[
				i("trip-inns"),
				"",
				s.inns
			],
			[
				i("trip-upkeep"),
				"",
				s.upkeep
			],
			[
				i("trip-food-cost"),
				"",
				s.food
			],
			...u.map((e) => [
				this.name(`crossings/${e.id}`, e.name) + (e.q ? " *" : ""),
				[e.walk ? `${i("trip-walk-free")}${e.walk_name ? `, ${this.walk(e)}: ${this.hours(e.minutes)} ${i(e.up ? "trip-up" : "trip-down")}` : ""}` : this.money(e.person, i("trip-each")), ...e.wagon ? [this.money(e.wagon, i("trip-wagon"))] : []].join(", "),
				e.pearls,
				!0
			])
		].filter(([, , e, t]) => e || t).map(([e, t, r]) => `<tr><th scope="row">${n(e)}${t ? ` <small>(${n(t)})</small>` : ""}</th><td>${n(this.money(r))}</td></tr>`).join(""), b = [
			this.count(r.nights, "trip-night", "trip-nights"),
			...this.wet(l, 0),
			...r.km ? [`${i("trip-off-road")}: ${this.number(r.km)} ${i("trip-km")}`] : [],
			...u.filter((e) => e.minutes).map((e) => `${this.walk(e)}: +${this.hours(e.minutes)}`)
		], x = (e, t, r) => `<li>${n(`${i("trip-off-road")}: ${e}${this.to}${t}, ${this.number(Math.round(r))} ${i("trip-km")}`)}</li>`, S = a.direct ? x(this.end(e), this.end(t), a.kmStart) : [
			a.kmStart ? x(this.end(e), this.node(a.first), a.kmStart) : "",
			...o.map((n, i) => this.leg(n, e, t, r, i === o.length - 1)),
			a.kmEnd ? x(this.node(a.last), this.end(t), a.kmEnd) : ""
		].join(""), [C, w, T] = r.danger, E = (e) => `${e} ${i(`trip-level-${e}`)}`, D = [
			...C ? [`${i("trip-bandits")} ${E(C)}`] : [],
			...w ? [`${i("trip-nature")} ${E(w)}`] : [],
			...T ? [`${i("trip-hash")} ${T}`] : []
		];
		return `<p class="there">${g}</p>
<div class="big">${p(r.circles.length, "trip-circle", "trip-circles")}${p(r.days, "trip-day", "trip-days")}${p(s.total, "trip-pearl", "trip-pearls")}</div>
<table><tbody>${y}<tr class="total"><th scope="row">${n(i("trip-total"))}</th><td>${n(this.money(s.total))}</td></tr></tbody></table>
<p>${n(b.join(" · "))}</p>
${c.land_only && d ? f(i("trip-water-walk")) : ""}${a.shorter ? f(i("trip-shorter")) : ""}
<h3>${n(i("trip-stops"))}</h3><ol>${S}</ol>
${t.place?.off_map || e.place?.off_map ? f(i("trip-beyond")) : ""}
${r.inns.length ? `<p><b>${n(i("trip-inns"))}:</b> ${r.inns.map((e) => `${n(this.place(e))} <span translate="no">#${n(e.circle)}</span>`).join(", ")}</p>` : ""}
${D.length ? `<p><b>${n(i("trip-danger"))}:</b> ${n(D.join(" · "))}</p>` : ""}
${r.open.length ? f(`* ${i("trip-open")} (${r.open.join(", ")})`) : ""}`;
	}
	wet({ sea: e, lake: t, swamp: n }, r) {
		return [
			[e, "trip-by-sea"],
			[t, "trip-by-lake"],
			[n, "trip-by-swamp"]
		].filter(([e]) => e).map(([e, t]) => e === r ? this.t(t) : `${this.number(e)} ${this.t(t)}`);
	}
	leg(e, t, r, { path: i }, a) {
		let { t: o } = this, s = {
			sea: 0,
			lake: 0,
			swamp: 0
		};
		for (let t of e.circles) t.water && s[t.water]++;
		let c = [
			this.count(e.circles.length, "trip-circle", "trip-circles"),
			...this.wet(s, e.circles.length),
			...e.road.main ? [o("trip-main-road")] : []
		], l = e.start === i.first && !i.kmStart ? this.end(t) : this.node(e.start), u = e.end ? `${this.node(e.end)}${e.end[0] === "e" ? ` (${o("trip-edge")})` : ""}` : a && !i.kmEnd ? this.end(r) : `#${e.circles.at(-1).id}`;
		return `<li><b>${n(l)}${this.to}${n(u)}</b>: ${n(c.join(", "))}</li>`;
	}
};
function I(e) {
	let { place: t } = e.roads, n = /* @__PURE__ */ new Map(), r = [
		"city",
		"village",
		"poi",
		"landmark"
	], i = [...t.values()].sort((e, t) => r.indexOf(e.kind) - r.indexOf(t.kind)), a = (e, t) => void (n.has(L(e)) || n.set(L(e), t));
	for (let t of i) a(e.label(t), t), a(e.place(t), t);
	for (let t of i) a(e.english(t), t), a(t.name, t);
	return (e) => {
		let r = e.trim(), i = /x\D*?(\d+)\D+?y\D*?(\d+)/i.exec(r) ?? /^(\d+)\s*[,;]\s*(\d+)$/.exec(r);
		if (i) return {
			x: Number(i[1]),
			y: Number(i[2])
		};
		let a = t.get(r) ?? n.get(L(r));
		return a ? {
			place: a,
			x: a.x,
			y: a.y
		} : null;
	};
}
var L = (e) => e.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/[^\p{L}\p{M}\p{N}]+/gu, " ").trim(), ee = a({
	"trip-title": "Travel planner",
	"trip-lead": "From anywhere to anywhere: pick two places, or press a spot on the map, and see the way, the days and the cost.",
	"trip-rules": "Travel rules",
	"trip-from": "From",
	"trip-to": "To",
	"trip-swap": "Swap From and To",
	"trip-pick": "Pick on the map",
	"trip-picking": "Press the map…",
	"trip-place": "A city, village or place, or a spot on the map",
	"trip-way": "Travel by",
	"trip-people": "Travellers",
	"trip-sleep": "Nights at road inns",
	"trip-camp": "Camp (free)",
	"trip-egua": "Egua",
	"trip-pace": "Days a circle",
	"trip-food": "Count food",
	"trip-go": "Find the way",
	"trip-clear": "Clear",
	"trip-share": "Copy a link to this trip",
	"trip-copied": "Link copied",
	"trip-none": "Pick where from and where to.",
	"trip-no-way": "No road or lane joins these two places.",
	"trip-no-shared": "No Shared Boat goes that way, only a Private Boat.",
	"trip-failed": "The travel planner could not be loaded. Check your connection and reload the page.",
	"trip-shorter": "A Private Boat takes a shorter way, where no Shared Boat goes.",
	"trip-water-walk": "The water is crossed by the shared boat.",
	"trip-beyond": "Beyond the map's edge: no one has counted the way.",
	"trip-edge": "past the map's edge",
	"trip-circle": "circle",
	"trip-circles": "circles",
	"trip-day": "day",
	"trip-days": "days",
	"trip-night": "night",
	"trip-nights": "nights",
	"trip-pearl": "pearl",
	"trip-pearls": "pearls",
	"trip-free": "free",
	"trip-each": "each",
	"trip-wagon": "for the wagon",
	"trip-walk-free": "free on foot",
	"trip-hours": "h",
	"trip-up": "up",
	"trip-down": "down",
	"trip-km": "Km",
	"trip-fares": "Fares",
	"trip-escort": "Escort",
	"trip-inns": "Road inns",
	"trip-upkeep": "Egua upkeep",
	"trip-food-cost": "Food",
	"trip-total": "Total",
	"trip-stops": "The way",
	"trip-by-sea": "by sea",
	"trip-by-lake": "by lake or river",
	"trip-by-swamp": "through the swamps",
	"trip-main-road": "main road",
	"trip-off-road": "Off the road",
	"trip-danger": "On the way",
	"trip-bandits": "Bandits",
	"trip-nature": "Nature",
	"trip-hash": "Hash band",
	"trip-level-1": "Low",
	"trip-level-2": "Watch out",
	"trip-level-3": "High",
	"trip-open": "Proposed: waits for Deovandski’s answer"
}), te = ["from", "to"], ne = [
	"from",
	"to",
	"way",
	"egua",
	"people",
	"sleep",
	"food"
], re = 0;
async function R(i, a = {}) {
	let u = i.shadowRoot ?? i.attachShadow({ mode: "open" }), d = await o(a.language), f = {
		...d?.names,
		...a.names
	}, p = ee({
		...d?.words,
		...a.words
	}), m = s(a.base, import.meta.url), h = r(m), g = a.address !== !1, v = `trip-${++re}`;
	u.adoptedStyleSheets = c(M);
	let b = (e) => `<div class="field"><label for="${v}-${e}">${n(p(`trip-${e}`))}</label>
    <div class="end"><input id="${v}-${e}" name="${e}" list="${v}-places" autocomplete="off" placeholder="${n(p("trip-place"))}"><button type="button" data-pick="${e}" aria-pressed="false" aria-label="${n(`${p("trip-pick")}: ${p(`trip-${e}`)}`)}" title="${n(p("trip-pick"))}">${ae}</button></div></div>`, S = (e, t, r = "") => `<label class="field"${r}><span>${n(p(t))}</span><select name="${e}"></select></label>`;
	u.innerHTML = `<details${a.open ? " open" : ""}><summary><h2>${n(p("trip-title"))}</h2><span class="short"></span>${oe}</summary><div class="body">
  <p class="lead">${n(p("trip-lead"))}</p>
  <form novalidate>
    <div class="ends">${b("from")}<button type="button" data-do="swap" aria-label="${n(p("trip-swap"))}" title="${n(p("trip-swap"))}">⇅</button>${b("to")}</div>
    <datalist id="${v}-places"></datalist>
    <div class="choices">${S("way", "trip-way")}${a.paces?.length ? S("pace", "trip-pace") : ""}${S("egua", "trip-egua", " hidden")}
      <label class="field"><span>${n(p("trip-people"))}</span><input type="number" name="people" min="1" max="99" value="1" inputmode="numeric"></label>
      ${S("sleep", "trip-sleep")}<label class="tick"><input type="checkbox" name="food" checked>${n(p("trip-food"))}</label></div>
    <div class="buttons"><button class="go">${n(p("trip-go"))}</button><button type="button" data-do="clear">${n(p("trip-clear"))}</button><button type="button" data-do="share" hidden>${n(p("trip-share"))}</button></div>
  </form>
  <div class="found" aria-live="polite"><p class="note">${n(p("trip-none"))}</p></div>
  ${a.rules ? `<p class="lead"><a href="${n(a.rules)}">${n(p("trip-rules"))}</a></p>` : ""}</div></details>`;
	let C = (e) => u.querySelector(e), w = C("details"), T = C("form"), E = C(".found"), D = C(".short"), O = C("[data-do=\"share\"]"), k = {
		from: C("[name=\"from\"]"),
		to: C("[name=\"to\"]")
	}, A = (e) => u.querySelector(`select[name="${e}"]`), N = C("[name=\"people\"]"), L = C("[name=\"food\"]"), R = (e) => void (E.innerHTML = `<p class="note">${n(e)}</p>`), z;
	try {
		let [e, n] = await Promise.all([t(`${m} map.json`, () => h("map.json")), t(`${m} map-travel.json`, () => h("map-travel.json"))]);
		if (e.format !== 1) throw Error(`map.json has format ${e.format}, and this script reads 1.`);
		z = new _(P(e, n), n.rules);
	} catch (e) {
		throw R(p("trip-failed")), e;
	}
	let { rules: B } = z, V = new F(z, p, f, {
		lang: i.closest("[lang]")?.getAttribute("lang") ?? void 0,
		rtl: getComputedStyle(i).direction === "rtl"
	}), se = I(V), H = (e, t) => `<option value="${n(e)}">${n(t)}</option>`;
	A("way").innerHTML = B.ways.map((e) => H(e.id, V.name(`ways/${e.id}${e.water_name ? "/both" : ""}`, e.water_name ? `${e.name} / ${e.water_name.split(" ").at(-1)}` : e.name))).join(""), a.way && (A("way").value = a.way), A("egua").innerHTML = B.eguas.kinds.map((e) => H(e.id, V.name(`eguas/${e.id}`, e.name))).join(""), A("sleep").innerHTML = H("camp", p("trip-camp")) + B.nights.tiers.map((e) => H(e.id, V.name(`inns/${e.id}`, e.name))).join("");
	let U = A("pace");
	U && (U.innerHTML = a.paces.map((e) => H(String(e), V.number(e))).join(""));
	let ce = [
		"city",
		"village",
		"poi",
		"landmark"
	];
	C("datalist").innerHTML = [...new Set(z.map.places.map((e) => ({
		at: ce.indexOf(e.kind),
		name: V.label(e)
	})).sort((e, t) => e.at - t.at || e.name.localeCompare(t.name, document.documentElement.lang || void 0)).map((e) => e.name))].map((e) => `<option value="${n(e)}"></option>`).join("");
	let W = () => void (A("egua").closest("label").hidden = !B.ways.find((e) => e.id === A("way").value)?.egua);
	W();
	let G = () => typeof a.map == "string" ? document.querySelector(a.map) : a.map ?? null, K = null;
	function q() {
		K?.(), K = null;
		let e = G()?.vrakiMap?.inside.map;
		if (!e || !Y) return;
		let t = x(z, Y.path, J.from, J.to);
		K = j(e, t, Y.circles.map((e) => [z.circle.get(e).x, z.circle.get(e).y]));
		let n = t.map((e) => e[0]), r = t.map((e) => e[1]), i = e.svg.clientWidth < 600 ? 60 + (Math.max(...n) - Math.min(...n)) * .2 : 60;
		e.show([
			Math.min(...n) - i,
			Math.min(...r) - 60,
			Math.max(...n) + i,
			Math.max(...r) + 60
		]);
	}
	let J = {
		from: null,
		to: null
	}, Y = null;
	function le(e, t) {
		J[e] = t, t && (k[e].value = V.end(t));
	}
	function X(e) {
		let t = Y;
		return Y = null, D.textContent = "", O.hidden = !0, R(e), q(), t && i.dispatchEvent(new CustomEvent("vraki-travel:trip", {
			bubbles: !0,
			detail: null
		})), null;
	}
	function Z() {
		for (let e of te) J[e] && V.end(J[e]) === k[e].value || (J[e] = se(k[e].value));
		let { from: e, to: t } = J;
		if (!e || !t) return X(p("trip-none"));
		let n = {
			way: A("way").value,
			egua: A("egua").value,
			people: Number(N.value),
			sleep: A("sleep").value,
			food: L.checked,
			pace: Number(U?.value ?? 1)
		}, r = z.trip(e, t, B.ways.find((e) => e.id === n.way) ?? B.ways[0]);
		if (!r) return X(p("trip-no-way"));
		if (r === "no shared boat") return X(p("trip-no-shared"));
		Y = y(z, r, n), D.textContent = V.short(e, t, Y), E.innerHTML = V.full(e, t, Y), O.hidden = !(g && navigator.clipboard), O.textContent = p("trip-share"), q(), g && et(e, t, n, !!Y.way.egua);
		let { circles: a, days: o, nights: s, cost: c, crossings: l, legs: u } = Y, d = {
			from: V.end(e),
			to: V.end(t),
			circles: a,
			days: o,
			nights: s,
			cost: c,
			crossings: l.map((e) => ({
				id: e.id,
				name: e.name,
				pearls: e.pearls
			})),
			legs: u.map((e) => ({
				from: e.road.from,
				to: e.road.to,
				circles: e.circles.map((e) => e.id)
			}))
		};
		return i.dispatchEvent(new CustomEvent("vraki-travel:trip", {
			bubbles: !0,
			detail: d
		})), d;
	}
	function ue(e, t, n = {}) {
		for (let e of [
			"way",
			"egua",
			"sleep",
			"pace"
		]) {
			let t = A(e), r = n[e];
			t && r !== void 0 && [...t.options].some((e) => e.value === String(r)) && (t.value = String(r));
		}
		n.people !== void 0 && (N.value = String(n.people)), n.food !== void 0 && (L.checked = n.food), W();
		let r = (e) => typeof e == "string" ? se(e) : {
			x: Math.round(e.x),
			y: Math.round(e.y)
		};
		for (let [n, i] of [["from", e], ["to", t]]) k[n].value = typeof i == "string" ? i : "", le(n, r(i));
		return w.open = !0, Z();
	}
	let de = (e) => {
		let t = new URLSearchParams(location.search);
		e(t), history.replaceState(history.state, "", `${location.pathname}${t.size ? `?${t}` : ""}${location.hash}`);
	};
	function et(e, t, n, r) {
		let i = (e) => e.place?.id ?? `${e.x},${e.y}`, a = {
			...n,
			from: i(e),
			to: i(t),
			people: String(Y.people),
			food: n.food ? "1" : "0",
			pace: ""
		};
		de((e) => {
			for (let t of ne) e.set(t, a[t]);
			r || e.delete("egua");
		});
	}
	function tt() {
		k.from.value = k.to.value = "", J.from = J.to = null, X(p("trip-none")), g && de((e) => ne.forEach((t) => e.delete(t)));
	}
	let Q = null;
	function nt(t) {
		let n = C(`[data-pick="${t}"]`), r = n.getAttribute("aria-pressed") === "true", i = G();
		Q?.();
		let a = i?.vrakiMap?.inside.app.guest;
		if (r || !i || !a) return;
		let o = a.press, s = k[t];
		n.setAttribute("aria-pressed", "true"), s.placeholder = p("trip-picking"), i.vrakiMap.asking(!0), i.scrollIntoView({
			block: "nearest",
			behavior: ie() ? "auto" : "smooth"
		}), a.press = (n, r) => {
			Q();
			let { list: a, id: o } = n ? l(n) : {
				list: "",
				id: ""
			}, s = a === "places" ? z.place.get(o) : void 0, c = a === "circles" || a === "unnamed" ? i.vrakiMap.inside.app.atlas.get(n) : void 0, [u, d] = (c && e(c)) ?? r;
			le(t, s ? {
				place: s,
				x: s.x,
				y: s.y
			} : {
				x: Math.round(u),
				y: Math.round(d)
			}), k.from.value && k.to.value ? Z() : k[t === "from" ? "to" : "from"].focus();
		}, Q = () => {
			a.press = o, i.vrakiMap.asking(!1), n.setAttribute("aria-pressed", "false"), s.placeholder = p("trip-place"), Q = null;
		};
	}
	T.addEventListener("submit", (e) => {
		e.preventDefault(), Z();
	}), T.addEventListener("change", (e) => {
		let { name: t } = e.target;
		t === "way" && W(), k.from.value && k.to.value && Z();
	}), u.addEventListener("click", (e) => {
		let t = e.target.closest("[data-do], [data-pick]");
		if (t?.dataset.pick) nt(t.dataset.pick);
		else if (t?.dataset.do === "clear") tt();
		else if (t?.dataset.do === "swap") {
			let { from: e, to: t } = J, n = [k.from.value, k.to.value];
			[J.from, J.to] = [t, e], [k.to.value, k.from.value] = n, n.every(Boolean) && Z();
		} else t?.dataset.do === "share" && navigator.clipboard.writeText(location.href).then(() => O.textContent = p("trip-copied"), (e) => console.error(e));
	}), u.addEventListener("keydown", (e) => {
		e.key === "Escape" && Q?.();
	}), document.addEventListener("vraki-map:ready", (e) => {
		e.target === G() && q();
	});
	let $ = {
		plan: ue,
		clear: tt,
		open: () => void (w.open = !0)
	};
	if (i.vrakiTravel = $, i.id && location.hash === `#${i.id}` && (w.open = !0), g) {
		let e = new URLSearchParams(location.search), [t, n] = [e.get("from"), e.get("to")];
		t && n && ue(t, n, {
			...Object.fromEntries([
				"way",
				"egua",
				"sleep"
			].flatMap((t) => e.has(t) ? [[t, e.get(t)]] : [])),
			...e.has("people") ? { people: Number(e.get("people")) } : {},
			food: e.get("food") !== "0"
		});
	}
	return i.dispatchEvent(new CustomEvent("vraki-travel:ready", {
		detail: $,
		bubbles: !0
	})), $;
}
var ie = () => matchMedia("(prefers-reduced-motion: reduce)").matches, ae = "<svg viewBox=\"0 0 24 24\" width=\"20\" height=\"20\" aria-hidden=\"true\"><path fill=\"currentColor\" d=\"M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5z\"/></svg>", oe = "<svg class=\"turn\" viewBox=\"0 0 16 16\" width=\"16\" height=\"16\" aria-hidden=\"true\"><path d=\"M3 6l5 5 5-5\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>";
function z(e) {
	let t = (e, t) => e === void 0 ? t : ![
		"off",
		"no",
		"false",
		"0"
	].includes(e), n = e.paces?.split(/[\s,]+/).map(Number).filter((e) => e > 0);
	return {
		map: e.map,
		way: e.way,
		address: t(e.address, !0),
		open: t(e.open, !1),
		paces: n,
		rules: e.rules,
		language: e.language,
		base: e.base
	};
}
function B(e = document) {
	for (let t of e.querySelectorAll("[data-vraki-travel]")) t.shadowRoot || R(t, z(t.dataset)).catch((e) => console.error(e));
}
document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", () => B()) : B();
export { R as mount, B as mountAll, z as readTravel };
