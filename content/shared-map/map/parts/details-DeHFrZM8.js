import { E as e, _ as t, g as n, v as r, y as i } from "./words-4rpcFWJd.js";
import { t as a } from "./canvas-DXnvXbUl.js";
import { i as o, r as s } from "./seasons-CCSiCoZv.js";
// src/atlas/zoom.ts
var c = {
	city: [.72, 1.1],
	village: [1.2, 2]
}, l = [430, 600], u = 1.6, d = 2.6, f = 1.3, p = 640, m = 20, h = (e, t, n) => {
	let r = Math.min(1, Math.max(0, (n - e) / (t - e)));
	return r * r * (3 - 2 * r);
};
function g(e, t) {
	let n = e > t, r = Math.min(e / (n ? 720 : 360), t / (n ? 400 : 640)) || 1;
	return n ? Math.max(Math.min(r, 1), Math.min(r * .8, 1.5)) : r;
}
var _ = (e, t) => {
	let [n, r] = c[e ? "village" : "city"];
	return h(n, r, t);
}, v = (e, t) => h(...l, e * t);
function y(e, t, [r, i]) {
	let a = Math.min(...t.map(([t, n]) => Math.hypot(t - e[0], n - e[1])).filter((e) => e > 0)), o = Math.max(m, Math.min(n.village, a * 1.6));
	return [o, o * i / r];
}
var b = (e) => d * p / e.size[0], x = (e, [t, n]) => Math.abs(t - e.at[0]) <= e.size[0] / 2 && Math.abs(n - e.at[1]) <= e.size[1] / 2;
function S(e, [t, n, r, i]) {
	let a = u;
	for (let o of e) {
		let [e, s] = o.size, c = s * .15, l = e / 2 - c, u = s / 2 - c;
		o.at[0] + l > t && o.at[0] - l < r && o.at[1] + u > n && o.at[1] - u < i && (a = Math.max(a, b(o)));
	}
	return a;
}
function C(e, [t, n]) {
	let r = b(e);
	return Math.min(r, Math.max(r * f / d, t / (e.size[0] * .86), n / (e.size[1] * .86)));
}
var w = (e, t) => e.size[0] * t < l[0] ? e.spot : e.at;
function T(e, t, n, r, i) {
	if (!i) return {
		at: r.at,
		k: r.k / 2
	};
	let a = r.k * 2, o = Math.hypot(...n) * .35 / r.k, s, d = o;
	for (let n of e) {
		let e = Math.max(0, Math.hypot(r.at[0] - n.at[0], r.at[1] - n.at[1]) - n.size[1] / 2);
		if (n.id === t && e < d) {
			s = n;
			break;
		}
		e < o && (o = e, s = n);
	}
	if (!s || a < c.city[1]) return {
		at: r.at,
		k: Math.min(a, Math.max(u, r.k))
	};
	let f = C(s, n);
	if (s.size[0] * a > l[1] * .8 && r.k < f * .95) return {
		at: w(s, f),
		k: f
	};
	let p = Math.min(a, b(s));
	return {
		at: x(s, r.at) ? r.at : w(s, p),
		k: p
	};
}
// src/scripts/atlas/town-year.ts
function E(e, t) {
	let n = (n) => `${r(e, n)}${t ? "-small" : ""}.webp`;
	return {
		id: n("summer"),
		href: n,
		get: async (e) => {
			if (t && e === "turn") return;
			let r = new Image();
			r.src = n(e), await r.decode();
			let i = document.createElement("canvas");
			[i.width, i.height] = [r.naturalWidth, r.naturalHeight];
			let a = i.getContext("2d", { willReadFrequently: !0 });
			return a.drawImage(r, 0, 0), a.getImageData(0, 0, i.width, i.height);
		}
	};
}
function D(e, { w: t, h: n, layers: r, things: i }, s = () => 1) {
	let c = (e, r = !1) => {
		let i = new ImageData(t, n);
		for (let n = 0; n < e.length; n++) {
			let a = r ? e[n] * 65793 : e[n];
			i.data.set([
				a >> 16,
				a >> 8 & 255,
				a & 255,
				255 * s(n % t, Math.floor(n / t))
			], n * 4);
		}
		return i;
	};
	return {
		id: e,
		get: (e) => Promise.resolve(e === "turn" ? i ? c(o(i), !0) : void 0 : c(r[a.indexOf(e)] ?? r[0]))
	};
}
async function O(e, t) {
	let n = t?.to ?? "summer", r = t?.from ?? "summer";
	if (e.href && r === n && !t?.cover) {
		let t = e.href(n), r = new Image();
		return r.src = t, await r.decode(), t;
	}
	let [i, a, o, c] = await Promise.all([
		e.get(r),
		r === n ? void 0 : e.get(n),
		e.get("turn"),
		t?.cover ? e.get("snow") : void 0
	]);
	t && s({
		from: i.data,
		to: (a ?? i).data,
		turn: o?.data,
		snow: c?.data
	}, i.width, t);
	let l = document.createElement("canvas");
	[l.width, l.height] = [i.width, i.height], l.getContext("2d").putImageData(i, 0, 0);
	let u = await new Promise((e) => l.toBlob(e));
	if (!u) throw Error(e.id);
	let d = URL.createObjectURL(u), f = new Image();
	return f.src = d, await f.decode(), d;
}
var k = class e {
	made = /* @__PURE__ */ new Map();
	last = Promise.resolve();
	inUse;
	constructor(e) {
		this.inUse = e;
	}
	static key = (e, t) => `${e.id} ${t?.key ?? ""}`;
	get(t, n) {
		let r = e.key(t, n), i = this.made.get(r);
		if (i) return i;
		let a = this.last.then(() => {
			if (this.inUse(r)) return O(t, n);
			throw Error(`${r}: nobody shows it any more`);
		});
		this.last = a.catch(() => this.made.delete(r)), this.made.set(r, a);
		for (let [e, t] of this.made) {
			if (this.made.size <= 300) break;
			e === r || this.inUse(e) || (this.made.delete(e), t.then((e) => e.startsWith("blob:") && URL.revokeObjectURL(e), () => {}));
		}
		return a;
	}
}, A = 160, j = class {
	shown = /* @__PURE__ */ new Map();
	kind = "";
	order = "";
	drawn = /* @__PURE__ */ new Map();
	drawing = 0;
	wearing = () => null;
	wardrobe = new k((e) => !!this.group.querySelector(`image[data-is="${CSS.escape(e)}"]`));
	app;
	group;
	seen;
	constructor(e, t, n) {
		this.app = e, this.group = t, this.seen = n;
	}
	clear() {
		clearTimeout(this.drawing), this.group.replaceChildren(), this.shown.clear(), this.order = "";
	}
	draw() {
		let { app: t } = this, n = t.details[t.detail] ?? {}, r = t.zooming === "dynamic", a = `${t.detail} ${t.zooming}`;
		this.kind !== a && (this.clear(), this.kind = a), this.group.classList.toggle("is-dynamic", r);
		let o = r ? t.atlas.all("places").filter(([, e]) => e.kind === "village").map(([, e]) => [Number(e.x), Number(e.y)]) : [], s = t.pixel ? this.changes() : /* @__PURE__ */ new Map(), c = new Set(t.atlas.layouts().filter((e) => n[e] || s.has(e)));
		for (let [e, { el: t }] of this.shown) c.has(e) || (t.remove(), this.shown.delete(e));
		let l = !1;
		for (let a of c) {
			let c = s.get(a) ?? "", u = this.fresh(a, c)?.at ?? n[a] ?? this.guess(a), d = i(t.atlas, a, u), f = e(t.atlas, a), p = t.atlas.frame(a)?.space === "local", m = a.startsWith("unnamed-"), h = this.shown.get(a);
			if (!d || !f) {
				h?.el.remove(), this.shown.delete(a);
				continue;
			}
			let g = {
				...d,
				id: a,
				spot: f
			};
			if (r && p && !m && (g.size = y(f, o, u.size)), !h) {
				let e = document.createElementNS("http://www.w3.org/2000/svg", "g"), i = this.picture(), o = r && n[a]?.inside ? this.picture() : null;
				e.append(...o ? [o, i] : [i]), e.dataset.town = a, h = {
					town: g,
					village: m || t.atlas.get(`places/${a}`)?.kind === "village",
					el: e,
					image: i,
					inside: o,
					edits: c
				}, this.shown.set(a, h), l = !0;
			}
			Object.assign(h, {
				town: g,
				edits: c
			});
			let { at: [_, v], size: [b, x] } = g;
			h.el.setAttribute("transform", `translate(${_} ${v})`);
			for (let e of [h.image, h.inside]) {
				e?.style.setProperty("--least", String(g.least / b));
				for (let [t, n] of Object.entries({
					x: -b / 2,
					y: -x / 2,
					width: b,
					height: x
				})) e?.setAttribute(t, String(n));
			}
		}
		l && !r && this.group.append(...[...this.shown.values()].sort((e, t) => t.town.size[0] - e.town.size[0]).map((e) => e.el)), this.look();
	}
	picture() {
		let e = document.createElementNS("http://www.w3.org/2000/svg", "image");
		return e.addEventListener("load", () => e.classList.add("has-come"), { once: !0 }), e;
	}
	here() {
		let e = this.seen();
		return [...this.shown].filter(([t, { el: n, town: { at: [r, i], size: [a, o] } }]) => n.style.display !== "none" && r + a / 2 > e.x0 && r - a / 2 < e.x1 && i + o / 2 > e.y0 && i - o / 2 < e.y1 && !this.app.second.sides.some((e) => e.of === t && e.side === "outside")).map(([e, { town: { at: t, size: n } }]) => ({
			id: e,
			at: t,
			size: n
		}));
	}
	lies() {
		return [...this.shown.values()].map((e) => e.town);
	}
	closest(e) {
		return S(this.lies(), e) * g(innerWidth, innerHeight);
	}
	step({ at: e, k: t }, n, r, i) {
		let a = g(innerWidth, innerHeight), o = T(this.lies(), /^places\/(.+)/.exec(this.app.selected ?? "")?.[1] ?? null, [r / a, i / a], {
			at: e,
			k: t / a
		}, n);
		return {
			at: o.at,
			k: o.k * a
		};
	}
	look() {
		this.app.zooming === "dynamic" ? this.follow() : this.lie();
	}
	follow() {
		let { app: e } = this, t = this.seen(), n = t.k / g(innerWidth, innerHeight), r = Math.min(devicePixelRatio, 2), i = [], a;
		for (let [o, s] of this.shown) {
			let { at: [c, l], size: [u, d] } = s.town, f = _(s.village, n), p = f > 0 && c + u / 2 > t.x0 && c - u / 2 < t.x1 && l + d / 2 > t.y0 && l - d / 2 < t.y1;
			if (s.el.style.display = p ? "" : "none", !p) continue;
			i.push(s);
			let m = u * t.k * r > A * 1.25, h = this.fresh(o, s.edits), g = e.details[e.detail]?.[o], y = s.inside ? v(u, n) : 0;
			s.edits && !h && (a ??= o);
			for (let [n, i, a, o] of [[
				s.image,
				g?.file,
				h?.year,
				1 - y * y
			], [
				s.inside,
				g?.inside,
				h?.inside,
				y
			]]) n && (n.style.opacity = String(f * o), n.classList.toggle("is-dots", e.pixel && u * t.k * r >= 640), o && (a ? this.show(n, a, s) : i && this.open(n, i, m, s)));
		}
		let o = ({ town: { at: e } }) => Math.hypot(e[0] - (t.x0 + t.x1) / 2, e[1] - (t.y0 + t.y1) / 2), s = i.length ? i.reduce((e, t) => o(t) < o(e) ? t : e) : null, c = (e) => e.town.size[0] * (e === s ? .6 : 1);
		i.sort((e, t) => c(t) - c(e));
		let l = i.map((e) => e.town.id).join(" ");
		l !== this.order && (this.order = l, this.group.append(...i.map((e) => e.el))), clearTimeout(this.drawing), a && (this.drawing = window.setTimeout(() => this.redraw(a), 600));
	}
	lie() {
		let { app: e } = this, t = this.seen(), n = Math.min(devicePixelRatio, 2), r;
		for (let [i, a] of this.shown) {
			let { at: [o, s], size: [c, l], least: u } = a.town, d = Math.max(1, u / (c * t.k)), [f, p] = [c * d / 2, l * d / 2];
			if (o + f < t.x0 || o - f > t.x1 || s + p < t.y0 || s - p > t.y1) continue;
			let m = c * d * t.k * n > A * 1.25, h = this.fresh(i, a.edits), g = e.details[e.detail]?.[i]?.file;
			h ? this.show(a.image, h.year, a) : (a.edits && (m || !g) && (r ??= i), g && this.open(a.image, g, m, a));
		}
		clearTimeout(this.drawing), r && (this.drawing = window.setTimeout(() => this.redraw(r), 600));
	}
	open(e, t, n, r) {
		let i = n || e.dataset.of === t, a = this.app.details[this.app.detail]?.[r.town.id];
		i && (e.dataset.of = t);
		let o = E(`${this.app.base}/data/${t}`, !i);
		a?.year && e === r.image ? this.show(e, o, r) : e.getAttribute("href") !== o.id && (delete e.dataset.is, e.setAttribute("href", o.id));
	}
	show(e, t, n) {
		let r = e === n.inside ? null : this.wearing(n.town.spot), i = k.key(t, r);
		e.dataset.is !== i && (e.dataset.is = i, this.wardrobe.get(t, r).then((t) => {
			e.dataset.is === i && e.setAttribute("href", t);
		}, () => {
			e.dataset.is === i && (delete e.dataset.is, t.href && !e.hasAttribute("href") && e.setAttribute("href", t.href("summer")));
		}));
	}
	changes() {
		let e = /* @__PURE__ */ new Map(), { detail: t } = this.app, n = t === "pixel" ? {} : this.app.details[t];
		for (let t of this.app.atlas.changes()) {
			let r = /^layout:([^/]+)\//.exec(t.key)?.[1];
			r && (!n[r] || n[r].stand) && e.set(r, `${e.get(r) ?? ""}${JSON.stringify(t)}`);
		}
		return e;
	}
	fresh(e, t) {
		let n = this.drawn.get(e);
		return t && n?.edits === t ? n : void 0;
	}
	guess(e) {
		let [t, n, r] = this.app.atlas.frame(e)?.bounds ?? [
			0,
			0,
			640
		];
		return {
			from: [t, n],
			scale: 640 / (r - t),
			size: [640, 400]
		};
	}
	async redraw(e) {
		let n = this.shown.get(e), r = n?.edits;
		if (!n || !r) return;
		let i = this.app.second.sides.find((t) => t.of === e && t.side === "outside"), { drawTown: a } = await import("./pixel-art-BvRk9kiK.js"), { picture: o, from: s, scale: c } = await a(this.app, e, i), l = (n, { picture: i }) => D(`${e} ${n} ${r}`, i, (e, n) => t(e, n, i.w, i.h)), u = i ? this.app.details.pixel?.[e] : {
			from: s,
			scale: c,
			size: [o.w, o.h]
		};
		if (!u || this.shown.get(e)?.edits !== r) return;
		let d = n.inside ? l("inside", await a(this.app, e)) : void 0;
		this.shown.get(e)?.edits === r && (this.drawn.set(e, {
			edits: r,
			year: l("outside", { picture: o }),
			inside: d,
			at: u
		}), this.draw());
	}
};
export { j as DetailLayer };
