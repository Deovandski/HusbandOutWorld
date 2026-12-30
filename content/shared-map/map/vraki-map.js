import { A as e, C as t, D as n, E as r, N as i, a, b as o, c as s, i as c, j as l, k as u, l as d, o as f, r as p, s as m, t as h, v as g, w as _, x as v, y, z as b } from "./parts/words-BPOQKKI2.js";
import { a as x, c as ee, i as te, o as ne, r as S } from "./parts/regions-CAviz982.js";
import { n as C, t as w } from "./parts/loading-u0N_SVot.js";
import { a as T, c as E, d as D, f as O, n as k, o as A, p as re, r as ie, s as j, t as M, u as N } from "./parts/draw-CCs4t02M.js";
import { n as P } from "./parts/grounds-BgoogEIp.js";
import { t as F } from "./parts/scene-DiO_Ilxi.js";
import { a as ae, t as oe } from "./parts/clock-CumEJLiV.js";
// src/atlas/layer-groups.ts
var I = [
	{
		id: "places",
		title: "Places"
	},
	{
		id: "ways",
		title: "Roads and travel"
	},
	{
		id: "colour",
		title: "Colours over the map"
	},
	{
		id: "moves",
		title: "What moves"
	},
	{
		id: "sky",
		title: "Seasons, sky and time"
	}
], L = (e) => o.filter((t) => t.group === e);
L("colour").map((e) => e.id), o.filter((e) => !e.off).map((e) => e.id);
// src/components/reusable/pan-zoom.ts
var se = 5, R = 500, z = () => matchMedia("(prefers-reduced-motion: reduce)").matches, B = class {
	view = {
		x: 0,
		y: 0,
		k: 1
	};
	svg;
	options;
	fingers = /* @__PURE__ */ new Map();
	press = null;
	pinch = 0;
	holding = 0;
	held = !1;
	flight = null;
	frame = 0;
	constructor(e, t) {
		this.svg = e, this.options = t, e.style.touchAction = "none", e.addEventListener("pointerdown", (e) => this.down(e)), e.addEventListener("pointermove", (e) => this.move(e)), e.addEventListener("pointerup", (e) => this.up(e, !1)), e.addEventListener("pointercancel", (e) => this.up(e, !0)), e.addEventListener("contextmenu", (e) => {
			(this.held && this.fingers.size > 0 || t.hold?.(this.toDrawing(this.spot(e)), e.target)) && (e.preventDefault(), this.letGo());
		}), e.addEventListener("pointerleave", () => t.hover?.(null)), e.addEventListener("wheel", (e) => {
			(e.ctrlKey || e.metaKey || t.wheel?.() !== !1) && (e.preventDefault(), this.flight = null, this.zoomBy(Math.exp(-e.deltaY * (e.deltaMode ? .05 : e.ctrlKey ? .01 : .0016)), this.spot(e)));
		}, { passive: !1 }), e.addEventListener("keydown", (e) => this.key(e));
		let n = [0, 0];
		new ResizeObserver(() => {
			let { width: t, height: r } = e.getBoundingClientRect(), [i, a] = n;
			n = [t, r], i && a && t && r && this.set({
				...this.view,
				x: this.view.x + (t - i) / 2,
				y: this.view.y + (r - a) / 2
			});
		}).observe(e);
	}
	setBounds(e, t) {
		this.options.bounds = e, this.options.home = t;
	}
	toDrawing([e, t]) {
		return [(e - this.view.x) / this.view.k, (t - this.view.y) / this.view.k];
	}
	fit() {
		this.show(this.options.home ?? this.options.bounds, .08);
	}
	part() {
		let { width: e, height: t } = this.svg.getBoundingClientRect();
		return [...this.toDrawing([0, 0]), ...this.toDrawing([e, t])];
	}
	get goal() {
		let { width: e, height: t } = this.svg.getBoundingClientRect();
		return this.flight ? {
			at: this.flight.to,
			k: this.flight.toK
		} : {
			at: this.toDrawing([e / 2, t / 2]),
			k: this.view.k
		};
	}
	jump({ at: e, k: t }) {
		this.flight = null, this.look(e, this.limit(t, null));
	}
	glide(e, t, n) {
		let { at: r, k: i } = this.goal, a = this.limit(t, null);
		if (z()) {
			this.flight = null, this.look(e, a), n?.();
			return;
		}
		let o = this.flight ? this.now() : {
			at: r,
			k: i
		};
		this.flight = {
			from: o.at,
			k: o.k,
			to: e,
			toK: a,
			start: performance.now(),
			done: n
		}, this.run();
	}
	now() {
		let { width: e, height: t } = this.svg.getBoundingClientRect();
		return {
			at: this.toDrawing([e / 2, t / 2]),
			k: this.view.k
		};
	}
	look([e, t], n) {
		let { width: r, height: i } = this.svg.getBoundingClientRect();
		this.set({
			k: n,
			x: r / 2 - e * n,
			y: i / 2 - t * n
		});
	}
	run(e = performance.now()) {
		this.frame ||= requestAnimationFrame((t) => {
			this.frame = 0;
			let n = this.flight;
			if (n) {
				let e = Math.min(1, Math.max(0, (t - n.start) / 550)), r = e * e * (3 - 2 * e), i = Math.exp(Math.log(n.k) * (1 - r) + Math.log(n.toK) * r), a = e === 1 ? 1 : Math.abs(n.toK / n.k - 1) > .01 ? 1 - (1 / i - 1 / n.toK) / (1 / n.k - 1 / n.toK) : r;
				e === 1 && (this.flight = null), this.look([n.from[0] + (n.to[0] - n.from[0]) * a, n.from[1] + (n.to[1] - n.from[1]) * a], i), this.flight ? this.run(t) : n.done?.();
				return;
			}
			let r = this.over();
			r !== null && (this.look(this.now().at, z() ? r : Math.max(r, this.view.k * Math.exp(-4 * Math.min(100, Math.max(0, t - e)) / 1e3))), this.run(t));
		});
	}
	over() {
		let e = this.fingers.size || this.flight ? null : this.options.closest?.(this.part()) ?? null;
		return e !== null && this.view.k > e * 1.001 ? e : null;
	}
	settle() {
		this.over() !== null && this.run();
	}
	show([e, t, n, r], i = .15) {
		let { width: a, height: o } = this.svg.getBoundingClientRect();
		if (!a || !o) return;
		let s = this.limit(Math.min(a / Math.max(n - e, 1e-6), o / Math.max(r - t, 1e-6)) * (1 - i), [
			e,
			t,
			n,
			r
		], 0);
		this.flight = null, this.set({
			k: s,
			x: a / 2 - (e + n) / 2 * s,
			y: o / 2 - (t + r) / 2 * s
		});
	}
	zoomBy(e, t) {
		let { width: n, height: r } = this.svg.getBoundingClientRect(), [i, a] = t ?? [n / 2, r / 2], o = this.limit(this.view.k * e), [s, c] = this.toDrawing([i, a]);
		this.set({
			k: o,
			x: i - s * o,
			y: a - c * o
		});
	}
	whole() {
		let { width: e, height: t } = this.svg.getBoundingClientRect(), [n, r, i, a] = this.options.bounds;
		return Math.min(e / (i - n), t / (a - r)) || 1;
	}
	limit(e, t = this.part(), n = this.view.k) {
		let r = this.whole(), i = t && this.options.closest?.(t);
		return Math.min(Math.max(i ? Math.min(e, Math.max(i, n)) : e, r * .6), r * (this.options.maxZoom ?? 60));
	}
	set(e) {
		let { width: t, height: n } = this.svg.getBoundingClientRect(), [r, i, a, o] = this.options.bounds, s = (t, n, r, i) => Math.min(Math.max(t, n / 2 - i * e.k), n / 2 - r * e.k);
		this.view = {
			k: e.k,
			x: s(e.x, t, r, a),
			y: s(e.y, n, i, o)
		}, this.svg.querySelector("g")?.setAttribute("transform", `translate(${this.view.x} ${this.view.y}) scale(${this.view.k})`), this.svg.style.setProperty("--inv", String(1 / this.view.k)), this.options.onview?.(this.view), this.settle();
	}
	spot(e) {
		let t = this.svg.getBoundingClientRect();
		return [e.clientX - t.left, e.clientY - t.top];
	}
	spread() {
		let [e, t] = [...this.fingers.values()];
		return Math.hypot(e[0] - t[0], e[1] - t[1]);
	}
	middle() {
		let [e, t] = [...this.fingers.values()];
		return [(e[0] + t[0]) / 2, (e[1] + t[1]) / 2];
	}
	down(e) {
		if (e.button > 0) return;
		this.flight = null, this.held = !1;
		let t = this.spot(e), n = e.target;
		this.fingers.set(e.pointerId, t);
		try {
			this.svg.setPointerCapture(e.pointerId);
		} catch {}
		this.fingers.size === 1 && (this.press = {
			at: t,
			target: n,
			moved: !1,
			drag: this.options.grab?.(this.toDrawing(t), n) ?? null
		}), clearTimeout(this.holding), this.fingers.size === 1 && this.options.hold && (this.holding = window.setTimeout(() => {
			this.press && !this.press.moved && this.options.hold(this.toDrawing(t), n) && this.letGo();
		}, R)), this.fingers.size === 2 && (this.press?.drag?.cancel(), this.press = null, this.pinch = this.spread());
	}
	letGo() {
		this.held = !0, clearTimeout(this.holding), this.press?.drag?.cancel(), this.press = null;
	}
	move(e) {
		let t = this.spot(e), n = this.fingers.get(e.pointerId);
		if (this.options.hover?.(this.toDrawing(t)), n) {
			if (this.fingers.size === 2) {
				let n = this.middle();
				this.fingers.set(e.pointerId, t);
				let r = this.middle(), i = this.spread();
				this.set({
					...this.view,
					x: this.view.x + r[0] - n[0],
					y: this.view.y + r[1] - n[1]
				}), this.pinch && this.zoomBy(i / this.pinch, r), this.pinch = i;
			} else this.press ? !this.press.moved && Math.hypot(t[0] - this.press.at[0], t[1] - this.press.at[1]) < se || (this.press.moved = !0, this.press.drag ? this.press.drag.move(this.toDrawing(t)) : this.set({
				...this.view,
				x: this.view.x + t[0] - n[0],
				y: this.view.y + t[1] - n[1]
			}), this.fingers.set(e.pointerId, t)) : this.fingers.set(e.pointerId, t);
		}
	}
	up(e, t) {
		if (!this.fingers.delete(e.pointerId)) return;
		clearTimeout(this.holding), this.pinch = 0, this.settle();
		let n = this.press;
		if (this.press = null, !n || this.fingers.size) return;
		let r = this.toDrawing(this.spot(e));
		t ? n.drag?.cancel() : n.moved ? n.drag?.end(r) : (n.drag?.cancel(), this.options.tap?.(this.toDrawing(n.at), n.target));
	}
	key(e) {
		if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey) return;
		let t = {
			ArrowLeft: [60, 0],
			ArrowRight: [-60, 0],
			ArrowUp: [0, 60],
			ArrowDown: [0, -60]
		}, n = e.key === "+" || e.key === "=";
		if (t[e.key] && (this.flight = null), n || e.key === "-") this.options.step?.(n) || this.zoomBy(n ? 1.4 : 1 / 1.4);
		else if (e.key === "0") this.fit();
		else if (t[e.key]) this.set({
			...this.view,
			x: this.view.x + t[e.key][0],
			y: this.view.y + t[e.key][1]
		});
		else return;
		e.preventDefault();
	}
}, ce = 1e-9, le = [
	"water",
	"economy",
	"lands",
	"creatures",
	"measures"
], ue = class {
	app;
	svg;
	ground = document.createElementNS("http://www.w3.org/2000/svg", "svg");
	stage;
	groups = {};
	shown = "";
	tiles = /* @__PURE__ */ new Set();
	ages = null;
	perils = null;
	regions = null;
	shops = null;
	mail = null;
	marked = {
		ringed: /* @__PURE__ */ new Set(),
		done: /* @__PURE__ */ new Set()
	};
	painting = 0;
	towns = null;
	life = null;
	lampsAt = null;
	weathers = {};
	raining = null;
	clearUp = null;
	left = null;
	landing = !1;
	hands = null;
	daylight = null;
	widgets = null;
	wearSeason = null;
	seasons = null;
	onhover = () => {};
	onpress = () => {};
	onstep = () => {};
	onmove = () => {};
	constructor(e, t) {
		this.svg = e, this.app = t, e.innerHTML = "<g></g>", this.ground.innerHTML = "<g></g>", this.ground.setAttribute("class", "atlas__ground"), this.ground.setAttribute("aria-hidden", "true"), e.before(this.ground);
		for (let t of [
			"art",
			"details",
			"names",
			"banners",
			"zones",
			...le,
			"factions",
			"danger",
			"districts",
			"layout",
			"small-roads",
			"roads",
			"mail-ways",
			"trip",
			"landmarks",
			"shops",
			"unnamed",
			"villages",
			"pois",
			"cities",
			"signs",
			"flags",
			"notes",
			"handles",
			"draft"
		]) {
			let n = document.createElementNS("http://www.w3.org/2000/svg", "g");
			n.setAttribute("class", `layer layer--${t}`), ([
				"art",
				"details",
				"banners"
			].includes(t) ? this.ground : e).firstElementChild.append(n), this.groups[t] = n;
		}
		this.stage = new B(e, {
			bounds: [
				0,
				0,
				4e3,
				2e3
			],
			maxZoom: 120,
			tap: (e, t) => this.tap(e, t),
			grab: (e, t) => this.hands?.grab(e, t),
			hold: (e) => this.hands?.hold(e) ?? !1,
			hover: (e) => this.onhover(e),
			onview: () => this.zoomed(),
			closest: (e) => this.dynamic()?.closest(e) ?? null,
			step: (e) => this.step(e),
			wheel: t.guest?.wheel
		});
	}
	draw() {
		let { app: e, groups: t } = this, n = {
			selected: e.selected,
			year: e.year,
			zoneBy: e.zoneBy,
			districts: !e.hidden.has("districts"),
			ways: e.detail === "none" ? void 0 : e.ways
		}, r = e.view === "world", i = `${e.view}${e.side ? ` ${e.side}` : ""}|${e.background}|${e.view === "world" ? "" : e.detail}|${JSON.stringify(e.atlas.frame(e.view)?.bounds ?? "")}`;
		i !== this.shown && this.drawArt(i), this.paint();
		let a = (n, r) => {
			t[n].innerHTML = e.hidden.has(n) ? "" : r();
		};
		r && !e.hidden.has("banners") ? t.banners.innerHTML ||= A(e, "pictures/world-map-banners.webp", e.world.size) : t.banners.innerHTML = "", this.svg.classList.toggle("all-numbers", !e.hidden.has("numbers")), a("zones", () => r ? O(e.atlas, n) : "");
		let o = r ? this.regions?.(e) : void 0;
		for (let e of le) a(e, () => o?.[e] ?? "");
		a("factions", () => r ? this.ages?.factions(e) ?? "" : ""), a("danger", () => r ? this.perils?.(e) ?? "" : ""), a("districts", () => r ? M(e.atlas) : ""), t.flags.innerHTML = r && !e.hidden.has("factions") ? this.ages?.flags(e) ?? "" : "", a("roads", () => this.onWorldMap() ? N(e.atlas, e.world, e.travel, n, e.view) : ""), a("mail-ways", () => r ? this.mail?.() ?? "" : ""), a("shops", () => r ? this.shops?.(e) ?? "" : ""), a("small-roads", () => this.onWorldMap() ? D(e.atlas, e.world) : "");
		let s = r ? j(e.atlas, n, e.second) : {};
		for (let e of [
			"cities",
			"villages",
			"pois",
			"landmarks",
			"unnamed"
		]) a(e, () => s[e] ?? "");
		t.layout.innerHTML = r || e.side ? "" : ie(e.atlas, e.view, n, e.second), a("notes", () => e.side ? "" : T(e.atlas, e.view, n)), this.svg.classList.toggle("in-layout", !r), this.svg.classList.toggle("is-armed", !!e.armed), this.svg.classList.toggle("has-factions", !e.hidden.has("factions")), this.svg.classList.toggle("has-danger", !e.hidden.has("danger")), this.svg.classList.toggle("is-picking", e.picking);
		for (let e of [this.groups.factions, this.groups.danger]) {
			let t = e.querySelector("path.is-chosen, circle.is-chosen"), n = e.querySelector(".peril");
			t && e.insertBefore(t, n);
		}
		let c = this.svg.querySelector(".is-selected[data-key]"), l = c?.classList.contains("part--district") && this.svg.querySelectorAll(".part--district");
		l ? l[l.length - 1].after(c) : c?.parentElement?.append(c), this.hands?.draw(), this.mark(), this.drawLife();
	}
	marks({ ringed: e, done: t }) {
		e && (this.marked.ringed = new Set([...e].map(String))), t && (this.marked.done = new Set([...t].map(String))), this.mark();
	}
	mark() {
		for (let e of this.svg.querySelectorAll(".pin--circle, .peril")) {
			let t = (e.dataset.key ?? e.dataset.ground ?? "").slice(8);
			e.classList.toggle("is-ringed", this.marked.ringed.has(t)), e.classList.toggle("is-done", this.marked.done.has(t));
		}
	}
	paint() {
		let { app: e } = this, t = e.view, n = this.groups.art.querySelector(".pixel-art");
		clearTimeout(this.painting), this.svg.classList.toggle("on-pixel-art", t !== "world" && e.pixel), this.drawTowns(), t === "world" || !e.pixel ? (n?.remove(), this.groups.names.innerHTML = "") : this.painting = window.setTimeout(async () => {
			let { showPixelArt: n, wearSeason: r } = await w("this place", import("./parts/pixel-art-BvRk9kiK.js"));
			this.wearSeason = () => void r(this.wearing()), await n(e, t, this.groups.art, this.groups.names, () => this.wearing()), this.life?.look();
		}, n ? 600 : 0);
	}
	drawLife() {
		this.life ? (this.life.draw(), this.drawWeather(), this.drawDay(), this.drawSeasons()) : this.app.guest && v.every((e) => this.app.hidden.has(e)) || w("what moves", import("./parts/life-B-a3Y21z.js")).then(({ LifeLayer: e, lampsAt: t }) => {
			this.life || (this.lampsAt = t, this.life = new e(this.app, this.ground, () => this.seen(), () => this.lying()), this.life.draw(), this.drawWeather(), this.drawDay(), this.drawSeasons());
		}, () => {});
	}
	drawWeather() {
		let { app: e, life: t, weathers: n } = this, r = e.hidden.has("weather") ? null : e.weather;
		if (this.raining !== r && (this.clearUp?.(), this.clearUp = null, this.raining && n[this.raining]?.hide(), this.raining = r), !r || this.clearUp || !t) return;
		let i = n[r];
		if (i) {
			this.clearUp = t.add(i);
			return;
		}
		let a = this.svg.parentElement.querySelector(".atlas__clock"), o = r === "full" ? import("./parts/sky-B1h-qDXg.js").then(({ Weathers: t }) => n.full ??= new t(e, a)) : import("./parts/light-weather-BeCJ7WBZ.js").then(({ LightWeather: t }) => n.light ??= new t(e, a, this.groups.signs, () => this.lying()));
		w("the weather", o).then(() => this.drawWeather(), () => {});
	}
	drawDay() {
		let { app: e } = this, t = this.life, n = (...t) => t.some((t) => !e.hidden.has(t)), r = (e, n) => {
			n ? e.stop ??= t.add(e.painter) : (e.stop?.(), e.stop = null);
		}, i = () => {};
		if (this.daylight ? r(this.daylight, n("daylight")) : n("daylight") && w("day and night", import("./parts/daylight-CO899ac4.js")).then(({ Daylight: t }) => {
			this.daylight ??= {
				painter: new t(e, (e) => this.lamps(e)),
				stop: null
			}, r(this.daylight, n("daylight"));
		}, i), this.widgets) {
			let { painter: e } = this.widgets;
			r(this.widgets, n("bahyum-meter", "time-keeper")), e.draw(n("bahyum-meter", "time-keeper")), t.look();
		} else n("bahyum-meter", "time-keeper") && w("the Time Keeper", import("./parts/widgets-BvRk9kiK.js")).then(({ Widgets: n }) => {
			if (this.widgets) return;
			let r = new n(e, this.svg.parentElement.querySelector(".atlas__foot"), () => this.lying());
			r.onready = () => t.look(), this.widgets = {
				painter: r,
				stop: null
			}, this.drawDay();
		}, i);
	}
	drawSeasons() {
		let { app: e } = this, t = this.life, n = !e.hidden.has("seasons");
		if (this.seasons) this.ground.querySelector(".the-map") || this.seasons.painter.leave(), n ? this.seasons.stop ??= t.add(this.seasons.painter) : this.seasons.stop && (this.seasons.stop(), this.seasons.stop = null, this.seasons.painter.hide());
		else {
			if (!n || e.background !== "plain" && e.view === "world") return;
			w("the seasons", import("./parts/seasons-CVLlkbWu.js")).then(({ Seasons: n }) => {
				if (this.seasons) return;
				let r = new n(e, this.ground);
				r.onready = () => t.look(), r.onwear = () => {
					this.towns?.look(), this.wearSeason?.();
				}, this.seasons = {
					painter: r,
					stop: null
				}, this.drawSeasons();
			}, () => {});
		}
	}
	wearing() {
		let { spot: e } = F(this.app);
		return (e && this.seasons?.painter.wears(e)) ?? null;
	}
	lamps(e) {
		let { side: t } = this.app;
		return t ? this.lampsAt?.(P.get(t) ?? [], [-e.x0 * e.k, -e.y0 * e.k], e.k, this.svg) ?? [] : this.life.lamps(e);
	}
	seen() {
		let { width: e, height: t } = this.svg.getBoundingClientRect(), [n, r] = this.stage.toDrawing([0, 0]), [i, a] = this.stage.toDrawing([e, t]);
		return {
			x0: n,
			y0: r,
			x1: i,
			y1: a,
			k: this.stage.view.k
		};
	}
	lying() {
		let { app: e } = this, { view: t, detail: n } = e;
		if (n === "none" || e.side) return [];
		if (t === "world") return this.towns?.here() ?? [];
		let r = e.details[n]?.[t];
		if (!r) return [];
		let i = [r.size[0] / r.scale, r.size[1] / r.scale];
		return [{
			id: t,
			at: [r.from[0] + i[0] / 2, r.from[1] + i[1] / 2],
			size: i
		}];
	}
	drawTowns() {
		let { app: e } = this;
		e.view !== "world" || e.detail === "none" ? this.towns?.clear() : this.towns ? (this.towns.draw(), this.stage.settle()) : w("the towns", import("./parts/details-B7ePOCsq.js")).then(({ DetailLayer: t }) => {
			this.towns ??= new t(e, this.groups.details, () => this.seen()), this.towns.wearing = (e) => this.seasons?.painter.wears(e) ?? null, this.drawTowns();
		}, () => e.say("The pictures of the cities could not be loaded. Check your connection and reload the page."));
	}
	onWorldMap() {
		return this.app.view === "world" || !this.app.side && this.app.atlas.frame(this.app.view)?.space === "world";
	}
	drawArt(e) {
		let { app: t } = this, n = this.shown.split("|")[0] === e.split("|")[0], i = t.view === "world" ? void 0 : t.atlas.frame(t.view), a = this.groups.art, o = this.shown.split(/[ |]/)[0];
		o === "world" && t.view !== "world" && !this.landing && (this.left = this.stage.goal), this.landing = !1, this.shown = e, this.tiles.clear(), a.innerHTML = "", this.groups.names.innerHTML = "";
		let s = [
			0,
			0,
			t.world.size[0],
			t.world.size[1]
		], c = i?.bounds;
		if (t.side) {
			let [e, n] = t.second.sides.find((e) => e.id === t.side)?.size ?? [640, 400];
			s = [
				-e / 4,
				-n / 4,
				e * 1.25,
				n * 1.25
			], c = [
				0,
				0,
				e,
				n
			], a.innerHTML = `<rect class="blank" x="${-e / 4}" y="${-n / 4}" width="${e * 1.5}" height="${n * 1.5}"/>`;
		} else if (this.onWorldMap()) {
			if (t.background !== "none") {
				let { file: e } = t.official.pictures[t.world.pictures.plain];
				C("the map", `${t.base}/data/${e}`), a.innerHTML = A(t, e, t.world.size, "the-map");
			}
		} else if (i?.space === "picture" && i.picture) {
			let e = i.picture.size ?? [2400, 1266];
			s = [
				0,
				0,
				e[0],
				e[1]
			], a.innerHTML = V(s);
		} else if (i) {
			let [e, t, n, r] = i.bounds ?? [
				-300,
				-300,
				300,
				300
			], o = Math.max(n - e, r - t);
			s = [
				e - o,
				t - o,
				n + o,
				r + o
			], c = [
				e,
				t,
				n,
				r
			], a.innerHTML = V(s);
		}
		let l = t.view !== "world" && !t.side ? t.details[t.detail]?.[t.view] : void 0, u = l?.year ? this.wearing() : null, d = u ? u.part < .5 ? u.from : u.to : "summer";
		if (l) {
			let e = `${t.base}/data/${g(l.file, d)}.webp`;
			C("this place", e), a.insertAdjacentHTML("beforeend", `<image href="${k(e)}" x="${l.from[0]}" y="${l.from[1]}" width="${l.size[0] / l.scale}" height="${l.size[1] / l.scale}"/>`);
		}
		if (c && !t.side) for (let { view: e, at: n } of t.second.doors) e === t.view && n && (c = [
			Math.min(c[0], n[0] - 12),
			Math.min(c[1], n[1] - 12),
			Math.max(c[2], n[0] + 12),
			Math.max(c[3], n[1] + 12)
		]);
		if (this.stage.setBounds(s, c), n) this.zoomed();
		else if (t.view === "world" && this.left) this.stage.jump(this.left);
		else if (t.view === "world" && o && r(t.atlas, o)) {
			let [e, n] = r(t.atlas, o);
			this.stage.show([
				e - 200,
				n - 200,
				e + 200,
				n + 200
			]);
		} else t.view === "world" && this.svg.clientHeight > this.svg.clientWidth ? this.stage.show([
			1300,
			500,
			2700,
			1500
		], 0) : this.stage.fit();
	}
	zoomed() {
		let { x: e, y: t, k: n } = this.stage.view;
		this.ground.firstElementChild.setAttribute("transform", `translate(${e} ${t}) scale(${n})`), this.ground.style.setProperty("--inv", String(1 / n));
		let r = this.app.view === "world" ? n < .45 ? 0 : n < .9 ? 1 : n < 2 ? 2 : n < 4.5 ? 3 : 4 : 4, i = this.svg.dataset.close !== String(r);
		this.svg.dataset.close = String(r), i && this.onstep(), this.app.background === "sketch" && this.onWorldMap() && this.drawTiles(), this.app.view === "world" && this.app.detail !== "none" && this.towns?.look(), this.life?.look(), this.hands?.drawHandles(), this.onmove();
	}
	drawTiles() {
		let { sketch: e } = this.app.official, t = this.app.world.size[0] / e.size[0], n = e.tile * t, { width: r, height: i } = this.svg.getBoundingClientRect(), [a, o] = this.stage.toDrawing([0, 0]), [s, c] = this.stage.toDrawing([r, i]);
		for (let t = 0; t * e.tile < e.size[1]; t++) for (let r = 0; r * e.tile < e.size[0]; r++) {
			let e = `${r}-${t}`;
			this.tiles.has(e) || r * n > s || (r + 1) * n < a || t * n > c || (t + 1) * n < o || (this.tiles.add(e), C("the tracking map", `${this.app.base}/data/sketch/${e}.webp`), this.groups.art.insertAdjacentHTML("beforeend", `<image href="${k(`${this.app.base}/data/sketch/${e}.webp`)}" x="${r * n}" y="${t * n}" width="${n}" height="${n}"/>`));
		}
	}
	get day() {
		return this.life?.day;
	}
	pause() {
		this.life?.pause();
	}
	goToDay(e) {
		this.app.guest && (this.app.guest.day = e), this.life && (this.life.day = e, this.life.look());
	}
	snow(e) {
		this.app.snow = e, this.life?.look();
	}
	show(e) {
		this.stage.show(e);
	}
	fit() {
		this.stage.fit();
	}
	zoom(e) {
		this.step(e) || this.stage.zoomBy(e ? 1.6 : .625);
	}
	dynamic() {
		let { view: e, detail: t, zooming: n } = this.app;
		return e === "world" && t !== "none" && n === "dynamic" ? this.towns : null;
	}
	step(e) {
		let t = this.dynamic();
		if (!t) return !1;
		let { width: n, height: r } = this.svg.getBoundingClientRect(), i = t.step(this.stage.goal, e, n, r);
		return this.stage.glide(i.at, i.k), !0;
	}
	comeTo(e, t) {
		let { app: n } = this, i = n.atlas.frame(e), a = n.details[n.detail]?.[e], o = a && y(n.atlas, e, a), s = r(n.atlas, e), { width: c, height: l } = this.svg.getBoundingClientRect(), [u, d, f, p] = s ? [
			s[0] - 20,
			s[1] - 20,
			s[0] + 20,
			s[1] + 20
		] : [
			0,
			0,
			0,
			0
		];
		if (i?.space === "world" && i.bounds ? [u, d, f, p] = i.bounds : o && ([u, d, f, p] = [
			o.at[0] - o.size[0] / 2,
			o.at[1] - o.size[1] / 2,
			o.at[0] + o.size[0] / 2,
			o.at[1] + o.size[1] / 2
		]), f === u) return t();
		let m = this.stage.goal;
		this.stage.glide([(u + f) / 2, (d + p) / 2], Math.min(c / (f - u), l / (p - d)) * .92, () => {
			n.view !== "world" || n.armed || (this.left = m, this.landing = !0, t());
		});
	}
	goTo(e) {
		let { app: t } = this, r = t.atlas.get(e);
		if (!r) return;
		this.shown.split(/[ |]/)[0] !== t.view && this.draw();
		let i = E(e, r), a = i ? i.rings.flat() : [n(r)].filter((e) => !!e);
		if (!a.length) return;
		let o = a.map((e) => e[0]), s = a.map((e) => e[1]), c = [
			Math.min(...o),
			Math.min(...s),
			Math.max(...o),
			Math.max(...s)
		];
		if (c[2] - c[0] < ce) {
			let e = t.view === "world" ? null : t.atlas.frame(t.view)?.bounds, n = e ? (e[2] - e[0]) / 6 : r.kind === "landmark" ? 45 : 160;
			c = [
				c[0] - n,
				c[1] - n,
				c[2] + n,
				c[3] + n
			];
		}
		this.stage.show(c);
	}
	reach() {
		return 22 / this.stage.view.k;
	}
	get close() {
		return this.stage.view.k;
	}
	middle() {
		let { width: e, height: t } = this.svg.getBoundingClientRect();
		return this.stage.toDrawing([e / 2, t / 2]);
	}
	get page() {
		return this.svg.getRootNode();
	}
	mine(e, t) {
		let n = e.closest(t);
		return n && this.svg.contains(n) ? n : null;
	}
	under(e) {
		let t = this.svg.getBoundingClientRect(), { x: r, y: i, k: a } = this.stage.view, o = this.page.elementsFromPoint(t.left + e[0] * a + r, t.top + e[1] * a + i).map((e) => this.mine(e, "[data-key]")?.dataset.key).filter((e) => !!e), s = (t) => {
			let r = n(this.app.atlas.get(t));
			return r && !this.isGround(t) ? Math.hypot(r[0] - e[0], r[1] - e[1]) * a : 1e3;
		};
		return [...new Set(o)].sort((e, t) => s(e) - s(t));
	}
	isGround(e) {
		return e.startsWith("zones/") || re(e, this.app.atlas.get(e));
	}
	tap(e, t) {
		let { app: n } = this;
		if (n.asked && n.view === "world") {
			n.asked(this.under(e)[0] ?? null, e);
			return;
		}
		if (this.hands?.tap(e, t)) return;
		if (n.picking) {
			n.pick(t.closest("[data-ground]")?.dataset.ground ?? null);
			return;
		}
		let { left: r, top: i } = this.svg.getBoundingClientRect(), { x: a, y: o, k: s } = this.stage.view, c = this.page.elementsFromPoint(r + e[0] * s + a, i + e[1] * s + o).map((e) => this.mine(e, "[data-door]")).find(Boolean), l = this.under(e)[0] ?? null;
		if (c && !(l && this.nearer(l, c, e))) {
			n.view === "world" ? n.goIn({ view: c.dataset.door }) : n.enter(c.dataset.door);
			return;
		}
		let u = l && n.ways.get(l);
		u && !this.hands?.kept ? n.goIn(u) : (l && !this.isGround(l) || !this.life?.press([e[0] * s + a, e[1] * s + o])) && (n.guest ? n.guest.press(l, e) : n.select(l), n.view === "world" && this.onpress(l, e), this.svg.focus({ preventScroll: !0 }));
	}
	nearer(e, t, r) {
		let i = e.startsWith("zones/") ? null : n(this.app.atlas.get(e)), [a, o] = (t.getAttribute("transform").match(/-?[\d.]+/g) ?? []).map(Number);
		return !!i && Math.hypot(i[0] - r[0], i[1] - r[1]) < Math.hypot(a - r[0], o - r[1]);
	}
}, V = (e) => `<rect class="blank" x="${e[0]}" y="${e[1]}" width="${e[2] - e[0]}" height="${e[3] - e[1]}"/><path class="grid" d="${de(e)}"/>`;
function de([e, t, n, r]) {
	let i = 10 ** Math.floor(Math.log10((n - e) / 3)) / 2 || 50, a = "";
	for (let o = Math.ceil(e / i) * i; o <= n; o += i) a += `M${o} ${t}V${r}`;
	for (let o = Math.ceil(t / i) * i; o <= r; o += i) a += `M${e} ${o}H${n}`;
	return a;
}
// src/styles/map.css?inline
var et = ".atlas__ground{pointer-events:none;width:100%;height:100%;display:block;position:absolute;inset:0}.atlas__seasons{pointer-events:none;width:100%;height:100%;position:absolute;inset:0}.atlas__seasons[hidden]{display:none}.atlas__ground.has-seasons .the-map{visibility:hidden}#map{cursor:grab;-webkit-user-select:none;user-select:none;direction:ltr;width:100%;height:100%;display:block;position:absolute;inset:0}#map:active{cursor:grabbing}#map.is-armed{cursor:crosshair}#map:focus-visible{outline-offset:-3px}.atlas__zoom{inset-inline-end:12px;gap:6px;display:grid;position:absolute;top:12px}.atlas__zoom button{background:var(--paper);place-items:center;width:44px;height:44px;padding:0;font-size:22px;line-height:1;display:grid;box-shadow:0 2px 8px #0000004d}#map .fix{transform:scale(var(--inv))}#map path,#map circle,#map rect{vector-effect:non-scaling-stroke}#map .fix *{vector-effect:none}#map .hit{fill:#0000;stroke:none}#map text{font:600 13px var(--sans);fill:#fff;stroke:#10181c;stroke-width:3.5px;paint-order:stroke;stroke-linejoin:round;pointer-events:none}.pin{cursor:pointer;stroke:#10181c;stroke-width:1.5px;fill:#fff}.pin--city{fill:#ff5ab3}.pin--village,.pin--place{fill:#ffd84d}.pin--poi{fill:#6fe3ff}.pin--landmark{fill:#ffa04d}.pin--unnamed{fill:#cfd6d8}.pin--exit{fill:#9dff8a}.pin--gate{fill:#fff}.pin--dock{fill:#8fd0ff}.pin--door{fill:#e3b5ff}.pin--still{pointer-events:none}#map .pin__door{fill:#10181c;stroke:none;pointer-events:none}.pin--way:is(.pin--landmark,.pin--place){fill:#e3b5ff}.pin--note{fill:#fff27a}#map .pin--city text{font-size:15px}#map .pin--circle text{font-size:11px}#map:is([data-close=\"0\"],[data-close=\"1\"]) :is(.pin--village,.pin--poi,.pin--unnamed,.pin--circle):not(.is-selected) text,#map:is([data-close=\"0\"],[data-close=\"1\"]):not(.in-layout) .pin--gate,#map:is([data-close=\"2\"],[data-close=\"3\"]):not(.in-layout) .pin--gate text,#map[data-close=\"2\"] :is(.pin--unnamed,.pin--circle,.pin--landmark):not(.is-selected) text,#map[data-close=\"3\"] .pin--landmark:not(.is-selected) text,#map:is([data-close=\"0\"],[data-close=\"1\"]) .pin--landmark:not(.is-selected),#map:is([data-close=\"0\"],[data-close=\"1\"]) .district .zone__name,#map:is([data-close=\"0\"],[data-close=\"1\"]):not(.in-layout) .pin--door,#map:is([data-close=\"2\"],[data-close=\"3\"]):not(.in-layout) .pin--door text,#map[data-close=\"0\"] .pin__door,#map[data-close=\"0\"] .zone__name{display:none}#map[data-close=\"0\"] :is(.pin--village,.pin--poi,.pin--unnamed) .fix{transform:scale(calc(var(--inv) * .7))}#map[data-close=\"0\"] .pin--circle .fix{transform:scale(calc(var(--inv) * .55))}.road{fill:none;stroke:#10181c99;stroke-width:2px;pointer-events:none}.road--private{stroke:#fff;stroke-width:3px;stroke-dasharray:7 5}.road--small{stroke:#ffe7a3;stroke-width:1.5px;stroke-dasharray:2 4}.road--small.road--boat{stroke:#bfe6ff}.zone path{fill-opacity:.38;stroke:#fff;stroke-width:1.2px;cursor:pointer}.zone:hover path{fill-opacity:.5}.zone.is-selected path{fill-opacity:.6;stroke:#ff2e88;stroke-width:3px}.district{pointer-events:none}.district path{fill-opacity:.3;stroke:#fff;stroke-width:1.5px}.district.is-proposed path{stroke-dasharray:7 5}.part{cursor:pointer}#map .part .hit{stroke:#0000;stroke-width:16px}#map .part:not(.is-area) path{fill:none}.part__line{stroke-width:3.5px;stroke-linecap:round;stroke-linejoin:round;filter:drop-shadow(0 0 1px #10181c)}.part.is-area .part__line{fill-opacity:.55;stroke-width:1.5px}.part--buildings.is-area .part__line{fill-opacity:.9}#map :is(.district,.part--district) .zone__name{letter-spacing:.06em;fill:#ffe9a8;font-size:14px}.part--district.is-area .part__line{fill-opacity:.28;stroke:#fff;stroke-width:2px}.part--walls .part__line{stroke-width:6px}.part.is-proposed .part__line{stroke-dasharray:7 5}.part.is-proposed.is-area .part__line{stroke-dasharray:3 3}.part.is-selected .part__line{stroke:#ff2e88;stroke-width:5px}.pin.is-selected{stroke:#ff2e88;stroke-width:4px}#map .pin.is-selected text{fill:#ffd1e6}.corner{fill:#fff;stroke:#ff2e88;stroke-width:2.5px;cursor:move}.corner--new{fill:#ff2e88;stroke:#fff;stroke-width:1.5px}.corner.is-selected{fill:#ff2e88;stroke:#fff}.draft{fill:#ff2e8833;stroke:#ff2e88;stroke-width:3px}.blank{fill:#dfe5cf}.grid{fill:none;stroke:#00000021;stroke-width:1px}#map .ground{fill-rule:evenodd;stroke:#ffffff47;stroke-width:1px;pointer-events:none}#map .ground:not(.is-held){fill:#0000}#map .ground.is-held{stroke:#fff;stroke-width:2px;stroke-dasharray:7 5}#map .ground.is-sure{stroke-dasharray:none;stroke-width:2.5px}#map .ground--once{stroke:#fff;stroke-width:1.5px;stroke-dasharray:3 5;fill-opacity:.75}#map.is-picking .ground{pointer-events:all;cursor:pointer}#map.is-picking .ground:hover{stroke:#ffd1e6;stroke-width:3px}#map .ground.is-chosen{stroke:#ff2e88;stroke-width:4px}#map.is-picking :is(.pin,.zone),#map .layer--flags{pointer-events:none}#map:is(.has-factions,.has-danger) .zone path{fill-opacity:0}#map .flag{stroke:#fff;stroke-width:2px;stroke-linejoin:round}.peril{stroke:#10181c;stroke-width:1.5px;pointer-events:none}#map.is-picking .peril{pointer-events:all;cursor:pointer}#map.is-picking .peril:hover{stroke:#ffd1e6;stroke-width:3px}#map .peril.is-chosen{stroke:#ff2e88;stroke-width:4px}#map .peril text{stroke-width:2.5px;font-size:10px}#map:is([data-close=\"0\"],[data-close=\"1\"]) .peril text{display:none}#map[data-close=\"0\"] .peril .fix{transform:scale(calc(var(--inv) * .5))}#map[data-close=\"1\"] .peril .fix{transform:scale(calc(var(--inv) * .75))}#map.has-danger .layer--roads .pin--circle{display:none}.atlas__map:has(#map.has-danger) .atlas__life{opacity:.3}.layer--details{pointer-events:none}.layer--details image{transform:scale(max(1, calc(var(--least) * var(--inv))))}.layer--details.is-dynamic image{transform:none}.layer--details.is-dynamic .is-dots{image-rendering:pixelated}.layer--details .is-missing{visibility:hidden}@media (prefers-reduced-motion:no-preference){.layer--details.is-dynamic .has-come{animation:.25s come}}@keyframes come{0%{opacity:0}}.pixel-art{image-rendering:pixelated}.layer--art:has(>.pixel-art)>:not(.pixel-art){display:none}.on-pixel-art .part .part__line{opacity:0;fill-opacity:.15}.on-pixel-art .part:hover .part__line{opacity:.7}.on-pixel-art .part.is-selected .part__line{opacity:1}.on-pixel-art .part:not(:hover,.is-selected,.part--district) .zone__name{opacity:0}.on-pixel-art .part.part--district .part__line{opacity:1}.on-pixel-art .part.part--district:not(.is-selected) .part__line{fill-opacity:.28}#map .shop__board{stroke:#10181c;stroke-width:1.5px}#map .shop text{font-size:12px}#map:is([data-close=\"0\"],[data-close=\"1\"],[data-close=\"2\"]) .shop--one,#map[data-close=\"3\"] .shop--one text,#map:is([data-close=\"3\"],[data-close=\"4\"]) .shop--far{display:none}#map[data-close=\"0\"] .shop--town .fix{transform:scale(calc(var(--inv) * .7))}#map .region{fill:var(--region);fill-rule:evenodd;fill-opacity:.42;stroke:var(--region);stroke-width:2.5px;pointer-events:none}#map .region--water,#map .region--lands{stroke:#fff;stroke-width:1.5px}#map .region--also{fill-opacity:.2;stroke-dasharray:7 5;stroke-width:1.5px}#map .region--home{fill-opacity:.55;stroke:#fff}#map .region__name{letter-spacing:.03em;font-size:14px}#map .region__name--far{font-size:12px;font-weight:500}#map .region__name--high{fill:#ffe9a8;font-size:12px}#map[data-close=\"0\"] .region__name{stroke-width:2.5px;font-size:11px}#map[data-close=\"0\"] :is(.region__name--far,.region__name--high){display:none}#map:is([data-close=\"1\"],[data-close=\"2\"]).all-numbers .pin--circle text{display:revert!important}#map :is(.pin--circle,.peril).is-ringed .fix>circle:not(.hit){stroke:#ffd34d;stroke-width:4px}#map :is(.pin--circle,.peril).is-done .fix>circle:not(.hit){stroke:#3fdc6b;stroke-width:4px}#map .layer--trip{pointer-events:none}#map .layer--trip path{fill:none;stroke-linecap:round;stroke-linejoin:round}#map .trip__edge{stroke:#fff9;stroke-width:11px}#map .trip__lane{stroke:#1b1d22;stroke-width:8px}#map .trip__chevrons{stroke:#fff;stroke-width:2.2px}#map .trip__stop{fill:none;stroke:#fff;stroke-width:3px}#map[data-close=\"0\"] .trip__stop{display:none}#map .trip__from{fill:#f2c230;stroke:#1b1d22;stroke-width:2.5px}#map .trip__to{fill:#2fd6e8;stroke:#1b1d22;stroke-width:2.5px}#map .layer--mail-ways{pointer-events:none}#map .mail-way{fill:none;stroke:#ffe08a;stroke-width:2.5px;stroke-linecap:round}#map .mail-way--edge{stroke:#241a3a;stroke-width:6px}#map .mail-way--air{stroke:#fff;stroke-dasharray:2 7}#map .mail-stop{fill:#fff;stroke:#241a3a;stroke-width:2px}#map .mail-stop--embassy{fill:#ef4f86}#map .mail-stop--outpost{fill:#ff9d3c}#map .mail-stop--own-line{fill:#b58cff}#map .mail-stop--winga-rest{fill:#6ff0d0}#map .weather-sign{pointer-events:none}", tt = ".atlas__life{pointer-events:none;width:100%;height:100%;position:absolute;inset:0}.atlas__life[hidden],.atlas__clock[hidden]{display:none}.atlas__clock{top:12px;flex-wrap:wrap;align-items:start;gap:6px;max-width:calc(100% - 80px);display:flex;position:absolute;inset-inline-start:12px}.atlas__clock .clock__play{background:var(--paper);width:40px;padding:0;font-size:13px;line-height:1;box-shadow:0 2px 8px #0000004d}.atlas__clock details{background:var(--paper);border:1px solid var(--rule);border-radius:8px;box-shadow:0 2px 8px #0000004d}.atlas__clock summary{cursor:pointer;font-variant-numeric:tabular-nums;min-height:38px;padding:8px 12px;list-style:none}.atlas__clock summary::-webkit-details-marker{display:none}.atlas__clock form{grid-template-columns:4em minmax(0,1fr);gap:0 8px;width:17rem;max-width:calc(100vw - 134px);padding:4px 12px 12px;display:grid}.atlas__clock .field:nth-child(3),.atlas__clock form button{grid-column:1/-1}.atlas__clock .clock__weather{background:var(--paper);border:1px solid var(--rule);white-space:nowrap;font-variant-numeric:tabular-nums;border-radius:8px;min-height:40px;padding:8px 12px;box-shadow:0 2px 8px #0000004d}.atlas__clock .clock__weather[hidden]{display:none}.clock__pace{background:var(--paper);border:1px solid var(--rule);font-variant-numeric:tabular-nums;white-space:nowrap;border-radius:8px;grid-template-columns:auto 132px auto;place-items:center;gap:0 8px;padding:3px 10px 2px;line-height:1.3;display:grid;box-shadow:0 2px 8px #0000004d}.clock__pace span{font-size:.88em;font-weight:600}.clock__pace small{color:var(--ink-soft);font-size:.8em}.atlas__clock .clock__pace button{background:0 0;border:0;width:100%;min-height:24px;padding:0;font-weight:700;line-height:1.3}.clock__pace input{appearance:none;z-index:1;cursor:pointer;background:0 0;grid-area:2/2;width:100%;height:30px;margin:0;position:relative}.clock__pace input::-webkit-slider-runnable-track{height:100%}.clock__pace:before,.clock__pace:after{content:\"\";pointer-events:none;grid-area:2/2}.clock__pace:before{clip-path:polygon(0 72%,100% 0,100% 100%,0 100%);background:linear-gradient(90deg,#7fcfd0,#ffd166 50%,#e4572e);width:calc(100% - 18px);height:16px}.clock__pace:after{width:2px;height:24px;background:var(--ink);opacity:.55;justify-self:start;margin-inline-start:calc(8px + var(--usual) * (100% - 18px))}.clock__pace input::-webkit-slider-thumb{appearance:none;border:2px solid var(--paper);background:var(--ink);border-radius:6px;width:18px;height:26px;margin-top:2px;box-shadow:0 1px 4px #00000073}.clock__pace input::-moz-range-thumb{border:2px solid var(--paper);background:var(--ink);border-radius:6px;width:14px;height:22px;box-shadow:0 1px 4px #00000073}.clock__pace input:focus-visible{outline:none}.clock__pace input:focus-visible::-webkit-slider-thumb{outline:3px solid var(--share-accent);outline-offset:1px}.clock__pace input:focus-visible::-moz-range-thumb{outline:3px solid var(--share-accent);outline-offset:1px}", nt = ({ atlas: e, world: t }, [n, r]) => Object.entries(t.danger?.places ?? {}).map(([t, { r: i }]) => {
	let a = e.get(`places/${t}`);
	return {
		id: t,
		far: a ? Math.hypot(Number(a.x) - n, Number(a.y) - r) / i : 1e400
	};
}).filter(({ far: e }) => e <= 1).sort((e, t) => e.far - t.far)[0]?.id;
function rt(r, a, o, s, c) {
	let { atlas: u, world: d } = r, { list: f, id: p } = a ? b(a) : {
		list: null,
		id: null
	}, m = a ? u.get(a) : void 0, h = m && n(m) || o, g = f === "zones" ? m : u.all("zones").find(([, e]) => t(e.shapes, h))?.[1], v = f === "zones" ? void 0 : nt(r, h), y = v ? `place:${v}` : g ? String(g.id) : "";
	return {
		list: f,
		id: p,
		kind: f === "circles" ? "circle" : f === "zones" ? "zone" : f === "unnamed" ? "unnamed" : m ? String(m.kind) : null,
		name: a ? f === "unnamed" ? null : f === "circles" ? p : _(u, a) : null,
		at: [Math.round(o[0]), Math.round(o[1])],
		zone: g ? {
			id: String(g.id),
			name: String(g.name)
		} : null,
		factions: l(e(u), y, s.year, s.show).map((e) => ({
			id: e.faction.id,
			name: e.faction.name,
			level: i(e.level),
			...e.hold.once ? { once: !0 } : {}
		})),
		routes: f === "circles" ? [...d.routes, ...d.lanes].filter((e) => e.ids.map(String).includes(p)).map((e) => [e.from, e.to]) : [],
		regions: (c?.regionsAt(r, h) ?? []).map(({ layer: e, region: t }) => ({
			layer: e,
			id: t.id,
			name: t.name
		}))
	};
}
function it(e, t, n, r, i) {
	let a = i.danger.types.find((t) => t.id === e.danger.show);
	if (!a) return null;
	let o = t.list === "circles" ? i.ground.spots[t.id] : void 0, s = t.list === "zones" ? void 0 : nt(e, t.at), c = s && i.ground.towns[s] ? `place:${s}` : null, l = o ? r.levelsOf(e, o, n)[a.id] : t.zone && r.levelOf(e, c ?? t.zone.id, a.id);
	return l && a.levels[l - 1] || null;
}
// src/shared-map/find.ts
var H = (e) => e.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
function at(e, t, n = 8) {
	let r = H(t);
	if (!r) return [];
	let i = (e) => {
		let t = H(e), n = t.indexOf(r);
		return n < 0 ? 9 : t === r ? 0 : n ? /[\s'’(-]/.test(t[n - 1]) ? 2 : 3 : 1;
	};
	return e.map((e, t) => ({
		it: e,
		n: t,
		by: i(e.name)
	})).filter(({ by: e }) => e < 9).sort((e, t) => e.by - t.by || e.it.name.length - t.it.name.length || e.n - t.n).slice(0, n).map(({ it: e }) => e);
}
// src/shared-map/options.ts
var U = [...o.filter((e) => !e.own).map((e) => e.id), "towns"], W = (e) => e === void 0 ? void 0 : e.split(/[\s,]+/).filter(Boolean), G = (e, t) => e === void 0 ? t : ![
	"off",
	"no",
	"false"
].includes(e);
function K(e) {
	let t = W(e.day)?.map(Number);
	return {
		on: W(e.on),
		offer: W(e.offer),
		day: t?.length === 3 && t.every(Number.isFinite) ? t : void 0,
		clock: G(e.clock, !1),
		danger: [
			"bandits",
			"nature",
			"hash"
		].includes(e.danger ?? "") ? e.danger : void 0,
		caption: G(e.caption, !0),
		townSeasons: G(e.townSeasons, !1),
		land: e.land,
		creature: e.creature,
		faction: e.faction,
		links: e.links,
		language: e.language,
		find: G(e.find, !0),
		remember: e.remember,
		weather: e.weather === "light" ? "light" : void 0,
		snow: e.snow === void 0 || !Number.isFinite(Number(e.snow)) ? void 0 : Number(e.snow),
		base: e.base
	};
}
function ot({ on: e }, t = console.warn) {
	let n = e?.filter((e) => !U.includes(e)) ?? [];
	n.length && t(`The Vraki map has no layer called ${n.join(", ")}. It has ${U.join(", ")}.`);
	let r = new Set(o.filter((t) => t.own || (e ? !e.includes(t.id) : t.off || t.moves)).map((e) => e.id));
	return e && !e.includes("towns") && r.add("towns"), r;
}
function st(e) {
	if (!Array.isArray(e)) return e;
	let [t, n, r] = e, i = oe[n - 1];
	if (!i || t < 1 || t > i.days || r < 1) throw Error(`The Vraki map can't show day ${t} of month ${n}, ${r} A.G.`);
	return ae(r, n - 1, t) + .5;
}
// src/shared-map/kept.ts
function ct(e, t = () => localStorage) {
	if (!e) return null;
	try {
		let n = JSON.parse(t().getItem(e) ?? "null");
		return n?.vraki?.layers ? n.vraki : null;
	} catch {
		return null;
	}
}
function lt(e, t, n = () => localStorage) {
	if (e) try {
		n().setItem(e, JSON.stringify({ vraki: t }));
	} catch {}
}
function ut(e, t) {
	let n = new Set(e);
	if (t) for (let e of U) e in t.layers && n[t.layers[e] ? "delete" : "add"](e);
	return n;
}
// src/shared-map/names.ts
function* q({ world: e, drafts: t }) {
	for (let t of e.places) yield [`places/${t.id}`, t];
	for (let e of t.zones.zones) yield [`zones/${e.id}`, e];
	for (let e of t.factions?.factions ?? []) yield [`factions/${e.id}`, e];
	for (let e of t.layouts) {
		yield [`places/${e.id}`, e];
		for (let t of e.districts ?? []) yield [`districts/${t.id}`, t];
		for (let t of e.gates ?? []) yield [`gates/${e.id}/${t.id}`, t];
	}
}
function* J(e) {
	for (let t of [
		"water",
		"economy",
		"lands",
		"areas",
		"creatures"
	]) for (let n of e[t]) yield [`${t}/${n.id}`, n];
}
var Y = (e) => `kinds/${e.toLowerCase().replace(/[^a-z]+/g, "-")}`;
function X(e, t) {
	for (let [n, r] of e) t[n] && (r.name = t[n]);
}
function dt(e, t = {}) {
	if (!Object.keys(t).length) return e;
	let n = structuredClone(e);
	return X(q(n), t), n;
}
function en(e, t = {}) {
	if (!Object.keys(t).length) return e;
	let n = structuredClone(e);
	X(J(n), t);
	for (let e of n.creatures) e.category = t[Y(e.category)] ?? e.category;
	for (let e of n.bands) e.name = t[Y(e.name)] ?? e.name;
	return n;
}
// src/shared-map/line.ts
var Z = (e, t) => {
	let n = document.createElement("button");
	return n.type = "button", n.textContent = e, n.addEventListener("click", t), n;
}, Q = (e, t) => e.flatMap(({ key: e, name: n }, r) => {
	let i = Z(n, () => t(e));
	return i.className = "to", r ? [", ", i] : [i];
});
function tn(e, { app: t, t: n, names: r, regions: i, level: a, linkOf: o, links: s, actions: c, open: l }) {
	let u = document.createDocumentFragment(), { hidden: d, atlas: f } = t, p = (e) => u.append(`${e}. `), m = (e, t) => {
		t.length && u.append(`${n(e)}: `, ...Q(t.map((e) => ({
			key: `creatures/${e.id}`,
			name: e.name
		})), l), ". ");
	}, h = e.kind && n(`kind-${e.kind}`);
	if (h ? p(e.kind === "circle" ? `${h} ${e.name}` : e.name ? `${e.name}, ${h.toLowerCase()}` : h) : e.zone && p(n("zone", { zone: e.zone.name })), e.routes.length && p(n("routes", { routes: e.routes.map((e) => e.map((e) => String(f.get(`places/${e}`)?.name ?? e)).join(" – ")).join(", ") })), !d.has("factions") && e.zone) {
		let t = (t) => e.factions.filter((e) => !!e.once === t).map((e) => e.name);
		p(t(!1).length ? n("held", { factions: t(!1).join(", ") }) : n("nobody")), t(!0).length && p(n("once", { factions: t(!0).join(", ") }));
	}
	let g = !d.has("danger") && e.zone && a?.(e);
	g && p(g);
	let _ = e.list === "creatures" && i?.creatures.find((t) => t.id === e.id);
	if (_ && i) {
		let e = (e) => e.map((e) => te(i, e)?.name).filter(Boolean).join(", "), t = (_.edge ?? []).map((e) => f.get(`places/${e}`)?.name);
		p(_.category), p(n("home", { regions: [e(_.main), ...t].filter(Boolean).join(", ") })), _.also.length && p(n("also", { regions: e(_.also) }));
	}
	let v = i ? e.regions.flatMap(({ layer: e, id: t }) => {
		let n = e !== "creatures" && i[e].find((e) => e.id === t);
		return n ? [{
			layer: e,
			region: n
		}] : [];
	}) : [];
	for (let { layer: t, region: a } of v) {
		if (e.list !== t && p(`${a.name}, ${n(`kind-${t}`).toLowerCase()}`), t === "economy") continue;
		let o = i.bands.find((e) => e.n === a.band);
		o && p(n("hash-band", { band: r[Y(o.name)] ?? o.name }));
		let { main: s, also: c } = x(i, a);
		m("lives", s), m("lives-also", c);
	}
	let y = [{
		name: e.name,
		to: o(e)
	}, ...e.regions.filter((t) => t.layer !== e.list).map(({ layer: e, id: t, name: n }) => ({
		name: n,
		to: s[`${e}/${t}`]
	}))].filter((e) => e.to);
	for (let { name: e, to: t } of y) {
		let r = document.createElement("a"), { href: i, spoilers: a } = typeof t == "string" ? {
			href: t,
			spoilers: !1
		} : t;
		r.href = i, r.textContent = y.length > 1 && e ? n("more-about", { name: e }) : n("more"), u.append(r, a ? ` (${n("spoilers")}) ` : " ");
	}
	for (let { words: t, run: n } of c?.(e) ?? []) u.append(Z(t, n), " ");
	return u.childNodes.length || u.append(n("hint")), u;
}
var nn = (t) => [...e(t.atlas).factions.values()].map(({ id: e, name: t }) => ({
	id: e,
	name: t
})).sort((e, t) => e.name.localeCompare(t.name)), rn = ":host{aspect-ratio:2;--paper:var(--vraki-map-paper,#f4f6f6);--ink:var(--vraki-map-ink,#15191b);--rule:var(--vraki-map-rule,#cdd5d6);--accent:var(--vraki-map-accent,#0b6d73);--sans:var(--vraki-map-font,\"Segoe UI\", system-ui, -apple-system, Roboto, sans-serif);width:100%;min-height:min(420px,75vh);color:var(--ink);font:15px/1.45 var(--sans);text-align:start;display:block;position:relative;overflow:hidden}:host([hidden]),[hidden]{display:none!important}*{box-sizing:border-box}:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:4px}.atlas__map{background:#20303a;position:absolute;inset:0}.is-asking:after{content:\"\";z-index:3;border:4px solid var(--accent);pointer-events:none;position:absolute;inset:0}.is-asking #map{cursor:crosshair}.unseen{clip-path:inset(50%);width:1px;height:1px;position:absolute;overflow:hidden}button,select,input:not([type=checkbox],[type=radio]){font:inherit;color:var(--ink);background:var(--paper);border:1px solid var(--rule);border-radius:8px;min-height:40px;padding:7px 11px}button,label,summary{cursor:pointer}.field{gap:3px;display:grid}.field>span{font-size:.88em}.field :is(input,select){width:100%;min-width:0}.tools{z-index:2;top:12px;bottom:48px;pointer-events:none;align-items:start;gap:6px;display:flex;position:absolute;inset-inline-end:64px}.tools details{pointer-events:auto;background:var(--paper);border:1px solid var(--rule);border-radius:8px;max-height:100%;box-shadow:0 2px 8px #0000004d}.tools summary{min-height:42px;padding:10px 14px;font-weight:600;list-style:none}.tools summary::-webkit-details-marker{display:none}.tools details[open]{overflow:auto}:is(.tools:has(.find[open]) .layers,.tools:has(.layers[open]) .find){display:none}.layers fieldset{border:0;margin:0;padding:0 8px 8px}.layers legend{color:color-mix(in srgb, var(--ink) 72%, var(--paper));padding:8px 6px 2px;font-size:.87em;font-weight:600}.layers fieldset+fieldset{border-top:1px solid var(--rule)}.layers label{border-radius:6px;align-items:center;gap:9px;min-height:36px;padding:2px 6px;display:flex}.layers label:hover{background:color-mix(in srgb, var(--accent) 12%, transparent)}.layers input{width:18px;height:18px;accent-color:var(--accent);flex:none;margin:0}.layers select{max-width:220px;margin-block:0 6px;margin-inline:33px 6px;display:block}.find{width:max-content}.find summary{padding:11px 12px;line-height:0}.find[open]{width:min(300px,100vw - 110px);padding:0 10px 8px}.find[open] summary{padding-inline:2px}.find input{width:100%}.find ul{margin:6px 0 0;padding:0;list-style:none}.find li button{text-align:start;background:0 0;border:0;width:100%}.find li button:hover{background:color-mix(in srgb, var(--accent) 12%, transparent)}.find small{opacity:.75}.atlas__line{z-index:1;background:color-mix(in srgb, var(--paper) 94%, transparent);max-height:min(45%,11em);margin:0;padding:7px 14px;font-size:.93em;position:absolute;inset:auto 0 0;overflow:auto}.atlas__line a{color:var(--accent);font-weight:600}.atlas__line button{min-height:32px;padding:2px 10px}.atlas__line .to{min-height:0;color:var(--accent);background:0 0;border:0;padding:0;text-decoration:underline}.atlas__clock{z-index:1;max-width:calc(100% - 240px)}.atlas__map:has(.tools [open]) .atlas__clock details[open]{visibility:hidden}:host(:fullscreen){aspect-ratio:auto;height:100%;max-height:none}.hint{z-index:1;color:#fff;text-align:center;opacity:0;pointer-events:none;background:#0a1013d1;border-radius:99px;width:-moz-fit-content;width:fit-content;max-width:80%;margin:0 auto;padding:10px 16px;transition:opacity .2s;position:absolute;inset-block-start:45%;inset-inline:0}.hint.is-shown{opacity:1}@media (prefers-reduced-motion:reduce){.hint{transition:none}}", an = [
	"bandits",
	"nature",
	"hash"
], on = [...S, "measures"], sn = [
	"danger",
	"factions",
	"lands",
	"creatures"
], cn = {
	city: "cities",
	village: "villages",
	landmark: "landmarks",
	poi: "pois",
	water: "pois"
};
async function $(t, r = {}) {
	let i = t.shadowRoot ?? t.attachShadow({ mode: "open" }), o = await f(r.language), l = {
		...o?.names,
		...r.names
	}, g = h({
		...o?.words,
		...r.words
	}), _ = p(r.base, import.meta.url), v = d(_), y = U.filter((e) => r.offer?.includes(e) ?? !0), b = ct(r.remember), x = ut(ot(r), b), C = document.fullscreenEnabled;
	i.adoptedStyleSheets = m(et, tt, rn), i.innerHTML = `<div class="atlas__map">
    <svg id="map" tabindex="0" role="application" aria-label="${c(g("map"))}"></svg>
    <div class="atlas__zoom">${[
		"closer",
		"further",
		"fit",
		...C ? ["full"] : []
	].map((e) => `<button type="button" data-do="${e}" aria-label="${c(g(e))}" title="${c(g(e))}">${ln[e]}</button>`).join("")}</div>
    <div class="tools">
      <details class="find"${r.find === !1 ? " hidden" : ""}><summary aria-label="${c(g("find"))}" title="${c(g("find"))}">${ln.find}</summary>
        <input type="search" autocomplete="off" aria-label="${c(g("find"))}" placeholder="${c(g("find"))}"><ul aria-label="${c(g("found"))}"></ul></details>
      <details class="layers"${y.length ? "" : " hidden"}><summary>${c(g("layers"))}</summary>${un(y, x, g)}</details>
    </div>
    <p class="hint" aria-hidden="true">${c(g("wheel"))}</p>
    <p class="atlas__line" role="status"${r.caption === !1 ? " hidden" : ""}>${c(g("loading"))}</p>
  </div>`;
	let w = (e) => i.querySelector(e), T = w("#map"), E = w(".atlas__line"), D = (e) => void (E.textContent = e), O;
	try {
		if ((O = await a(`${_} map.json`, () => v("map.json"))).format !== 1) throw Error(`map.json has format ${O.format}, and this script reads 1.`);
	} catch (e) {
		throw D(g("failed")), E.hidden = !1, e;
	}
	let k = s(dt(O, l), _);
	r.townSeasons || (k.details = Object.fromEntries(Object.entries(k.details).map(([e, t]) => [e, Object.fromEntries(Object.entries(t).map(([e, t]) => [e, {
		...t,
		year: void 0
	}]))])));
	let A = typeof r.links == "object" ? r.links : {};
	typeof r.links == "string" && f(r.links).then((e) => A = e ?? {});
	let re = () => i.activeElement === T || document.fullscreenElement === t, ie = 0, j = {
		...k,
		hidden: x,
		detail: x.has("towns") ? "none" : "pixel",
		weather: r.weather ?? "full",
		snow: r.snow,
		danger: {
			...k.danger,
			show: b?.danger ?? r.danger ?? "bandits"
		},
		region: {
			land: b?.land ?? r.land ?? k.region.land,
			creature: b?.creature ?? r.creature ?? ""
		},
		history: {
			...k.history,
			faction: (b ? b.faction : r.faction) ?? null
		},
		pixel: !0,
		picking: !1,
		ways: /* @__PURE__ */ new Map(),
		guest: {
			clock: r.clock ?? !1,
			day: st(r.day),
			wheel() {
				if (re()) return !0;
				let e = w(".hint");
				return e.classList.add("is-shown"), clearTimeout(ie), ie = window.setTimeout(() => e.classList.remove("is-shown"), 1600), !1;
			},
			press: (e, t) => L(e, t)
		},
		pick() {},
		select(e) {
			j.selected = e, P();
		},
		goIn() {},
		open() {},
		enter() {},
		arm() {},
		say: D,
		redraw: () => P(),
		keepLook() {}
	};
	j.history.faction && !e(j.atlas).factions.has(j.history.faction) && (j.history.faction = null);
	let { atlas: M } = j, N = new ue(T, j), P = () => N.draw(), F = () => void (T.style.touchAction = re() ? "none" : "pan-y");
	F(), T.addEventListener("focus", F), T.addEventListener("blur", F);
	let ae = (e, t) => rt(j, e, t, {
		year: u,
		show: "all"
	}, R);
	function oe(e) {
		E.replaceChildren(tn(e, {
			app: j,
			t: g,
			names: l,
			regions: z,
			level: se,
			links: A,
			linkOf: (e) => r.link?.(e) ?? A[`${e.list}/${e.id}`],
			actions: r.actions,
			open: (e) => void K(e)
		})), E.scrollTop = 0;
	}
	function I(e) {
		let n = new CustomEvent("vraki-map:press", {
			detail: e,
			bubbles: !0,
			composed: !0,
			cancelable: !0
		});
		t.dispatchEvent(n) && oe(e);
	}
	function L(e, t) {
		let n = ae(e, t);
		j.selected = e, P(), I(n);
	}
	let se, R, z;
	async function B() {
		if (R) return;
		let [e, t] = await Promise.all([import("./parts/draw-regions-CUWt6f_r.js"), a(`${_} map-regions.json`, () => v("map-regions.json"))]);
		R ||= (z = en(t, l), e.loadRegions(j, z), N.regions = e.regions, e);
	}
	async function ce() {
		if (N.perils) return;
		let [e, t] = await Promise.all([import("./parts/draw-danger-DItrbpRM.js"), a(`${_} map-danger.json`, () => v("map-danger.json"))]);
		e.loadDanger(t), N.perils = e.perils, se = (n) => {
			let r = it(j, n, u, e, t);
			return r ? g("level", {
				danger: g(`danger-${j.danger.show}`),
				level: l[Y(r)] ?? r
			}) : null;
		};
	}
	let le = async () => void await Promise.all([
		x.has("factions") || N.ages || import("./parts/draw-factions-BoJK_UiN.js").then((e) => void (N.ages = e)),
		x.has("danger") || ce(),
		on.every((e) => x.has(e)) || B()
	]), V = () => (P(), le().then(() => {
		P(), de();
	}, (e) => {
		console.error(e), D(g("failed"));
	}));
	function de() {
		let e = (e, t, n) => `<option value="${c(e)}"${e === (n ?? "") ? " selected" : ""}>${c(t)}</option>`;
		for (let t of i.querySelectorAll("[data-of]")) {
			let n = t.dataset.of, r = x.has(n) ? "" : n === "danger" ? an.map((t) => e(t, g(`danger-${t}`), j.danger.show)).join("") : n === "factions" ? e("", g("everyone"), j.history.faction) + nn(j).map((t) => e(t.id, t.name, j.history.faction)).join("") : R?.choices(j, n, g) ?? "";
			t.hidden = !r, t.innerHTML = r;
		}
	}
	function nt() {
		lt(r.remember, {
			layers: Object.fromEntries(y.map((e) => [e, !x.has(e)])),
			danger: j.danger.show,
			land: j.region.land,
			creature: j.region.creature || void 0,
			faction: j.history.faction
		});
	}
	function H(e, t) {
		x[t ? "delete" : "add"](e), e === "towns" && (j.detail = t ? "pixel" : "none");
		let n = i.querySelector(`.layers [value="${e}"]`);
		n && (n.checked = t);
	}
	function W(e, t) {
		if (!U.includes(e)) throw Error(`The Vraki map has no layer called ${e}.`);
		return t !== void 0 && t === x.has(e) && (H(e, t), V()), !x.has(e);
	}
	w(".layers").addEventListener("change", (e) => {
		let t = e.target;
		t instanceof HTMLInputElement ? W(t.value, t.checked) : t.dataset.of === "creatures" ? K(`creatures/${t.value}`) : (t.dataset.of === "danger" ? j.danger.show = t.value : t.dataset.of === "lands" ? j.region.land = t.value : j.history.faction = t.value || null, P()), nt();
	});
	let G = (e) => {
		let t = e.flat();
		if (!t.length) return null;
		let n = t.map((e) => e[0]), r = t.map((e) => e[1]);
		return [
			Math.min(...n),
			Math.min(...r),
			Math.max(...n),
			Math.max(...r)
		];
	};
	async function K(t) {
		let r = t.indexOf("/"), i = t.slice(0, r), a = t.slice(r + 1), o = {
			zone: null,
			factions: [],
			routes: [],
			at: [0, 0]
		};
		if ([
			"places",
			"circles",
			"zones",
			"unnamed"
		].includes(i)) {
			let e = M.get(t);
			return e ? (H(i === "places" ? cn[String(e.kind)] : i === "circles" ? "roads" : i, !0), j.selected = t, await V(), N.goTo(t), I(ae(t, n(e) ?? e.label)), !0) : !1;
		}
		if (i === "factions") {
			let t = e(M).factions.get(a);
			if (!t) return !1;
			H(i, !0), j.history.faction = a, j.selected = null, await V();
			let n = [...e(M).byGround].filter(([, e]) => e.some((e) => e.faction === a)).flatMap(([e]) => {
				if (!e.startsWith("place:")) return M.get(`zones/${e}`)?.shapes ?? [];
				let t = M.get(`places/${e.slice(6)}`), [n, r, i] = [
					Number(t?.x),
					Number(t?.y),
					j.world.danger?.places?.[e.slice(6)]?.r ?? 80
				];
				return t ? [[[n - i, r - i], [n + i, r + i]]] : [];
			}), r = G(n);
			return r && N.show(r), I({
				...o,
				list: i,
				id: a,
				kind: i,
				name: t.name,
				regions: []
			}), !0;
		}
		if (!S.includes(i)) return !1;
		try {
			await B();
		} catch (e) {
			return console.error(e), D(g("failed")), !1;
		}
		let s = z, c = s[i].find((e) => e.id === a), l;
		if (!c) return !1;
		if (i === "creatures") {
			let e = s.creatures.find((e) => e.id === a);
			j.region.creature = a, l = e.main.map((e) => te(s, e)).filter((e) => !!e);
		} else {
			let e = s.lands.find((e) => e.id === a);
			i === "lands" && e && (j.region.land = e.kind), l = ee(s, i, j.region.land).filter((e) => e.id === a);
		}
		H(i, !0), j.selected = null, await V();
		let u = G(l.flatMap((e) => ne(M, s, e)));
		return u && N.show(u), I({
			...o,
			list: i,
			id: a,
			kind: i,
			name: c.name,
			regions: i === "creatures" ? [] : [{
				layer: i,
				id: a,
				name: c.name
			}]
		}), !0;
	}
	let q = w(".find"), J = w(".find input"), X = w(".find ul");
	function Z() {
		let e = (e) => y.includes(e) || !x.has(e), t = (e, t) => M.all(e).map(([n, r]) => ({
			key: n,
			name: String(r.name ?? r.id),
			what: g(t ?? `kind-${r.kind}`),
			layer: e === "places" ? cn[String(r.kind)] : e === "circles" ? "roads" : e
		}));
		return [
			...t("places"),
			...t("circles", "kind-circle"),
			...t("zones", "kind-zone"),
			...t("factions", "kind-factions"),
			...z ? S.flatMap((e) => z[e].map((t) => ({
				key: `${e}/${t.id}`,
				name: t.name,
				what: g(`kind-${e}`),
				layer: e
			}))) : []
		].filter(({ layer: t }) => e(t));
	}
	let Q = [];
	function sn() {
		let e = at(Q, J.value);
		X.innerHTML = e.length ? e.map((e) => `<li><button type="button" data-open="${c(e.key)}">${c(e.name)} <small>${c(e.what)}</small></button></li>`).join("") : J.value.trim() ? `<li>${c(g("none"))}</li>` : "";
	}
	q.addEventListener("toggle", () => {
		q.open && (w(".layers").open = !1, Q = Z(), J.focus(), S.some((e) => y.includes(e)) && B().then(() => {
			Q = Z(), sn();
		}, (e) => console.error(e)));
	}), w(".layers").addEventListener("toggle", () => {
		w(".layers").open && (q.open = !1);
	}), J.addEventListener("input", sn), J.addEventListener("keydown", (e) => {
		let t = X.querySelector("button");
		if (e.key === "Enter") t?.click();
		else if (e.key === "ArrowDown") t?.focus();
		else return;
		e.preventDefault();
	}), X.addEventListener("keydown", (e) => {
		let t = {
			ArrowDown: "nextElementSibling",
			ArrowUp: "previousElementSibling"
		}[e.key];
		t && (e.preventDefault(), (e.target.closest("li")?.[t]?.querySelector("button") ?? (e.key === "ArrowUp" ? J : null))?.focus());
	}), X.addEventListener("click", (e) => {
		let t = e.target.closest("[data-open]")?.dataset.open;
		t && (q.open = !1, K(t), T.focus({ preventScroll: !0 }));
	}), i.addEventListener("keydown", (e) => {
		let t = i.querySelector(".tools [open]");
		e.key === "Escape" && t && (t.open = !1, t.querySelector("summary").focus(), e.preventDefault(), e.stopPropagation());
	}), w(".atlas__zoom").addEventListener("click", (e) => {
		let n = e.target.closest("[data-do]")?.dataset.do;
		n === "fit" ? N.fit() : n === "full" ? (document.fullscreenElement === t ? document.exitFullscreen() : t.requestFullscreen()).catch((e) => console.error(e)) : n && N.zoom(n === "closer");
	}), D(g("hint")), V();
	let $ = {
		select: (e) => j.select(e && M.has(e) ? e : null),
		goTo: (e) => N.goTo(e),
		open: K,
		fit: () => N.fit(),
		layer: W,
		day: (e) => N.goToDay(st(e)),
		snow: (e) => N.snow(e),
		marks: (e) => N.marks(e),
		asking: (e) => void i.querySelector(".atlas__map").classList.toggle("is-asking", e),
		inside: {
			app: j,
			map: N,
			t: g
		}
	};
	return t.vrakiMap = $, t.dispatchEvent(new CustomEvent("vraki-map:ready", {
		detail: $,
		bubbles: !0
	})), $;
}
var ln = {
	closer: "+",
	further: "−",
	fit: "<svg viewBox=\"0 0 16 16\" width=\"16\" height=\"16\" aria-hidden=\"true\"><path d=\"M2 2h12v12H2ZM2 8h12M8 2v12\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.6\"/></svg>",
	full: "<svg viewBox=\"0 0 16 16\" width=\"16\" height=\"16\" aria-hidden=\"true\"><path d=\"M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\"/></svg>",
	find: "<svg viewBox=\"0 0 16 16\" width=\"18\" height=\"18\" aria-hidden=\"true\"><circle cx=\"6.8\" cy=\"6.8\" r=\"4.6\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\"/><path d=\"m10.3 10.3 4 4\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\"/></svg>"
};
function un(e, t, n) {
	let r = (e) => {
		let r = c(n(`layer-${e}`));
		return `<label><input type="checkbox" value="${e}"${t.has(e) ? "" : " checked"}>${r}</label>${sn.includes(e) ? `<select data-of="${e}" aria-label="${r}" hidden></select>` : ""}`;
	}, i = I.map(({ id: t }) => ({
		id: t,
		ids: [...t === "places" ? ["towns"] : [], ...L(t).map((e) => e.id)].filter((t) => e.includes(t))
	})).filter(({ ids: e }) => e.length);
	return i.map(({ id: e, ids: t }) => `<fieldset><legend${i.length > 1 ? "" : " class=\"unseen\""}>${c(n(`layers-${e}`))}</legend>${t.map(r).join("")}</fieldset>`).join("");
}
function dn(e = document) {
	for (let t of e.querySelectorAll("[data-vraki-map]")) t.shadowRoot || $(t, K(t.dataset)).catch((e) => console.error(e));
}
document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", () => dn()) : dn();
export { $ as mount, dn as mountAll };
