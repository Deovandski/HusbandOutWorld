// src/atlas/clock.ts
var e = [
	{
		name: "Asa",
		season: "Spring",
		days: 85
	},
	{
		name: "Paulin",
		season: "Summer",
		days: 110
	},
	{
		name: "Moacir",
		season: "Fall",
		days: 85
	},
	{
		name: "Adrian",
		season: "Winter",
		days: 85
	}
], t = [
	"Freeday",
	"Tollday",
	"Sannday",
	"Gannday",
	"Forrday"
], n = e.reduce((e, t) => e + t.days, 0), r = [2019, 1093], i = (t, r, i) => t * n + e.slice(0, r).reduce((e, t) => e + t.days, 0) + Math.min(e[r].days, Math.max(1, i)) - 1;
function a(r) {
	let i = Math.floor(r), a = Math.floor(i / n), o = i - a * n, s = 0, c = o;
	for (; c >= e[s].days;) c -= e[s++].days;
	return {
		year: a,
		month: s,
		date: c + 1,
		season: e[s].season,
		weekday: t[(i % 5 + 5) % 5],
		of: o,
		time: r - i
	};
}
function o(t) {
	let { year: n, month: r, date: i } = a(t), o = i % 100, s = o > 10 && o < 14 ? "th" : [
		"th",
		"st",
		"nd",
		"rd"
	][i % 10] ?? "th";
	return `${e[r].name} ${i}${s}, ${n} A.G.`;
}
function s(e) {
	let t = e.getUTCFullYear(), i = new Date(Date.UTC(t, 1, 29)).getUTCMonth() === 1, a = Date.UTC(t, 0, 1), o = (e.getTime() - a) / 864e5;
	return (r[1] + t - r[0]) * n + (i && o >= 59 ? o - 1 : o);
}
export { i as a, o as i, n, s as o, a as r, e as t };
