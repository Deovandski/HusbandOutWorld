var e = {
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
	lamps: {
		colour: "#f4fbff",
		torches: ["gandew", "sundeath"],
		basis: "ruled",
		note: "Every lamp is a Fost stone and shines white (Deovandski, 2026-12-30: \"make sure to switch over the light in the houses from yellow to white (fost stone lamps.)\"). 'torches' are the towns whose streets are lit by fire, as the World Lore says of Gandew's public places and of Sundeath. Campfires are fire everywhere. The exact shade of white is proposed."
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
}, 
// src/atlas/pixel/canvas.ts
t = e.lamps.colour.slice(1), n = "fee761", r = (e) => parseInt(e, 16);
function i(e) {
	let t = 0x811c9dc5;
	for (let n of e) t = Math.imul(t ^ n.charCodeAt(0), 16777619);
	return () => {
		t = t + 0x6d2b79f5 | 0;
		let e = Math.imul(t ^ t >>> 15, 1 | t);
		return (((e = e + Math.imul(e ^ e >>> 7, 61 | e) ^ e) ^ e >>> 14) >>> 0) / 4294967296;
	};
}
var a = [
	"summer",
	"spring",
	"fall",
	"winter",
	"snow"
];
a.indexOf("snow");
export { r as a, i, t as n, e as o, a as r, n as t };
