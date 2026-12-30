import { I as e, z as t } from "./words-BPOQKKI2.js";
// src/atlas/gates.ts
function n(e, t, n) {
	let r = `${t}~${n}`;
	for (let [, i] of e.all(`layout:${t}/gates`)) {
		let e = i;
		if (e.joins.includes(r)) return {
			points: [...e.bends?.[n] ?? [], e.at],
			land: e.kind === "road"
		};
	}
	return null;
}
var r = (e) => e.all("places").filter(([, e]) => e.kind === "city").flatMap(([n]) => e.all(`layout:${t(n).id}/gates`));
function i(t, r) {
	let i = (e) => {
		let n = t.get(e);
		return typeof n?.x == "number" && typeof n.y == "number" ? [[n.x, n.y]] : [];
	}, a = (r, a) => (a === void 0 ? void 0 : n(t, r, a)?.points) ?? i(e("places", r));
	return [
		...a(r.from, r.ids[0]).reverse(),
		...r.ids.flatMap((t) => i(e("circles", t))),
		...a(r.to, r.ids.at(-1))
	];
}
function a(t, n) {
	let r = t.get(e("places", n.id)) ?? t.get(e("unnamed", n.id));
	return r ? [...n.points, [Number(r.x), Number(r.y)]] : [];
}
export { n as i, i as n, a as r, r as t };
