/* A pixel-art sprite: shapes drawn into a grid of 32 x 32 pixels while the page is built, so there is no picture file.
   From Deovandski/Deovandski (PixelLoader.astro). */
export type Shape =
  | { t: "rect"; c: string; x: number; y: number; w: number; h: number }
  | { t: "px"; c: string; pts: number[][] }
  | { t: "ellipse"; c: string; cx: number; cy: number; rx: number; ry: number }
  | { t: "poly"; c: string; pts: number[][] };

export interface Run { x: number; y: number; width: number; colour: string }
const N = 32;

function inside(x: number, y: number, pts: number[][]) {
  let is = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [xi, yi] = pts[i] as [number, number], [xj, yj] = pts[j] as [number, number];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) is = !is;
  }
  return is;
}

/** The sprite as rows of one colour, later shapes over earlier ones, with a line of `outline` around it all. */
export function runsOf(shapes: Shape[], outline = "#111"): Run[] {
  const drawn = (x: number, y: number) => {
    let colour: string | undefined;
    for (const s of shapes) {
      const hit =
        s.t === "rect" ? x >= s.x && x < s.x + s.w && y >= s.y && y < s.y + s.h
        : s.t === "px" ? s.pts.some(([px, py]) => px === x && py === y)
        : s.t === "ellipse" ? ((x - s.cx) / (s.rx + 0.5)) ** 2 + ((y - s.cy) / (s.ry + 0.5)) ** 2 <= 1
        : inside(x + 0.5, y + 0.5, s.pts);
      if (hit) colour = s.c;
    }
    return colour;
  };
  const grid = Array.from({ length: N }, (_, y) => Array.from({ length: N }, (_, x) => drawn(x, y)));
  const at = (x: number, y: number) => grid[y]?.[x];
  const runs: Run[] = [];
  for (let y = 0; y < N; y++) {
    const row = grid[y]!.map((c, x) => c ?? (at(x, y - 1) || at(x, y + 1) || at(x - 1, y) || at(x + 1, y) ? outline : undefined));
    for (let x = 0; x < N; ) {
      const colour = row[x];
      let end = x + 1;
      while (end < N && row[end] === colour) end++;
      if (colour) runs.push({ x, y, width: end - x, colour });
      x = end;
    }
  }
  return runs;
}
