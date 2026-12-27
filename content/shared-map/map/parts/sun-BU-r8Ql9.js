import { n as e, r as t } from "./clock-awdIeffh.js";
var n = {
	_about: ["Where the sun and the moon are over Vraki at any moment, for the Atlas and for any game that wants the same day and night. src/atlas/sun.ts reads it, and README.md here explains the steps.", "Each thing says where it comes from ('basis'): 'written' is in the World Lore or a published volume, 'ruled' is Deovandski's, and 'proposed' waits for Deovandski."],
	mode: {
		is: "sweep",
		basis: "ruled",
		note: "Deovandski's choice of 2026-12-26, \"The sun crosses the map\". 'sweep': the sun rises in the east first, and day and night cross the map. 'whole': the whole map has the light of Forway, and darkens and brightens at once."
	},
	clock: {
		place: "forway",
		basis: "proposed",
		note: "One clock for all of Vraki, so that every game and the Time Keeper agree on the time. At noon the sun is highest here."
	},
	planet: {
		km_around: 4e4,
		middle_south: 34,
		tilt: 23.44,
		basis: "proposed",
		note: "How far it is around the planet, how many degrees south the middle of the map lies, and how far the planet leans. The World Lore says that the sun behaves like ours and that the map is in the southern part, with the pole below it, but gives no sizes: these are Earth's."
	},
	midsummer: {
		of: 140,
		basis: "proposed",
		note: "The longest day, counted from 1: Paulin 55th, the middle of summer. The shortest is half a year later, in the middle of Adrian."
	},
	moon: {
		days: 29.53,
		full: {
			year: 1039,
			of: 157
		},
		colour: "#61f878",
		basis: "proposed",
		note: "The colour is written. A full moon on Paulin 72nd, 1039 A.G., and as many days from one to the next as on Earth."
	},
	look: {
		dark: .9,
		moonlit: .85,
		night: .08,
		moonlight: .15,
		glow: [
			255,
			138,
			66
		],
		basis: "proposed",
		note: "How dark the night is over the map without a moon and under a full one, and the red of a sunrise. Deovandski asked for a much darker one than the first (2026-12-26: \"The dark shade for night still feels too day. Forests needs to be darker so the light on the city feels more realistic\"); the numbers themselves are proposed. The night has the moon's own colour, as the World Lore says of the night sky and Deovandski asked for (2026-12-26): 'night' and 'moonlight' are only how much of that colour is left, without a moon and under a full one."
	}
}, r = Math.PI / 180, i = (e) => (e % 360 + 360) % 360, a = class {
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
	season(n) {
		let { of: r, time: i } = t(n);
		return (r + i - (this.rules.midsummer.of - 1)) / e * 360;
	}
	sun(e) {
		return {
			hour: (t(e).time - .5) * 360,
			south: this.leans(this.season(e))
		};
	}
	age(t) {
		let { days: n, full: r } = this.rules.moon;
		return (((t - (r.year * e + r.of - 1)) / n + .5) % 1 + 1) % 1;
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
function o(e) {
	let t = e.places.find((e) => e.id === n.clock.place);
	return new a(n, Number(t?.x ?? e.size[0] / 2), e.size[1], e.scale.km_per_px);
}
var s = (e) => {
	let t = Math.min(1, Math.max(0, e));
	return t * t * (3 - 2 * t);
}, c = (e) => s((4 - e) / 14), l = (e) => s(1 - Math.abs(e + 1) / 9);
export { n as i, c as n, o as r, l as t };
