import { E as e } from "./words-DE5xpdtG.js";
// src/scripts/atlas/scene.ts
var t = [
	"outside",
	"lighthouse",
	"grounds"
];
function n(n) {
	let { atlas: r, view: i, world: a } = n, o = {
		from: [0, 0],
		to: a.size,
		world: !0,
		spot: null,
		inside: !1
	};
	if (i === "world") return o;
	let s = e(r, i), { sides: c } = n.second, l = c.find((e) => e.id === n.side);
	if (l) return {
		from: [0, 0],
		to: l.size ?? [640, 400],
		world: !1,
		spot: l.at ?? s,
		inside: !t.includes(l.side)
	};
	let u = c.some((e) => e.of === i && e.side === "outside"), d = r.frame(i)?.space === "world", f = n.details[n.detail]?.[i];
	if (!f) return {
		...o,
		world: d,
		spot: s,
		inside: u || !d
	};
	let { from: p, size: m, scale: h } = f;
	return {
		from: p,
		to: [p[0] + m[0] / h, p[1] + m[1] / h],
		world: d,
		spot: s,
		inside: u
	};
}
export { n as t };
