import { a as e, n as t, o as n, t as r } from "./canvas-Vuiac7X3.js";
import { n as i, r as a, t as o } from "./sun-Bjnsyu38.js";
import { t as s } from "./scene-DiO_Ilxi.js";
// src/scripts/atlas/daylight.ts
var c = 32, l = 2, u = (e, t, n) => e + (t - e) * n, d = (t) => [
	16,
	8,
	0
].map((n) => e(t) >> n & 255).join(", ");
function f(e) {
	let t = document.createElement("canvas");
	t.width = 64, t.height = 64;
	let n = t.getContext("2d"), r = n.createRadialGradient(32, 32, 0, 32, 32, 32);
	return r.addColorStop(0, `rgba(${e}, 1)`), r.addColorStop(.35, `rgba(${e}, .6)`), r.addColorStop(1, `rgba(${e}, 0)`), n.fillStyle = r, n.fillRect(0, 0, 64, 64), t;
}
var p = class {
	place = "last";
	most;
	app;
	lamps;
	sun;
	home;
	shade = document.createElement("canvas");
	image;
	day = NaN;
	dark = document.createElement("canvas");
	hole = f("0, 0, 0");
	white = f(d(t));
	warm = f(d(r));
	green = [
		1,
		3,
		5
	].map((e) => parseInt(n.moon.colour.slice(e, e + 2), 16));
	constructor(e, t, r = !1) {
		let { size: i, places: o } = e.world, s = o.find((e) => e.id === n.clock.place);
		this.app = e, this.most = r ? .75 : 1, this.lamps = t, this.home = [Number(s?.x ?? i[0] / 2), Number(s?.y ?? i[1] / 2)], this.sun = a(e.world), this.shade.width = Math.ceil(i[0] / c) + 1, this.shade.height = Math.ceil(i[1] / c) + 1, this.image = this.shade.getContext("2d").createImageData(this.shade.width, this.shade.height);
	}
	paint(e, t, r, a) {
		let o = s(this.app);
		if (o.inside || !(o.world || o.spot)) return;
		let { dark: u } = this, { clientWidth: d, clientHeight: f } = e.canvas, p = Math.ceil(d / l), m = Math.ceil(f / l);
		if (!p || !m) return;
		(u.width !== p || u.height !== m) && (u.width = p, u.height = m);
		let h = u.getContext("2d"), [g, _] = a(o.from), [v, y] = a(o.to);
		if (h.setTransform(1 / l, 0, 0, 1 / l, 0, 0), h.globalCompositeOperation = "source-over", h.globalAlpha = 1, h.clearRect(0, 0, d, f), h.save(), h.beginPath(), h.rect(g, _, v - g, y - _), h.clip(), o.world) {
			r !== this.day && this.cast(r), this.day = r;
			let [e, n] = a([0, 0]), i = c / 2 * t.k;
			h.imageSmoothingEnabled = !0, h.imageSmoothingQuality = "high", h.drawImage(this.shade, e - i, n - i, this.shade.width * c * t.k, this.shade.height * c * t.k);
		} else {
			let [e, t, n, i] = this.over(r)(o.spot);
			h.fillStyle = `rgba(${e}, ${t}, ${n}, ${i})`, h.fillRect(g, _, v - g, y - _);
		}
		let b = this.sun.sun(r);
		for (let { at: e, reach: r, strength: a = 1, fire: s } of this.lamps(t)) {
			let [c, l] = e, u = o.world ? [t.x0 + c / t.k, t.y0 + l / t.k] : o.spot, d = i(this.sun.seen(b, n.mode.is === "whole" ? this.home : u).height) * a;
			if (!(d < .02)) for (let [e, t, n] of [[
				this.hole,
				"destination-out",
				.85
			], [
				s ? this.warm : this.white,
				"source-over",
				.3
			]]) h.globalCompositeOperation = t, h.globalAlpha = d * n, h.drawImage(e, c - r, l - r, r * 2, r * 2);
		}
		h.restore(), e.imageSmoothingEnabled = !0, e.globalAlpha = this.most, e.drawImage(u, 0, 0, p * l, m * l);
	}
	over(e) {
		let { sun: t, green: r } = this, { look: a, mode: s } = n, c = t.sun(e), l = t.moon(e), d = t.lit(e);
		return (e) => {
			let n = s.is === "whole" ? this.home : e, { height: f } = t.seen(c, n), p = i(f), m = o(f) * .34, h = 0;
			p > 0 && (h = d * Math.min(1, Math.max(0, (t.seen(l, n).height + 4) / 30)));
			let g = p * u(a.dark, a.moonlit, h), _ = m + g * (1 - m);
			if (!_) return [
				0,
				0,
				0,
				0
			];
			let [v, y, b] = r.map((e, t) => (a.glow[t] * m * (1 - g) + e * u(a.night, a.moonlight, h) * g) / (m * (1 - g) + g));
			return [
				v,
				y,
				b,
				_
			];
		};
	}
	cast(e) {
		let { image: t, shade: n } = this, { data: r } = t, i = this.over(e);
		for (let e = 0, t = 0; e < n.height; e++) for (let a = 0; a < n.width; a++, t += 4) {
			let [n, o, s, l] = i([a * c, e * c]);
			r[t] = n, r[t + 1] = o, r[t + 2] = s, r[t + 3] = l * 255;
		}
		n.getContext("2d").putImageData(t, 0, 0);
	}
};
export { p as Daylight };
