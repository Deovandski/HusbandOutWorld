import { o as e } from "./canvas-9Pxi7wnr.js";
import { n, r } from "./clock-CjMsZbzQ.js";
// src/atlas/sun.ts
var t = Math.PI / 180, i = class {
	rules;
	across;
	down;
	middle;
	noon;
	constructor(e, n, r, i) {
		this.rules = e, this.noon = n, this.middle = r / 2, this.down = i * 360 / e.planet.km_around, this.across = this.down / Math.cos(e.planet.middle_south * t);
	}
	south(e) {
		return this.rules.planet.middle_south + (e - this.middle) * this.down;
	}
	leans(e) {
		return Math.asin(Math.sin(this.rules.planet.tilt * t) * Math.cos(e * t)) / t;
	}
	season(e) {
		let { of: t, time: i } = r(e);
		return (t + i - (this.rules.midsummer.of - 1)) / n * 360;
	}
	sun(e) {
		return {
			hour: (r(e).time - .5) * 360,
			south: this.leans(this.season(e))
		};
	}
	age(e) {
		let { days: r, full: t } = this.rules.moon;
		return (((e - (t.year * n + t.of - 1)) / r + .5) % 1 + 1) % 1;
	}
	lit(e) {
		return (1 - Math.cos(this.age(e) * 2 * Math.PI)) / 2;
	}
	moon(e) {
		let n = this.age(e) * 360;
		return {
			hour: this.sun(e).hour - n,
			south: this.leans(this.season(e) + n)
		};
	}
	seen({ hour: e, south: n }, [r, i]) {
		let a = this.south(i) * t, o = (e + (r - this.noon) * this.across) * t, s = n * t, c = Math.sin(a) * Math.sin(s) + Math.cos(a) * Math.cos(s) * Math.cos(o), l = Math.sin(a) * Math.cos(s) * Math.cos(o) - Math.cos(a) * Math.sin(s), u = -Math.cos(s) * Math.sin(o);
		return {
			height: Math.asin(Math.max(-1, Math.min(1, c))) / t,
			side: (Math.atan2(u, l) / t % 360 + 360) % 360
		};
	}
	risesAndSets(e, [n, r]) {
		let { south: i } = this.sun(Math.floor(e) + .5), a = this.south(r) * t, o = (Math.sin(-.833 * t) - Math.sin(a) * Math.sin(i * t)) / (Math.cos(a) * Math.cos(i * t));
		if (o < -1 || o > 1) return null;
		let s = Math.acos(o) / t / 360, c = .5 - (n - this.noon) * this.across / 360;
		return [c - s, c + s];
	}
};
function a(n) {
	let r = n.places.find((n) => n.id === e.clock.place);
	return new i(e, Number(r?.x ?? n.size[0] / 2), n.size[1], n.scale.km_per_px);
}
var o = (e) => {
	let n = Math.min(1, Math.max(0, e));
	return n * n * (3 - 2 * n);
}, s = (e) => o((4 - e) / 14), c = (e) => o(1 - Math.abs(e + 1) / 9);
export { s as n, a as r, c as t };
