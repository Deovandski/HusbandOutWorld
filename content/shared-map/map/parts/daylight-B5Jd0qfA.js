import { i as e, n as t, r as n, t as r } from "./sun-CPqzZhmQ.js";
import { t as i } from "./scene-BnWcFEzS.js";
// src/scripts/atlas/daylight.ts
var a = 32, o = 2, s = (e, t, n) => e + (t - e) * n;
function c(e) {
	let t = document.createElement("canvas");
	t.width = 64, t.height = 64;
	let n = t.getContext("2d"), r = n.createRadialGradient(32, 32, 0, 32, 32, 32);
	return r.addColorStop(0, `rgba(${e}, 1)`), r.addColorStop(.35, `rgba(${e}, .6)`), r.addColorStop(1, `rgba(${e}, 0)`), n.fillStyle = r, n.fillRect(0, 0, 64, 64), t;
}
var l = class {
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
	hole = c("0, 0, 0");
	warm = c("254, 231, 97");
	green = [
		1,
		3,
		5
	].map((t) => parseInt(e.moon.colour.slice(t, t + 2), 16));
	constructor(t, r, i = !1) {
		let { size: o, places: s } = t.world, c = s.find((t) => t.id === e.clock.place);
		this.app = t, this.most = i ? .75 : 1, this.lamps = r, this.home = [Number(c?.x ?? o[0] / 2), Number(c?.y ?? o[1] / 2)], this.sun = n(t.world), this.shade.width = Math.ceil(o[0] / a) + 1, this.shade.height = Math.ceil(o[1] / a) + 1, this.image = this.shade.getContext("2d").createImageData(this.shade.width, this.shade.height);
	}
	paint(n, r, s, c) {
		let l = i(this.app);
		if (l.inside || !(l.world || l.spot)) return;
		let { dark: u } = this, { clientWidth: d, clientHeight: f } = n.canvas, p = Math.ceil(d / o), m = Math.ceil(f / o);
		if (!p || !m) return;
		(u.width !== p || u.height !== m) && (u.width = p, u.height = m);
		let h = u.getContext("2d"), [g, _] = c(l.from), [v, y] = c(l.to);
		if (h.setTransform(1 / o, 0, 0, 1 / o, 0, 0), h.globalCompositeOperation = "source-over", h.globalAlpha = 1, h.clearRect(0, 0, d, f), h.save(), h.beginPath(), h.rect(g, _, v - g, y - _), h.clip(), l.world) {
			s !== this.day && this.cast(s), this.day = s;
			let [e, t] = c([0, 0]), n = a / 2 * r.k;
			h.imageSmoothingEnabled = !0, h.imageSmoothingQuality = "high", h.drawImage(this.shade, e - n, t - n, this.shade.width * a * r.k, this.shade.height * a * r.k);
		} else {
			let [e, t, n, r] = this.over(s)(l.spot);
			h.fillStyle = `rgba(${e}, ${t}, ${n}, ${r})`, h.fillRect(g, _, v - g, y - _);
		}
		let b = this.sun.sun(s);
		for (let { at: n, reach: i, strength: a = 1 } of this.lamps(r)) {
			let [o, s] = n, c = l.world ? [r.x0 + o / r.k, r.y0 + s / r.k] : l.spot, u = t(this.sun.seen(b, e.mode.is === "whole" ? this.home : c).height) * a;
			if (!(u < .02)) for (let [e, t, n] of [[
				this.hole,
				"destination-out",
				.85
			], [
				this.warm,
				"source-over",
				.3
			]]) h.globalCompositeOperation = t, h.globalAlpha = u * n, h.drawImage(e, o - i, s - i, i * 2, i * 2);
		}
		h.restore(), n.imageSmoothingEnabled = !0, n.globalAlpha = this.most, n.drawImage(u, 0, 0, p * o, m * o);
	}
	over(n) {
		let { sun: i, green: a } = this, { look: o, mode: c } = e, l = i.sun(n), u = i.moon(n), d = i.lit(n);
		return (e) => {
			let n = c.is === "whole" ? this.home : e, { height: f } = i.seen(l, n), p = t(f), m = r(f) * .34, h = 0;
			p > 0 && (h = d * Math.min(1, Math.max(0, (i.seen(u, n).height + 4) / 30)));
			let g = p * s(o.dark, o.moonlit, h), _ = m + g * (1 - m);
			if (!_) return [
				0,
				0,
				0,
				0
			];
			let [v, y, b] = a.map((e, t) => (o.glow[t] * m * (1 - g) + e * s(o.night, o.moonlight, h) * g) / (m * (1 - g) + g));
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
		for (let e = 0, t = 0; e < n.height; e++) for (let o = 0; o < n.width; o++, t += 4) {
			let [n, s, c, l] = i([o * a, e * a]);
			r[t] = n, r[t + 1] = s, r[t + 2] = c, r[t + 3] = l * 255;
		}
		n.getContext("2d").putImageData(t, 0, 0);
	}
};
export { l as Daylight };
