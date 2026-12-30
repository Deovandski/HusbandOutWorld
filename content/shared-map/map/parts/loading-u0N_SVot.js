// src/components/reusable/loading.ts
var e = /* @__PURE__ */ new Set(), t = /* @__PURE__ */ new Set(), n = 0, r = 0, i;
function a(a, o, s) {
	if (s && t.has(s)) return o;
	let c = { what: a }, l = () => {
		e.delete(c), n += 1, e.size || (i = setTimeout(() => {
			n = r = 0;
		}, 300));
	};
	return clearTimeout(i), e.add(c), r += 1, o.then(() => {
		s && t.add(s), l();
	}, l), o;
}
function o(e, n) {
	if (t.has(n)) return;
	let r = new Image();
	a(e, new Promise((e, t) => (r.onload = e, r.onerror = t)), n).catch(() => {}), r.src = n;
}
export { o as n, a as t };
