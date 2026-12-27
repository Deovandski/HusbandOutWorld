// src/atlas/pixel/canvas.ts
function e(e) {
	let t = 0x811c9dc5;
	for (let n of e) t = Math.imul(t ^ n.charCodeAt(0), 16777619);
	return () => {
		t = t + 0x6d2b79f5 | 0;
		let e = Math.imul(t ^ t >>> 15, 1 | t);
		return (((e = e + Math.imul(e ^ e >>> 7, 61 | e) ^ e) ^ e >>> 14) >>> 0) / 4294967296;
	};
}
var t = [
	"summer",
	"spring",
	"fall",
	"winter",
	"snow"
];
t.indexOf("snow");
export { e as n, t };
