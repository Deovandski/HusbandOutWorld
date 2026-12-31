var e = {
	_about: [
		"The Vraki calendar: the months of a year, the days of a week, and the Earth year beside a Vraki one.",
		"It is written in the World Lore (HusbandOutWorld, Legacy/Behind The Scenes/World Lore/World Map, Name, Vraki Calendar & UOM, etc.md) and in Deovandski's own workbook, World Calendar & UOM.xlsx. The lore wins: a change is made there first, at Deovandski's word, and then here. HusbandOutWorld compares them on every pull request (tools/lore_numbers.py).",
		"'months' are in order, from the first day of the year, each with the season it stands for and its days. Together they have 365 days, which are exactly 73 weeks of 5 days. So every month and every year starts on the first day of 'week', and there is no leap year.",
		"'week' is in order. On a day with 'embassies' false, all embassies are closed to the public.",
		"'earth' lines the two calendars up: Vraki year 'vraki' is Earth's year 'year', day by day, with Asa 1st on January 1st. February 29 is the same Vraki day as February 28 (Deovandski, 2026-12-21, HusbandOutWorld issue #464).",
		"What a day looks like is elsewhere: the seasons' colours in seasons/, the weather in weather/, the sun in daylight/."
	],
	format: 1,
	months: [
		{
			id: "asa",
			name: "Asa",
			season: "Spring",
			days: 85
		},
		{
			id: "paulin",
			name: "Paulin",
			season: "Summer",
			days: 110
		},
		{
			id: "moacir",
			name: "Moacir",
			season: "Fall",
			days: 85
		},
		{
			id: "adrian",
			name: "Adrian",
			season: "Winter",
			days: 85
		}
	],
	week: [
		{
			id: "freeday",
			name: "Freeday"
		},
		{
			id: "tollday",
			name: "Tollday"
		},
		{
			id: "sannday",
			name: "Sannday"
		},
		{
			id: "gannday",
			name: "Gannday"
		},
		{
			id: "forrday",
			name: "Forrday",
			embassies: !1
		}
	],
	earth: {
		year: 2019,
		vraki: 1093
	}
}, 
// src/atlas/clock.ts
t = e.months, n = e.week.map((e) => e.name), r = t.reduce((e, t) => e + t.days, 0), i = (e, n, i) => e * r + t.slice(0, n).reduce((e, t) => e + t.days, 0) + Math.min(t[n].days, Math.max(1, i)) - 1;
function a(e) {
	let i = Math.floor(e), a = Math.floor(i / r), o = i - a * r, s = 0, c = o;
	for (; c >= t[s].days;) c -= t[s++].days;
	return {
		year: a,
		month: s,
		date: c + 1,
		season: t[s].season,
		weekday: n[(i % 5 + 5) % 5],
		of: o,
		time: e - i
	};
}
function o(e) {
	let { year: n, month: r, date: i } = a(e), o = i % 100, s = o > 10 && o < 14 ? "th" : [
		"th",
		"st",
		"nd",
		"rd"
	][i % 10] ?? "th";
	return `${t[r].name} ${i}${s}, ${n} A.G.`;
}
function s(t) {
	let n = t.getUTCFullYear(), i = new Date(Date.UTC(n, 1, 29)).getUTCMonth() === 1, a = Date.UTC(n, 0, 1), o = (t.getTime() - a) / 864e5;
	return (e.earth.vraki + n - e.earth.year) * r + (i && o >= 59 ? o - 1 : o);
}
export { i as a, o as i, r as n, s as o, a as r, t };
