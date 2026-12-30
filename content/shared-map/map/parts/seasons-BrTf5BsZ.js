import { n as e, t } from "./weather-B9-1eHO9.js";
import { t as n } from "./loading-u0N_SVot.js";
import { C as r } from "./words-Cl1QzL03.js";
import { a as i, n as a, t as o } from "./seasons-DX_ghsuu.js";
// src/scripts/atlas/seasons.ts
var s = {
	format: 1,
	_about: [
		"How the world map changes with the seasons, for the Atlas and for any game that shows the same map. src/atlas/seasons.ts reads it, and README.md here explains the steps and the pictures.",
		"'format' goes up when the shape of this file or of the pictures changes. A game refuses one that it doesn't know.",
		"Each thing says where it comes from ('basis'): 'written' is in the World Lore or a published volume, 'ruled' is Deovandski's, and 'proposed' waits for Deovandski.",
		"'months' are the Vraki calendar's, with their days, so that a game needs no other file to read the dates.",
		"The dates are the first and the last day of a turn, with the day of the month counted from 1. Between two turns the map keeps the season it turned to."
	],
	months: [
		["Asa", 85],
		["Paulin", 110],
		["Moacir", 85],
		["Adrian", 85]
	],
	turns: [
		{
			to: "spring",
			from: ["Asa", 1],
			until: ["Asa", 45],
			basis: "ruled",
			note: "Leaves grow back, and are not full yet: \"those trees in the spring will start to grow leaves, but not be at full blown yet, and only be there in the summer\" (Deovandski, 2026-12-26). Deovandski approved the days with the whole map on the same day."
		},
		{
			to: "summer",
			from: ["Asa", 65],
			until: ["Paulin", 25],
			basis: "ruled",
			note: "Every tree is full, and the map is the illustration as it was painted. Deovandski approved the days with the whole map on the same day."
		},
		{
			to: "fall",
			from: ["Paulin", 105],
			until: ["Moacir", 30],
			basis: "ruled",
			note: "\"implement leaves turning orange, falling, and then regrowing\" (Deovandski, 2026-12-26). Deovandski approved the days with the whole map on the same day."
		},
		{
			to: "winter",
			from: ["Moacir", 50],
			until: ["Adrian", 8],
			basis: "ruled",
			note: "The last leaves fall. The large pines keep theirs: \"if that's kind of how they work in the real world, then I'm fine leaving that, because it does add a good variety\" (Deovandski, 2026-12-26). Deovandski approved the days with the whole map on the same day."
		}
	],
	snow: {
		falls: .6,
		melts: .09,
		rain: 2,
		days: 5,
		basis: "ruled",
		note: "Deovandski, 2026-12-26: \"it makes sense for Snow to only when the weather brings it\", and the numbers were approved with the whole map. Snow lies where the weather of the last days left it. A quarter of a day of snowfall adds 'falls', where 1 covers the ground. Above 0 ºC each degree takes 'melts' away in a quarter of a day, 'rain' times as much when it rains. Only the last 'days' days count, so that a date always looks the same. In the desert a night's snow is gone by noon."
	}
}, c = t(e), l = [
	"a",
	"b",
	"white",
	"turn",
	"lies",
	"lies2"
], u = "#version 300 es\nin vec2 p; uniform vec4 view; out vec2 uv;\nvoid main() { uv = view.xy + (p * vec2(.5, -.5) + .5) * view.zw; gl_Position = vec4(p, 0., 1.); }", d = "#version 300 es\nprecision highp float;\nin vec2 uv; out vec4 color;\nuniform sampler2D a, b, white, turn, lies, lies2;\nuniform float part, later, snow;\nfloat hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }\nfloat noise(vec2 p) {\n  vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);\n  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);\n}\nvoid main() {\n  if (uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1.) { color = vec4(0.); return; }\n  vec2 px = uv * vec2(4000., 2000.);\n  vec3 one = texture(a, uv).rgb;\n  if (part > 0.) {\n    // Each tree has a number, and turns when its time comes. The ground changes slowly, one patch a little before the next.\n    vec3 who = texture(turn, uv).rgb;\n    float tree = .08 + .84 * fract(who.r * 7.31), ground = .3 + .4 * noise(px / 150.);\n    float much = mix(smoothstep(ground - .3, ground + .3, part), smoothstep(tree - .07, tree + .07, part), who.b);\n    one = mix(one, texture(b, uv).rgb, much);\n  }\n  if (snow > 0.) {\n    // Thin snow lies in spots first, and thick snow everywhere.\n    float cover = mix(texture(lies, uv).r, texture(lies2, uv).r, later), spot = noise(px / 26.) * .6 + noise(px / 9.) * .4;\n    one = mix(one, texture(white, uv).rgb, smoothstep(spot - .2, spot + .2, cover * 1.45 - .22));\n  }\n  color = vec4(one, 1.);\n}", f = class {
	place = "under";
	onready = () => {};
	onwear = () => {};
	now = null;
	worn = "";
	app;
	ground;
	canvas = document.createElement("canvas");
	gl;
	at = {};
	pictures = /* @__PURE__ */ new Map();
	snow;
	look = i(s);
	cells = {
		lies: null,
		lies2: null
	};
	white = {
		step: NaN,
		any: !1
	};
	told = null;
	drawn = "";
	constructor(e, t) {
		this.app = e, this.ground = t, this.canvas.className = "atlas__seasons", this.canvas.setAttribute("aria-hidden", "true"), this.canvas.hidden = !0, t.before(this.canvas), this.snow = new o(c, e.world.size, (e) => c.climate(c.zoneClimate[this.zone(e)] ?? "coast"), s.snow), this.canvas.addEventListener("webglcontextlost", (e) => {
			e.preventDefault(), this.hide(), this.pictures.clear();
		}), this.canvas.addEventListener("webglcontextrestored", () => {
			this.gl = this.start(), this.onready();
		}), this.gl = this.start();
	}
	wears(e) {
		let { now: t, snow: n } = this;
		if (!t) return null;
		let r = this.asked() ?? n.cover(o.step(t.day)), i = Math.floor(e[1] / 80) * n.wide + Math.floor(e[0] / 80);
		return a(t.look, r[i] ?? 0);
	}
	dress(e) {
		this.now = e;
		let t = e ? `${e.look.to} ${Math.round(e.look.part * 12)} ${this.app.snow ?? o.step(e.day)}` : "";
		t !== this.worn && (this.worn = t, this.onwear());
	}
	hide() {
		this.dress(null), this.leave();
	}
	leave() {
		this.app.view === "world" && this.dress(null), this.canvas.hidden = !0, this.ground.classList.remove("has-seasons"), this.drawn = "";
	}
	zone(e) {
		return String(this.app.atlas.all("zones").find(([, t]) => r(t.shapes, e))?.[1].id ?? "");
	}
	start() {
		let e = this.canvas.getContext("webgl2", { antialias: !1 });
		if (!e) return null;
		let t = e.createProgram();
		for (let [n, r] of [[e.VERTEX_SHADER, u], [e.FRAGMENT_SHADER, d]]) {
			let i = e.createShader(n);
			e.shaderSource(i, r), e.compileShader(i), e.attachShader(t, i);
		}
		if (e.linkProgram(t), !e.getProgramParameter(t, e.LINK_STATUS)) return console.error(e.getProgramInfoLog(t)), null;
		e.useProgram(t), e.bindBuffer(e.ARRAY_BUFFER, e.createBuffer()), e.bufferData(e.ARRAY_BUFFER, new Float32Array([
			-1,
			-1,
			3,
			-1,
			-1,
			3
		]), e.STATIC_DRAW);
		let n = e.getAttribLocation(t, "p");
		e.enableVertexAttribArray(n), e.vertexAttribPointer(n, 2, e.FLOAT, !1, 0, 0);
		for (let n of [
			"view",
			"part",
			"later",
			"snow"
		]) this.at[n] = e.getUniformLocation(t, n);
		return l.forEach((n, r) => e.uniform1i(e.getUniformLocation(t, n), r)), e.pixelStorei(e.UNPACK_ALIGNMENT, 1), this.cells = {
			lies: e.createTexture(),
			lies2: e.createTexture()
		}, this.white.step = NaN, e;
	}
	picture(e) {
		let t = this.pictures.get(e);
		if (t) return typeof t == "string" ? null : t;
		this.pictures.set(e, "coming");
		let { app: r } = this, i = e === "summer" ? r.official.pictures[r.world.pictures.plain].file : `seasons/${e}.webp`;
		return n("the seasons", this.load(`${r.base}/data/${i}`, e), i).then((t) => {
			this.pictures.set(e, t), this.onready();
		}, (t) => {
			console.error(t), this.pictures.set(e, "none");
		}), null;
	}
	async load(e, t) {
		let n = await fetch(e);
		if (!n.ok) throw Error(`${e}: ${n.status}`);
		let r = await createImageBitmap(await n.blob(), { colorSpaceConversion: "none" }), i = this.gl, a = i.createTexture();
		i.activeTexture(i.TEXTURE7), i.bindTexture(i.TEXTURE_2D, a), i.texImage2D(i.TEXTURE_2D, 0, i.RGB, i.RGB, i.UNSIGNED_BYTE, r), r.close();
		let o = [i.TEXTURE_WRAP_S, i.TEXTURE_WRAP_T];
		for (let e of o) i.texParameteri(i.TEXTURE_2D, e, i.CLAMP_TO_EDGE);
		return t === "turn" ? (i.texParameteri(i.TEXTURE_2D, i.TEXTURE_MIN_FILTER, i.NEAREST), i.texParameteri(i.TEXTURE_2D, i.TEXTURE_MAG_FILTER, i.NEAREST)) : (i.generateMipmap(i.TEXTURE_2D), i.texParameteri(i.TEXTURE_2D, i.TEXTURE_MIN_FILTER, i.LINEAR_MIPMAP_LINEAR)), a;
	}
	forget(e, t) {
		for (let [n, r] of this.pictures) n !== "snow" && n !== "turn" && ![
			e.from,
			e.to,
			t
		].includes(n) && typeof r != "string" && (this.gl.deleteTexture(r), this.pictures.delete(n));
	}
	asked() {
		let e = this.app.snow;
		if (e == null) return null;
		if (this.told?.much !== e) {
			let { wide: t, high: n } = this.snow;
			this.told = {
				much: e,
				cover: Float32Array.from({ length: t * n }, (n, r) => {
					let i = [(r % t + .5) * 80, (Math.floor(r / t) + .5) * 80];
					return ["boil", "island"].includes(c.zoneClimate[this.zone(i)]) ? 0 : e;
				})
			};
		}
		return this.told.cover;
	}
	lying(e) {
		let { snow: t, white: n } = this, r = this.gl, i = this.asked(), { now: a, next: o, part: s, step: c } = i ? {
			now: i,
			next: i,
			part: 0,
			step: -1 - this.told.much
		} : t.at(e);
		if (c !== n.step) {
			n.step = c, n.any = a.some((e) => e > 0) || o.some((e) => e > 0);
			for (let [e, n] of [["lies", a], ["lies2", o]]) {
				r.activeTexture(r.TEXTURE7), r.bindTexture(r.TEXTURE_2D, this.cells[e]);
				let i = Uint8Array.from(n, (e) => Math.round(e * 255));
				r.texImage2D(r.TEXTURE_2D, 0, r.R8, t.wide, t.high, 0, r.RED, r.UNSIGNED_BYTE, i);
				for (let e of [r.TEXTURE_WRAP_S, r.TEXTURE_WRAP_T]) r.texParameteri(r.TEXTURE_2D, e, r.CLAMP_TO_EDGE);
				r.texParameteri(r.TEXTURE_2D, r.TEXTURE_MIN_FILTER, r.LINEAR);
			}
		}
		return s;
	}
	paint(e, t, n) {
		let { gl: r, canvas: i, ground: a, app: s } = this;
		if (!r || r.isContextLost() || !a.querySelector(".the-map") || a.querySelector(".pixel-art")) {
			if (this.leave(), s.view === "world") return;
			this.snow.ahead(o.step(n), 60), this.dress({
				look: this.look(n),
				day: n
			});
			return;
		}
		let c = this.look(n), l = this.look(n + 12).to, u = this.picture(c.from), d = this.picture(c.to), f = this.picture("turn"), p = this.lying(n), m = this.white.any ? this.picture("snow") : null;
		if ((!this.told || this.white.step >= 0) && this.snow.ahead(this.white.step, 60), !u || !d || !f) {
			if (i.hidden) return;
			this.hide();
			return;
		}
		this.picture(l), this.forget(c, l);
		let h = Math.min(devicePixelRatio || 1, 2), g = Math.round(a.clientWidth * h), _ = Math.round(a.clientHeight * h), [v, y] = s.world.size, b = [
			t.x0 / v,
			t.y0 / y,
			(t.x1 - t.x0) / v,
			(t.y1 - t.y0) / y
		], x = c.from === c.to ? 0 : c.part, S = [
			g,
			_,
			...b,
			c.from,
			c.to,
			x.toFixed(4),
			m ? `${this.white.step} ${n.toFixed(2)}` : ""
		].join(" ");
		S !== this.drawn && (this.drawn = S, (i.width !== g || i.height !== _) && (i.width = g, i.height = _), r.viewport(0, 0, g, _), [
			u,
			d,
			m,
			f,
			this.cells.lies,
			this.cells.lies2
		].forEach((e, t) => {
			r.activeTexture(r.TEXTURE0 + t), r.bindTexture(r.TEXTURE_2D, e);
		}), r.uniform4fv(this.at.view, b), r.uniform1f(this.at.part, x), r.uniform1f(this.at.later, p), r.uniform1f(this.at.snow, +!!m), r.drawArrays(r.TRIANGLES, 0, 3)), i.hidden = !1, a.classList.add("has-seasons"), this.dress({
			look: c,
			day: n
		});
	}
};
export { f as Seasons };
