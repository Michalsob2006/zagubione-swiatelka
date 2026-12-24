// Ładowanie zasobów, tekst pikselowy, ramki i światła.
export const A = { img: {}, data: null };
export const V = { W: 480, H: 270, scale: 4, safe: { l: 0, r: 0, t: 0, b: 0 }, touch: false };

const IMGS = ['world', 'world_e', 'chars', 'ui', 'portraits', 'font', 'fontbig', 'ground_town', 'ground_forest', 'ground_bakery',
  'layer_sky', 'layer_mountains', 'layer_farwood', 'layer_village', 'layer_village_e', 'layer_hill'];
export const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, w); c.height = Math.max(1, h); return c; };
export const g2 = (c, o) => { const g = c.getContext('2d', o); g.imageSmoothingEnabled = false; return g; };

export async function loadAll(onProgress) {
  let done = 0; const total = IMGS.length + 1; const tick = () => onProgress(++done / total);
  const js = fetch('assets/data.json').then(r => { if (!r.ok) throw new Error('data.json ' + r.status); return r.json(); }).then(j => { A.data = j; tick(); });
  const im = IMGS.map(n => new Promise((ok, no) => {
    const i = new Image(); i.onload = () => { A.img[n] = i; tick(); ok(); }; i.onerror = () => no(new Error('Nie wczytano ' + n)); i.src = `assets/${n}.png`;
  }));
  await Promise.all([js, ...im]);
}

// ── tekst ──────────────────────────────────────────────────────
const tints = new Map();
function tinted(name, color) {
  const k = name + color; let c = tints.get(k); if (c) return c;
  const s = A.img[name]; c = mk(s.width, s.height); const g = g2(c);
  g.drawImage(s, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = color; g.fillRect(0, 0, c.width, c.height);
  tints.set(k, c); return c;
}
const font = big => A.data[big ? 'fontbig' : 'font'];
export function textW(s, big) { const f = font(big), sp = big ? 2 : 1; let w = 0; for (const ch of s) w += (f.g[ch] || f.g['?'])[2] + sp; return Math.max(0, w - sp); }
export function text(g, s, x, y, color = '#fff6e6', o = {}) {
  const f = font(o.big), src = tinted(o.big ? 'fontbig' : 'font', color), sp = o.big ? 2 : 1;
  if (o.align === 'c') x -= textW(s, o.big) / 2; else if (o.align === 'r') x -= textW(s, o.big);
  x = Math.round(x); y = Math.round(y);
  if (o.shadow) text(g, s, x + (o.big ? 2 : 1), y + (o.big ? 2 : 1), o.shadow, { big: o.big });
  let i = 0; for (const ch of s) {
    if (o.n !== undefined && i >= o.n) break;
    const q = f.g[ch] || f.g['?']; if (ch !== ' ') g.drawImage(src, q[0], q[1], q[2], f.h, x, y + (o.wave ? Math.round(Math.sin(o.wave + i * .6) * 1.4) : 0), q[2], f.h);
    x += q[2] + sp; i++;
  }
}
export function outlined(g, s, x, y, color, out = '#120f26', o = {}) {
  if (o.align === 'c') x -= textW(s, o.big) / 2; else if (o.align === 'r') x -= textW(s, o.big);
  const p = { ...o, align: undefined }; for (const [a, b] of [[-1, 0], [1, 0], [0, -1], [0, 1], [1, 1], [-1, 1]]) text(g, s, x + a, y + b, out, p); text(g, s, x, y, color, p);
}
export function wrap(s, w, big) {
  const out = []; for (const par of s.split('|')) {
    let l = ''; for (const word of par.split(' ')) { const t = l ? l + ' ' + word : word; if (textW(t, big) > w && l) { out.push(l); l = word; } else l = t; }
    out.push(l);
  } return out;
}
// ── atlasy ─────────────────────────────────────────────────────
export function ui(g, n, x, y) { const s = A.data.ui[n].r; g.drawImage(A.img.ui, s[0], s[1], s[2], s[3], Math.round(x), Math.round(y), s[2], s[3]); }
export const uiSize = n => A.data.ui[n].r.slice(2);
export function world(g, n, x, y, sheet = 'world') { const s = A.data.world[n]; g.drawImage(A.img[sheet], ...s.r, Math.round(x) + s.o[0], Math.round(y) + s.o[1], s.r[2], s.r[3]); }
export function chr(g, k, x, y, flip) {
  const s = A.data.chars[k]; x = Math.round(x); y = Math.round(y);
  if (!flip) g.drawImage(A.img.chars, ...s.r, x + s.o[0], y + s.o[1], s.r[2], s.r[3]);
  else { g.save(); g.translate(x, 0); g.scale(-1, 1); g.drawImage(A.img.chars, ...s.r, s.o[0], y + s.o[1], s.r[2], s.r[3]); g.restore(); }
}
export function nine(g, n, x, y, w, h, b) {
  const [sx, sy, sw, sh] = A.data.ui[n].r, I = A.img.ui; x = Math.round(x); y = Math.round(y); w = Math.round(w); h = Math.round(h);
  const X = [[sx, b, x, b], [sx + b, sw - 2 * b, x + b, w - 2 * b], [sx + sw - b, b, x + w - b, b]], Y = [[sy, b, y, b], [sy + b, sh - 2 * b, y + b, h - 2 * b], [sy + sh - b, b, y + h - b, b]];
  for (const [ax, aw, dx, dw] of X) for (const [ay, ah, dy, dh] of Y) if (dw > 0 && dh > 0) g.drawImage(I, ax, ay, aw, ah, dx, dy, dw, dh);
}
export const panel = (g, x, y, w, h) => nine(g, 'panel', x, y, w, h, 8);
export function button(g, x, y, w, h, label, hot, o = {}) {
  nine(g, hot ? 'btn1' : 'btn0', x, y, w, h, 4); text(g, label, x + w / 2, y + Math.floor((h - 13) / 2) - 1, hot ? '#ffffff' : '#dbe5ff', { align: 'c', shadow: hot ? '#7a1830' : '#1b2350' });
  if (hot && o.snow !== false) { const [, , sw] = [0, 0, uiSize('snowcap')[0]]; const s = A.data.ui.snowcap.r; for (let i = 2; i < w - 2; i += sw) g.drawImage(A.img.ui, s[0], s[1], Math.min(sw, w - 2 - i), s[3], Math.round(x + i), Math.round(y - 4), Math.min(sw, w - 2 - i), s[3]); }
}
// ── napisy ozdobne: gradient, obrys, czapy śniegu ──────────────
const fancyCache = new Map();
export function fancy(str, scale = 1, pal = ['#fff8dc', '#ffe9a6', '#ffd06a', '#f2a63c'], out = '#3a1838') {
  const k = str + scale + pal[0] + out; if (fancyCache.has(k)) return fancyCache.get(k);
  const w = textW(str, true), h = font(true).h, t = mk(w, h); text(g2(t), str, 0, 0, '#ffffff', { big: true });
  const P = 5, W = w * scale + P * 2, H = h * scale + P * 2, m = new Uint8Array(W * H), src = t.getContext('2d').getImageData(0, 0, w, h).data;
  for (let y = 0; y < h * scale; y++) for (let x = 0; x < w * scale; x++) if (src[((y / scale | 0) * w + (x / scale | 0)) * 4 + 3]) m[(y + P) * W + x + P] = 1;
  const c = mk(W, H), g = c.getContext('2d'), I = g.createImageData(W, H), rgb = q => [parseInt(q.slice(1, 3), 16), parseInt(q.slice(3, 5), 16), parseInt(q.slice(5, 7), 16)];
  const put = (i, q) => { const [r, gg, b] = rgb(q); I.data[i * 4] = r; I.data[i * 4 + 1] = gg; I.data[i * 4 + 2] = b; I.data[i * 4 + 3] = 255; };
  let y0 = H, y1 = 0; for (let i = 0; i < m.length; i++) if (m[i]) { const y = i / W | 0; y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  const R = scale > 1 ? 2 : 1; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { // obrys
    if (m[y * W + x]) continue; let hit = 0; for (let b = -R - 1; b <= R && !hit; b++) for (let a = -R; a <= R; a++) { const X = x + a, Y = y + b; if (X >= 0 && Y >= 0 && X < W && Y < H && m[Y * W + X] && Math.abs(a) + Math.abs(b) <= R + 1) { hit = 1; break; } }
    if (hit) put(y * W + x, out);
  }
  let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x; if (!m[i]) continue; const v = (y - y0) / (y1 - y0 + 1) * pal.length, b = ((x + y) % 2) * .35; put(i, pal[Math.min(pal.length - 1, Math.floor(v + b - .17) < 0 ? 0 : Math.floor(v + b - .17))]); if (y + 1 < H && !m[i + W]) put(i, '#b8662f'); }
  for (let x = 1; x < W - 1; x++) for (let y = 2; y < H - 1; y++) { const i = y * W + x; if (m[i] && !m[i - W]) { let above = 0; for (let b = 1; b < 14 * scale && y - b >= 0; b++) if (m[i - b * W]) { above = 1; break; } if (above) continue; let run = 0; for (let a = -3; a <= 3; a++) if (m[i + a] && !m[i + a - W]) run++; if (run < 3) continue; const e = (m[i - 1] && !m[i - 1 - W]) && (m[i + 1] && !m[i + 1 - W]); put(i, '#ffffff'); if (e) put(i - W, '#ffffff'); if (scale > 1) { put(i + W, '#ffffff'); if (rnd() < .45) put(i + 2 * W, '#dbe8fb'); else if (e) put(i + 2 * W, '#c6d8f2'); if (e && rnd() < .8) put(i - 2 * W, '#ffffff'); } else if (rnd() < .4) put(i + W, '#dbe8fb'); } }
  g.putImageData(I, 0, 0); fancyCache.set(k, c); return c;
}
// ── światła: stopniowany gradient z ditherem, żeby pasował do pikseli ──
const lights = new Map(); const B = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
export function light(col, r) {
  r = Math.round(r); const k = col + r; let c = lights.get(k); if (c) return c;
  c = mk(r * 2, r * 2); const g = c.getContext('2d'), I = g.createImageData(r * 2, r * 2), n = 9, [R, G, Bl] = [1, 3, 5].map(i => parseInt(col.slice(i, i + 2), 16));
  for (let y = 0; y < r * 2; y++) for (let x = 0; x < r * 2; x++) {
    const d = Math.hypot(x - r + .5, (y - r + .5)) / r; if (d >= 1) continue; let v = (1 - d); v = v * v * (1.6 - .6 * v);
    const q = v * n, f = Math.floor(q), s = Math.min(1, (f + (q - f > (B[(y & 3) * 4 + (x & 3)] + .5) / 16 ? 1 : 0)) / n), i = (y * r * 2 + x) * 4;
    I.data[i] = R * s; I.data[i + 1] = G * s; I.data[i + 2] = Bl * s; I.data[i + 3] = 255;
  }
  g.putImageData(I, 0, 0); lights.set(k, c); return c;
}
export function addLight(g, x, y, r, col, a = 1) { const c = light(col, r); g.globalAlpha = Math.min(1, a); g.drawImage(c, Math.round(x - c.width / 2), Math.round(y - c.height / 2)); g.globalAlpha = 1; }
export const lerp = (a, b, t) => a + (b - a) * t, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const ease = { out: t => 1 - (1 - t) ** 3, io: t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2, back: t => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2 };
export const BULB = ['#ff5a5a', '#ffd35a', '#6fe08a', '#6fb8ff', '#ff9ad0'];
