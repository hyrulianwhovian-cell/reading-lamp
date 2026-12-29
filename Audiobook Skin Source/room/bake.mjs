// Draws patterns.sksl into the skin's pictures/room.png, two pixels a point.
//   node bake.mjs <folder with the skins site's canvaskit.cjs and canvaskit.wasm, as its skin-lint.mjs fetches them>
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), C = process.argv[2];
const kit = await createRequire(import.meta.url)(path.resolve(C, 'canvaskit.cjs'))({ locateFile: n => path.join(C, n), print() {}, printErr() {} });
const S = 2, PAD = 2;
// Each tile: which, its size in points, and where it goes in pixels. room.sksl has the same places.
const tiles = [[6, 400, 96, 2, 2], [7, 400, 28, 2, 198], [5, 152, 184, 2, 258], [2, 168, 150, 310, 258], [1, 128, 156, 650, 258], [4, 58, 82, 310, 562], [3, 58, 62, 430, 562], [0, 64, 54, 550, 574],
  [14, 200, 96, 2, 732], [11, 120, 120, 406, 732], [12, 104, 120, 650, 732], [8, 72, 72, 2, 928], [10, 64, 64, 150, 928], [13, 88, 112, 406, 976], [9, 96, 140, 586, 976],
  [15, 96, 120, 2, 1262], [17, 104, 120, 426, 1262],
  [18, 128, 120, 638, 1262], [19, 120, 120, 2, 1766], [20, 104, 120, 246, 1766], [21, 112, 120, 458, 1766], [22, 104, 120, 686, 1766],
  [23, 60, 60, 264, 1638], [24, 104, 120, 2, 2010], [25, 104, 120, 458, 2010],
  [40, 120, 120, 214, 2010], [41, 128, 120, 2, 2254], [42, 160, 120, 262, 2254], [43, 120, 120, 2, 2742], [44, 40, 60, 818, 2850], [45, 40, 60, 394, 2986], [46, 60, 60, 478, 2986], [47, 40, 52, 818, 2742], [48, 112, 120, 246, 2742], [49, 120, 120, 474, 2742], [50, 72, 60, 246, 2986], [51, 160, 120, 2, 2498],
  [60, 112, 120, 670, 2010], [61, 128, 120, 326, 2498], [62, 120, 120, 2, 2986], [63, 128, 120, 586, 2498], [64, 160, 120, 586, 2254], [65, 48, 96, 718, 2742], [66, 200, 150, 2, 3230], [67, 200, 150, 406, 3230]];
const fx = kit.RuntimeEffect.Make(fs.readFileSync(path.join(here, 'patterns.sksl'), 'utf8'), e => { console.log(e.slice(0, 900)); process.exit(1); });
const names = [...Array(fx.getUniformCount())].map((_, i) => fx.getUniformName(i));
const W = 908, H = 3534, s = kit.MakeSurface(W, H), c = s.getCanvas(); c.clear(kit.BLACK);
for (const [paper, w, h, x, y] of tiles) {
  const p = new kit.Paint(), u = { origin: [-PAD / S, -PAD / S], paper: [paper], scale: [S] };
  p.setShader(fx.makeShader(names.flatMap(n => u[n]), kit.Matrix.translated(x - PAD, y - PAD)));
  c.drawRect(kit.XYWHRect(x - PAD, y - PAD, w * S + 2 * PAD, h * S + 2 * PAD), p);   // a little over each side, so its edges join
}
// The signs: 26 of them as distances from their edges, three to a cell, one in each of red, green and blue.
{ const Z = 128, F = 4, N = Z * F, R = 12, { metals, surges } = JSON.parse(fs.readFileSync(path.join(here, 'signs.json'), 'utf8')), zlib = await import('node:zlib'), masks = [];
  const order = ['Iron', 'Steel', 'Tin', 'Pewter', 'Zinc', 'Brass', 'Copper', 'Bronze', 'Cadmium', 'Bendalloy', 'Gold', 'Electrum', 'Chromium', 'Nicrosil', 'Aluminum', 'Duralumin'];
  const order2 = ['Adhesion', 'Gravitation', 'Division', 'Abrasion', 'Progression', 'Illumination', 'Transformation', 'Transportation', 'Cohesion', 'Tension'];
  const raw = [];
  for (const n of order) { const t = kit.MakeSurface(1000, 1000), g = t.getCanvas(), ink = new kit.Paint(); ink.setAntiAlias(true); ink.setColor(kit.BLACK); g.clear(kit.WHITE);
    for (const m of metals[n].matchAll(/<path[^>]* d="([^"]+)"/g)) g.drawPath(kit.Path.MakeFromSVGString(m[1]), ink);
    for (const m of metals[n].matchAll(/<circle cx="([^"]+)" cy="([^"]+)" r="([^"]+)"/g)) g.drawCircle(+m[1], +m[2], +m[3], ink);
    for (const m of metals[n].matchAll(/<polygon points="([^"]+)"/g)) { const v = m[1].trim().split(/[\s,]+/); let e = ''; for (let i = 0; i < v.length; i += 2) e += (i ? 'L' : 'M') + v[i] + ' ' + v[i + 1]; g.drawPath(kit.Path.MakeFromSVGString(e + 'Z'), ink); }
    t.flush(); const px = t.makeImageSnapshot().readPixels(0, 0, { width: 1000, height: 1000, colorType: kit.ColorType.RGBA_8888, alphaType: kit.AlphaType.Unpremul, colorSpace: kit.ColorSpace.SRGB });
    raw.push([1000, 1000, (x, y) => px[(y * 1000 + x) * 4] < 128]); }
  for (const n of order2) { const [w, h, , b] = surges[n], z = zlib.inflateSync(Buffer.from(b, 'base64')), hw = w / 2; raw.push([w, h, (x, y) => { const q = y * hw + (x < hw ? x : w - 1 - x); return (z[q >> 3] >> (q & 7) & 1) === 1; }]); }
  const far = f => { const n = f.length, v = new Int32Array(n), z = new Float64Array(n + 1), o = new Float64Array(n); let k = 0; z[0] = -1e20; z[1] = 1e20; for (let q = 1; q < n; q++) { let s; do { const p = v[k]; s = (f[q] + q * q - f[p] - p * p) / (2 * q - 2 * p); } while (s <= z[k] && --k > -1); k++; v[k] = q; z[k] = s; z[k + 1] = 1e20; } k = 0; for (let q = 0; q < n; q++) { while (z[k + 1] < q) k++; o[q] = (q - v[k]) ** 2 + f[v[k]]; } return o; };
  const dist = on => { const g = Float64Array.from(on, v => v ? 0 : 1e9), l = new Float64Array(N); for (let x = 0; x < N; x++) { for (let y = 0; y < N; y++) l[y] = g[y * N + x]; const o = far(l); for (let y = 0; y < N; y++) g[y * N + x] = o[y]; } for (let y = 0; y < N; y++) g.set(far(g.slice(y * N, y * N + N)), y * N); return g; };
  const cells = new Uint8Array(W * 258 * 4).fill(0); for (let i = 3; i < cells.length; i += 4) { const n = i >> 2; cells[i] = n % W > 260 && n / W >= 129 ? 0 : 255; }   // a small tile has the end of the second row
  raw.forEach(([w, h, on], i) => { let x0 = w, x1 = 0, y0 = h, y1 = 0; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (on(x, y)) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const cx = (x0 + x1 + 1) / 2, cy = (y0 + y1 + 1) / 2; let r = 0; for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (on(x, y)) r = Math.max(r, Math.hypot(x + 0.5 - cx, y + 0.5 - cy));
    const k = r / (N * 0.47), m = new Uint8Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = Math.floor(cx + (x + 0.5 - N / 2) * k), v = Math.floor(cy + (y + 0.5 - N / 2) * k); m[y * N + x] = u >= 0 && v >= 0 && u < w && v < h && on(u, v) ? 1 : 0; }
    const out = dist(m), in1 = dist(m.map(v => 1 - v)), c = Math.floor(i / 3), ox = 2 + 129 * (c % 7), oy = 129 * Math.floor(c / 7);
    for (let y = 0; y < Z; y++) for (let x = 0; x < Z; x++) { let d = 0; for (const [a, b] of [[1, 1], [2, 1], [1, 2], [2, 2]]) { const j = (y * F + b) * N + x * F + a; d += (Math.sqrt(in1[j]) - Math.sqrt(out[j])) / 4 / F; } cells[((oy + y) * W + ox + x) * 4 + i % 3] = Math.round(Math.max(0, Math.min(1, 0.5 + d / (2 * R))) * 255); } });
  const im = kit.MakeImage({ width: W, height: 258, colorType: kit.ColorType.RGBA_8888, alphaType: kit.AlphaType.Unpremul, colorSpace: kit.ColorSpace.SRGB }, cells, W * 4); c.drawImage(im, 0, 1506, null); }
s.flush(); fs.writeFileSync(path.join(here, 'room.png'), Buffer.from(s.makeImageSnapshot().encodeToBytes()));
