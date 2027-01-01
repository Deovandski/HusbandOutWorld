import { d as e } from "./words-DE5xpdtG.js";
import { a as t, l as n, r } from "./place-weather-B4Ipeu8U.js";
import { r as i } from "./zoom-Bn-V5hsa.js";
import { n as a } from "./draw-OM52egol.js";
import { t as o } from "./scene-C20q0BSc.js";
var s = {
	format: 1,
	_about: [
		"The light way to show the weather (Deovandski, 2026-12-27, for The Lenders of Vraki: \"Instead of actual rain etc animation across the world map view, you would get status chip on top of each city/kingdom, and then if you zoomed in, then a \"light\" non-intrusive version of the rain/snow would appear.\").",
		"It only says how the weather looks. Which weather it is comes from weather.json, as everywhere. src/atlas/light-weather.ts and light_weather.gd read this file, and both do the same.",
		"The idea is Deovandski's. The numbers, the colours and the signs are proposed (Claude).",
		"'spans' and 'least': a sign stays for so many days, the fewest of 'spans' that take at least 'least' seconds. It shows noon on the middle one of them, so every sign is the real weather of a real day.",
		"'near': how wide a town's picture is on the screen when rain and snow begin to show, and when all of it does, in the units of a phone 360 wide. 'edge' is how much of the picture's border they fade out over.",
		"'chip': the round sign over a city: its size and how far its middle is above the city's own mark, in the same units.",
		"'falls': for each weather, 'every' is one drop for so many square units, 'speed' and 'drift' how much of 400 units it falls and goes sideways in a second, 'size' its width and length, 'sway' how far a flake swings, 'color' red, green, blue (0 to 255) and how solid (0 to 1).",
		"'haze': a faint colour over the town, the same four numbers. A weather that is in neither shows only its sign.",
		"'signs' are drawn on a field from -8 to 8 both ways. A shape is [\"dot\", color, x, y, radius], [\"line\", color, width, x, y, x, y, …] or [\"fill\", color, x, y, x, y, …].",
		"'examples': [day, seconds for a day, how many days the sign stays, the day it shows]."
	],
	spans: [
		1,
		5,
		25,
		73
	],
	least: 4,
	near: [430, 600],
	edge: .32,
	chip: {
		size: 20,
		above: 20,
		fill: "#1b2230",
		rim: "#f4ecd8"
	},
	falls: {
		rain: {
			every: 5200,
			speed: .55,
			drift: -.1,
			size: [1.2, 8],
			sway: 0,
			color: [
				206,
				224,
				250,
				.5
			]
		},
		storm: {
			every: 3400,
			speed: .75,
			drift: -.16,
			size: [1.3, 11],
			sway: 0,
			color: [
				206,
				224,
				250,
				.6
			]
		},
		snow: {
			every: 4600,
			speed: .07,
			drift: -.01,
			size: [3, 3],
			sway: .02,
			color: [
				255,
				255,
				255,
				.9
			]
		}
	},
	haze: {
		rain: [
			40,
			56,
			92,
			.1
		],
		storm: [
			28,
			36,
			62,
			.2
		],
		fog: [
			216,
			221,
			227,
			.26
		]
	},
	signs: {
		clear: [
			[
				"dot",
				"#ffd34d",
				0,
				0,
				3.4
			],
			[
				"line",
				"#ffd34d",
				1.6,
				0,
				-5,
				0,
				-7
			],
			[
				"line",
				"#ffd34d",
				1.6,
				0,
				5,
				0,
				7
			],
			[
				"line",
				"#ffd34d",
				1.6,
				-5,
				0,
				-7,
				0
			],
			[
				"line",
				"#ffd34d",
				1.6,
				5,
				0,
				7,
				0
			],
			[
				"line",
				"#ffd34d",
				1.6,
				-3.6,
				-3.6,
				-5,
				-5
			],
			[
				"line",
				"#ffd34d",
				1.6,
				3.6,
				-3.6,
				5,
				-5
			],
			[
				"line",
				"#ffd34d",
				1.6,
				-3.6,
				3.6,
				-5,
				5
			],
			[
				"line",
				"#ffd34d",
				1.6,
				3.6,
				3.6,
				5,
				5
			]
		],
		cloudy: [
			[
				"dot",
				"#e6ebf2",
				-3.4,
				1.4,
				2.8
			],
			[
				"dot",
				"#e6ebf2",
				.4,
				-1.2,
				3.8
			],
			[
				"dot",
				"#e6ebf2",
				4,
				1.7,
				2.5
			],
			[
				"fill",
				"#e6ebf2",
				-3.4,
				0,
				4,
				0,
				4,
				4.2,
				-3.4,
				4.2
			]
		],
		rain: [
			[
				"dot",
				"#c3cddc",
				-3.2,
				-2,
				2.4
			],
			[
				"dot",
				"#c3cddc",
				.3,
				-3.9,
				3.2
			],
			[
				"dot",
				"#c3cddc",
				3.6,
				-1.7,
				2.1
			],
			[
				"fill",
				"#c3cddc",
				-3.2,
				-3,
				3.6,
				-3,
				3.6,
				.4,
				-3.2,
				.4
			],
			[
				"line",
				"#6db8ff",
				1.6,
				-2.8,
				2.4,
				-3.8,
				5.8
			],
			[
				"line",
				"#6db8ff",
				1.6,
				.7,
				2.4,
				-.3,
				5.8
			],
			[
				"line",
				"#6db8ff",
				1.6,
				4.2,
				2.4,
				3.2,
				5.8
			]
		],
		storm: [
			[
				"dot",
				"#94a0b8",
				-3.2,
				-2,
				2.4
			],
			[
				"dot",
				"#94a0b8",
				.3,
				-3.9,
				3.2
			],
			[
				"dot",
				"#94a0b8",
				3.6,
				-1.7,
				2.1
			],
			[
				"fill",
				"#94a0b8",
				-3.2,
				-3,
				3.6,
				-3,
				3.6,
				.4,
				-3.2,
				.4
			],
			[
				"fill",
				"#ffd34d",
				.9,
				-.6,
				-2.4,
				3.4,
				-.4,
				3.4,
				-1.4,
				7,
				2.6,
				2.2,
				.5,
				2.2
			]
		],
		fog: [
			[
				"line",
				"#dfe4ea",
				1.7,
				-5.5,
				-4.2,
				3,
				-4.2
			],
			[
				"line",
				"#dfe4ea",
				1.7,
				-3,
				-1.4,
				5.8,
				-1.4
			],
			[
				"line",
				"#dfe4ea",
				1.7,
				-5.8,
				1.4,
				3.6,
				1.4
			],
			[
				"line",
				"#dfe4ea",
				1.7,
				-2.6,
				4.2,
				5,
				4.2
			]
		],
		snow: [
			[
				"line",
				"#ffffff",
				1.4,
				0,
				-6,
				0,
				6
			],
			[
				"line",
				"#ffffff",
				1.4,
				-5.2,
				-3,
				5.2,
				3
			],
			[
				"line",
				"#ffffff",
				1.4,
				-5.2,
				3,
				5.2,
				-3
			],
			[
				"line",
				"#ffffff",
				1.2,
				-1.8,
				-5.4,
				0,
				-3.8,
				1.8,
				-5.4
			],
			[
				"line",
				"#ffffff",
				1.2,
				-1.8,
				5.4,
				0,
				3.8,
				1.8,
				5.4
			]
		]
	},
	examples: [
		[
			379275,
			20,
			1,
			379275
		],
		[
			379275.9,
			5,
			1,
			379275
		],
		[
			379276,
			1,
			5,
			379277
		],
		[
			379279.99,
			1,
			5,
			379277
		],
		[
			379280,
			1,
			5,
			379282
		],
		[
			255500,
			.25,
			25,
			255512
		],
		[
			255524,
			.1,
			73,
			255536
		],
		[
			255500,
			.001,
			73,
			255536
		]
	]
}, 
// src/atlas/light-weather.ts
c = ({ spans: e, least: t }, n) => e.find((e) => e * n >= t) ?? e.at(-1), l = (e, t, n) => {
	let r = Math.min(1, Math.max(0, (n - e) / (t - e)));
	return r * r * (3 - 2 * r);
}, u = ({ near: e }, t) => l(e[0], e[1], t), d = ({ edge: e }, t, n) => l(0, e, 1 - ((t * 2 - 1) ** 4 + (n * 2 - 1) ** 4) ** .25), f = (e) => e - Math.floor(e);
function* p(e, t, n, r, i) {
	let a = Math.min(260, Math.floor(n * r / t.every));
	for (let n = 0; n < a; n++) {
		let r = .8 + n % 5 * .1, a = f(n * .754878 + i * t.speed * r), o = f(n * n * .618034 + i * t.drift * r + Math.sin(i * .8 + n) * t.sway), s = d(e, o, a);
		s > .02 && (yield [
			o,
			a,
			s
		]);
	}
}
// src/scripts/atlas/light-weather.ts
var m = s, h = .5;
function g([e, t, n]) {
	let r = document.createElement("canvas");
	r.width = 64, r.height = 40;
	let i = r.getContext("2d"), a = i.createImageData(64, 40);
	for (let r = 0; r < 2560; r++) a.data.set([
		e,
		t,
		n,
		255 * d(m, (r % 64 + .5) / 64, (Math.floor(r / 64) + .5) / 40)
	], r * 4);
	return i.putImageData(a, 0, 0), r;
}
var _ = class {
	place = "over";
	app;
	signs;
	line;
	lying;
	drawn = "";
	day = NaN;
	time = 0;
	seconds = 0;
	over = /* @__PURE__ */ new Map();
	hazes = /* @__PURE__ */ new Map();
	constructor(e, t, n, i) {
		this.app = e, this.signs = n, this.lying = i, this.line = new r(t);
	}
	hide() {
		this.line.hide(), this.signs.innerHTML = "", this.drawn = "", this.over.clear();
	}
	paint(n, r, a, o) {
		let s = performance.now(), { app: l } = this, d = a === this.day ? 0 : Math.min(.1, (s - this.time) / 1e3), f = function(e, t, n) {
			let r = c(e, n);
			return Math.floor(t / r) * r + Math.floor(r / 2);
		}(m, a, l.pace) + h;
		this.time = s, this.day = a, this.seconds += e(d, l.pace), this.line.say(l, f), this.sign(f);
		let p = i(innerWidth, innerHeight), g = /* @__PURE__ */ new Set();
		for (let { id: e, from: r, size: i } of this.towns(o)) {
			let a = u(m, i[0] / p), o = a > 0 ? t(l, e, f)?.weather : void 0;
			o && (g.add(e), this.ease(e, o.fog ? [o.kind, "fog"] : [o.kind], d), this.fall(n, r, i, a, this.over.get(e), p));
		}
		for (let e of this.over.keys()) g.has(e) || this.over.delete(e);
	}
	towns(e) {
		let { app: t } = this, n = (t, n, r) => {
			let [i, a] = e(n), [o, s] = e(r);
			return {
				id: t,
				from: [i, a],
				size: [o - i, s - a]
			};
		};
		if (t.view === "world") return this.lying().map(({ id: e, at: [t, r], size: [i, a] }) => n(e, [t - i / 2, r - a / 2], [t + i / 2, r + a / 2]));
		let r = o(t);
		return r.inside ? [] : [n(t.view, r.from, r.to)];
	}
	ease(e, t, n) {
		let r = this.over.get(e);
		if (!r || !n) this.over.set(e, new Map(t.map((e) => [e, 1])));
		else {
			for (let e of t) r.has(e) || r.set(e, 0);
			for (let [e, i] of r) {
				let a = t.includes(e), o = Math.min(1, Math.max(0, i + (a ? n : -n)));
				o > 0 || a ? r.set(e, o) : r.delete(e);
			}
		}
	}
	sign(e) {
		let { app: r } = this, i = r.view === "world" ? r.atlas.all("places").filter(([, e]) => e.kind === "city") : [], o = `${e} ${i.map(([, e]) => `${e.id} ${e.x} ${e.y}`).join()}`;
		if (o === this.drawn) return;
		this.drawn = o;
		let { size: s, above: c, fill: l, rim: u } = m.chip, d = s / 2;
		this.signs.innerHTML = i.map(([, i]) => {
			let o = t(r, String(i.id), e);
			if (!o) return "";
			let { weather: s } = o;
			return `<g class="weather-sign" transform="translate(${i.x} ${i.y})"><g class="fix"><g transform="translate(0 ${-c})"><title>${a(`${i.name}: ${n(s)}`)}</title><circle r="${d - .5}" fill="${l}" stroke="${u}"/><g transform="scale(${d * 1.6 / 16})">${function(e) {
				let t = (e) => e.map((e, t) => t % 2 ? `${e} ` : `${e},`).join("");
				return e.map((e) => e[0] === "dot" ? `<circle cx="${e[2]}" cy="${e[3]}" r="${e[4]}" fill="${e[1]}"/>` : e[0] === "fill" ? `<polygon points="${t(e.slice(2)).trim()}" fill="${e[1]}"/>` : `<polyline points="${t(e.slice(3)).trim()}" fill="none" stroke="${e[1]}" stroke-width="${e[2]}" stroke-linecap="round"/>`).join("");
			}(m.signs[s.kind])}</g></g></g></g>`;
		}).join("");
	}
	fall(e, [t, n], [r, i], a, o, s) {
		for (let [c, l] of o) {
			let o = m.haze[c], u = m.falls[c], d = a * l;
			if (!d) continue;
			if (o) {
				let a = this.hazes.get(c);
				a || this.hazes.set(c, a = g(o)), e.globalAlpha = o[3] * d, e.imageSmoothingEnabled = !0, e.drawImage(a, t, n, r, i);
			}
			if (!u) continue;
			let [f, h] = u.size.map((e) => e * s), _ = Math.hypot(u.drift / u.speed, 1), v = [u.drift / u.speed / _ * h, h / _], y = `rgb(${u.color.slice(0, 3).join()})`;
			e.strokeStyle = y, e.fillStyle = y, e.lineWidth = f;
			let b = 0;
			for (let [a, o, c] of p(m, u, r / s, i / s, this.seconds)) {
				let s = [t + a * r, n + o * i];
				if (e.globalAlpha = u.color[3] * d * c, h > f) e.beginPath(), e.moveTo(s[0], s[1]), e.lineTo(s[0] + v[0], s[1] + v[1]), e.stroke();
				else {
					let t = f * (b++ % 3 ? 1 : .6);
					e.fillRect(Math.round(s[0]), Math.round(s[1]), t, t);
				}
			}
		}
	}
};
export { _ as LightWeather };
