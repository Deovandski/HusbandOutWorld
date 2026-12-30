import { o as e } from "./canvas-Vuiac7X3.js";
import { n as t, r as n } from "./clock-CumEJLiV.js";
// src/atlas/sun.ts
var r = Math.PI / 180, i = (e) => (e % 360 + 360) % 360, a = class {
	rules;
	across;
	down;
	middle;
	noon;
	constructor(e, t, n, i) {
		this.rules = e, this.noon = t, this.middle = n / 2, this.down = i * 360 / e.planet.km_around, this.across = this.down / Math.cos(e.planet.middle_south * r);
	}
	south(e) {
		return this.rules.planet.middle_south + (e - this.middle) * this.down;
	}
	leans(e) {
		return Math.asin(Math.sin(this.rules.planet.tilt * r) * Math.cos(e * r)) / r;
	}
	season(e) {
		let { of: r, time: i } = n(e);
		return (r + i - (this.rules.midsummer.of - 1)) / t * 360;
	}
	sun(e) {
		return {
			hour: (n(e).time - .5) * 360,
			south: this.leans(this.season(e))
		};
	}
	age(e) {
		let { days: n, full: r } = this.rules.moon;
		return (((e - (r.year * t + r.of - 1)) / n + .5) % 1 + 1) % 1;
	}
	lit(e) {
		return (1 - Math.cos(this.age(e) * 2 * Math.PI)) / 2;
	}
	moon(e) {
		let t = this.age(e) * 360;
		return {
			hour: this.sun(e).hour - t,
			south: this.leans(this.season(e) + t)
		};
	}
	seen({ hour: e, south: t }, [n, a]) {
		let o = this.south(a) * r, s = (e + (n - this.noon) * this.across) * r, c = t * r, l = Math.sin(o) * Math.sin(c) + Math.cos(o) * Math.cos(c) * Math.cos(s), u = Math.sin(o) * Math.cos(c) * Math.cos(s) - Math.cos(o) * Math.sin(c), d = -Math.cos(c) * Math.sin(s);
		return {
			height: Math.asin(Math.max(-1, Math.min(1, l))) / r,
			side: i(Math.atan2(d, u) / r)
		};
	}
	risesAndSets(e, [t, n]) {
		let { south: i } = this.sun(Math.floor(e) + .5), a = this.south(n) * r, o = (Math.sin(-.833 * r) - Math.sin(a) * Math.sin(i * r)) / (Math.cos(a) * Math.cos(i * r));
		if (o < -1 || o > 1) return null;
		let s = Math.acos(o) / r / 360, c = .5 - (t - this.noon) * this.across / 360;
		return [c - s, c + s];
	}
};
function o(t) {
	let n = t.places.find((t) => t.id === e.clock.place);
	return new a(e, Number(n?.x ?? t.size[0] / 2), t.size[1], t.scale.km_per_px);
}
var s = (e) => {
	let t = Math.min(1, Math.max(0, e));
	return t * t * (3 - 2 * t);
}, c = (e) => s((4 - e) / 14), l = (e) => s(1 - Math.abs(e + 1) / 9);
export { c as n, o as r, l as t };
