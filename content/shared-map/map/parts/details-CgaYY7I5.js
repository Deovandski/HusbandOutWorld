import { n as e, t } from "./loading-u0N_SVot.js";
import { E as n, _ as r, v as i, y as a } from "./words-DE5xpdtG.js";
import { a as o, i as s, n as c, o as l, r as u, t as d } from "./zoom-Bn-V5hsa.js";
import { r as f } from "./canvas-9Pxi7wnr.js";
import { i as p, r as m } from "./seasons-ClKswL9D.js";
function h(e, { w: t, h: n, layers: r, things: i }, a = () => 1) {
	let o = (e, r = !1) => {
		let i = new ImageData(t, n);
		for (let n = 0; n < e.length; n++) {
			let o = r ? e[n] * 65793 : e[n];
			i.data.set([
				o >> 16,
				o >> 8 & 255,
				o & 255,
				255 * a(n % t, Math.floor(n / t))
			], n * 4);
		}
		return i;
	};
	return {
		id: e,
		get: (e) => Promise.resolve(e === "turn" ? i ? o(p(i), !0) : void 0 : o(r[f.indexOf(e)] ?? r[0]))
	};
}
async function g(e, t) {
	let n = t?.to ?? "summer", r = t?.from ?? "summer";
	if (e.href && r === n && !t?.cover) {
		let t = e.href(n), r = new Image();
		return r.src = t, await r.decode(), t;
	}
	let [i, a, o, s] = await Promise.all([
		e.get(r),
		r === n ? void 0 : e.get(n),
		e.get("turn"),
		t?.cover ? e.get("snow") : void 0
	]);
	t && m({
		from: i.data,
		to: (a ?? i).data,
		turn: o?.data,
		snow: s?.data
	}, i.width, t);
	let c = document.createElement("canvas");
	[c.width, c.height] = [i.width, i.height], c.getContext("2d").putImageData(i, 0, 0);
	let l = await new Promise((e) => c.toBlob(e));
	if (!l) throw Error(e.id);
	let u = URL.createObjectURL(l), d = new Image();
	return d.src = u, await d.decode(), u;
}
var _ = class e {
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
			if (this.inUse(r)) return g(t, n);
			throw Error(`${r}: nobody shows it any more`);
		});
		this.last = a.catch(() => this.made.delete(r)), this.made.set(r, a);
		for (let [e, t] of this.made) {
			if (this.made.size <= 300) break;
			e === r || this.inUse(e) || (this.made.delete(e), t.then((e) => e.startsWith("blob:") && URL.revokeObjectURL(e), () => {}));
		}
		return a;
	}
}, 
// src/scripts/atlas/details.ts
v = 160, y = class {
	shown = /* @__PURE__ */ new Map();
	kind = "";
	order = "";
	drawn = /* @__PURE__ */ new Map();
	drawing = 0;
	wearing = () => null;
	wardrobe = new _((e) => !!this.group.querySelector(`image[data-is="${CSS.escape(e)}"]`));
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
		let { app: e } = this, t = e.details[e.detail] ?? {}, r = e.zooming === "dynamic", i = `${e.detail} ${e.zooming}`;
		this.kind !== i && (this.clear(), this.kind = i), this.group.classList.toggle("is-dynamic", r);
		let o = r ? e.atlas.all("places").filter(([, e]) => e.kind === "village").map(([, e]) => [Number(e.x), Number(e.y)]) : [], s = e.pixel ? this.changes() : /* @__PURE__ */ new Map(), l = new Set(e.atlas.layouts().filter((e) => t[e] || s.has(e)));
		for (let [e, { el: t }] of this.shown) l.has(e) || (t.remove(), this.shown.delete(e));
		let u = !1;
		for (let i of l) {
			let l = s.get(i) ?? "", d = this.fresh(i, l)?.at ?? t[i] ?? this.guess(i), f = a(e.atlas, i, d), p = n(e.atlas, i), m = e.atlas.frame(i)?.space === "local", h = i.startsWith("unnamed-"), g = this.shown.get(i);
			if (!f || !p) {
				g?.el.remove(), this.shown.delete(i);
				continue;
			}
			let _ = {
				...f,
				id: i,
				spot: p
			};
			if (r && m && !h && (_.size = c(p, o, d.size)), !g) {
				let n = document.createElementNS("http://www.w3.org/2000/svg", "g"), a = this.picture(), o = r && t[i]?.inside ? this.picture() : null;
				n.append(...o ? [o, a] : [a]), n.dataset.town = i, g = {
					town: _,
					village: h || e.atlas.get(`places/${i}`)?.kind === "village",
					el: n,
					image: a,
					inside: o,
					edits: l
				}, this.shown.set(i, g), u = !0;
			}
			Object.assign(g, {
				town: _,
				edits: l
			});
			let { at: [v, y], size: [b, x] } = _;
			g.el.setAttribute("transform", `translate(${v} ${y})`);
			for (let e of [g.image, g.inside]) {
				e?.style.setProperty("--least", String(_.least / b));
				for (let [t, n] of Object.entries({
					x: -b / 2,
					y: -x / 2,
					width: b,
					height: x
				})) e?.setAttribute(t, String(n));
			}
		}
		u && !r && this.group.append(...[...this.shown.values()].sort((e, t) => t.town.size[0] - e.town.size[0]).map((e) => e.el)), this.look();
	}
	picture() {
		let e = document.createElementNS("http://www.w3.org/2000/svg", "image");
		return e.addEventListener("load", () => {
			e.classList.add("has-come"), e.classList.remove("is-missing");
		}), e.addEventListener("error", () => e.classList.add("is-missing")), e;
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
		return d(this.lies(), e) * u(innerWidth, innerHeight);
	}
	step({ at: e, k: t }, n, r, i) {
		let a = u(innerWidth, innerHeight), o = l(this.lies(), /^places\/(.+)/.exec(this.app.selected ?? "")?.[1] ?? null, [r / a, i / a], {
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
		let { app: e } = this, t = this.seen(), n = t.k / u(innerWidth, innerHeight), r = Math.min(devicePixelRatio, 2), i = [], a;
		for (let [c, l] of this.shown) {
			let { at: [u, d], size: [f, p] } = l.town, m = o(l.village, n), h = m > 0 && u + f / 2 > t.x0 && u - f / 2 < t.x1 && d + p / 2 > t.y0 && d - p / 2 < t.y1;
			if (l.el.style.display = h ? "" : "none", !h) continue;
			i.push(l);
			let g = f * t.k * r > v * 1.25, _ = this.fresh(c, l.edits), y = e.details[e.detail]?.[c], b = l.inside ? s(f, n) : 0;
			l.edits && !_ && (a ??= c);
			for (let [n, i, a, o] of [[
				l.image,
				y?.file,
				_?.year,
				1 - b * b
			], [
				l.inside,
				y?.inside,
				_?.inside,
				b
			]]) n && (n.style.opacity = String(m * o), n.classList.toggle("is-dots", e.pixel && f * t.k * r >= 640), o && (a ? this.show(n, a, l) : i && this.open(n, i, g, l)));
		}
		let c = ({ town: { at: e } }) => Math.hypot(e[0] - (t.x0 + t.x1) / 2, e[1] - (t.y0 + t.y1) / 2), l = i.length ? i.reduce((e, t) => c(t) < c(e) ? t : e) : null, d = (e) => e.town.size[0] * (e === l ? .6 : 1);
		i.sort((e, t) => d(t) - d(e));
		let f = i.map((e) => e.town.id).join(" ");
		f !== this.order && (this.order = f, this.group.append(...i.map((e) => e.el))), clearTimeout(this.drawing), a && (this.drawing = window.setTimeout(() => this.redraw(a), 600));
	}
	lie() {
		let { app: e } = this, t = this.seen(), n = Math.min(devicePixelRatio, 2), r;
		for (let [i, a] of this.shown) {
			let { at: [o, s], size: [c, l], least: u } = a.town, d = Math.max(1, u / (c * t.k)), [f, p] = [c * d / 2, l * d / 2];
			if (o + f < t.x0 || o - f > t.x1 || s + p < t.y0 || s - p > t.y1) continue;
			let m = c * d * t.k * n > v * 1.25, h = this.fresh(i, a.edits), g = e.details[e.detail]?.[i]?.file;
			h ? this.show(a.image, h.year, a) : (a.edits && (m || !g) && (r ??= i), g && this.open(a.image, g, m, a));
		}
		clearTimeout(this.drawing), r && (this.drawing = window.setTimeout(() => this.redraw(r), 600));
	}
	open(t, n, r, a) {
		let o = r || t.dataset.of === n, s = this.app.details[this.app.detail]?.[a.town.id];
		o && (t.dataset.of = n);
		let c = (
		// src/scripts/atlas/town-year.ts
		function(e, t) {
			let n = (n) => `${i(e, n)}${t ? "-small" : ""}.webp`;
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
		})(`${this.app.base}/data/${n}`, !o);
		s?.year && t === a.image ? this.show(t, c, a) : t.getAttribute("href") !== c.id && (delete t.dataset.is, e("the towns", c.id), t.setAttribute("href", c.id));
	}
	show(e, n, r) {
		let i = e === r.inside ? null : this.wearing(r.town.spot), a = _.key(n, i);
		if (e.dataset.is === a) return;
		e.dataset.is = a;
		let o = this.wardrobe.get(n, i);
		n.href && t("the towns", o, `${n.id} ${i?.from} ${i?.to} ${!!i?.cover}`), o.then((t) => {
			e.dataset.is === a && e.setAttribute("href", t);
		}, () => {
			e.dataset.is === a && (delete e.dataset.is, n.href && !e.hasAttribute("href") && e.setAttribute("href", n.href("summer")));
		});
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
		let t = this.shown.get(e), n = t?.edits;
		if (!t || !n) return;
		let i = this.app.second.sides.find((t) => t.of === e && t.side === "outside"), { drawTown: a } = await import("./pixel-art-BvRk9kiK.js"), { picture: o, from: s, scale: c } = await a(this.app, e, i), l = (t, { picture: i }) => h(`${e} ${t} ${n}`, i, (e, t) => r(e, t, i.w, i.h)), u = i ? this.app.details.pixel?.[e] : {
			from: s,
			scale: c,
			size: [o.w, o.h]
		};
		if (!u || this.shown.get(e)?.edits !== n) return;
		let d = t.inside ? l("inside", await a(this.app, e)) : void 0;
		this.shown.get(e)?.edits === n && (this.drawn.set(e, {
			edits: n,
			year: l("outside", { picture: o }),
			inside: d,
			at: u
		}), this.draw());
	}
};
export { y as DetailLayer };
