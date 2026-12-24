// Okna dialogowe, licznik, cel, podpowiedzi i menu pauzy.
import { A, V, text, textW, outlined, wrap, ui, uiSize, world as spr, panel, button, clamp, ease, lerp } from './gfx.js';
import * as inp from './input.js'; import * as snd from './audio.js';
export const NAMES = { wik: 'Wiktoria', wik_joy: 'Wiktoria', santa: 'Mikołaj', baker: 'Pani Halina', lamper: 'Pan Feliks', zosia: 'Zosia', antek: 'Antek', marta: 'Marta', jan: 'Pan Jan', ola: 'Ola', snowman: 'Bolek', owl: 'Sowa Stefania' };
const VOICE = { wik: 1.25, wik_joy: 1.3, santa: .62, baker: 1.02, lamper: .74, zosia: 1.55, antek: 1.42, marta: 1.15, jan: .8, ola: 1.2, snowman: .92, owl: .85 };
const live = document.getElementById('czytnik');
export const D = { on: false }; // aktywny dialog
export function say(who, lines) { return new Promise(ok => open_({ who, lines: [].concat(lines), ok })); }
export function choice(who, line, opts) { return new Promise(ok => open_({ who, lines: [line], opts, sel: 0, ok })); }
function open_(o) { Object.assign(D, { on: true, who: null, lines: [], opts: null, sel: 0, n: 0, page: 0, t: 0, blip: 0, ok: null, ...o }); layout(); D.pages = []; for (const l of D.lines) { const w = wrap(l, D.tw); for (let i = 0; i < w.length; i += D.rows) D.pages.push(w.slice(i, i + D.rows)); } read(); }
const read = () => { if (live) live.textContent = (NAMES[D.who] ? NAMES[D.who] + ': ' : '') + D.pages[D.page].join(' '); };
function layout() { const W = V.W - V.safe.l - V.safe.r, small = W < 300; D.w = Math.min(W - 10, 372); D.rows = small ? 5 : 4; D.h = small ? 88 : 80; D.x = V.safe.l + Math.round((W - D.w) / 2); D.y = V.H - V.safe.b - D.h - 6; D.por = !!D.who; D.tx = D.por ? 78 : 12; D.tw = D.w - D.tx - 12; }
const len = p => p.reduce((s, l) => s + l.length, 0);
export function updateDialog(dt) {
  if (!D.on) return; D.t += dt; const L = len(D.pages[D.page]), last = D.page === D.pages.length - 1;
  if (D.n < L) { const b = Math.floor(D.n); D.n = Math.min(L, D.n + dt * 46); if (Math.floor(D.n) > b && Math.floor(D.n) % 3 === 0 && D.who) snd.play('glos-' + (1 + Math.floor(Math.random() * 4)), .55, (VOICE[D.who] || 1) * (.94 + Math.random() * .12)); }
  let go = inp.pressed('act'), t; while ((t = inp.takeTap())) { go = true; if (D.opts && D.n >= L && D.boxes) { const i = D.boxes.findIndex(b => t.x > b[0] - 4 && t.x < b[0] + b[2] + 4 && t.y > b[1] - 4 && t.y < b[1] + b[3] + 4); if (i < 0) go = false; else D.sel = i; } } inp.eat('act');
  if (D.opts && last) for (const [k, d] of [['left', -1], ['up', -1], ['right', 1], ['down', 1]]) if (inp.pressed(k)) { D.sel = (D.sel + d + D.opts.length) % D.opts.length; snd.play('ruch'); inp.eat(k); }
  if (!go || D.t < .12) return; if (D.n < L) { D.n = L; return; }
  if (!last) { D.page++; D.n = 0; snd.play('dalej', .7); read(); } else { D.on = false; snd.play(D.opts ? 'wybor' : 'dalej', .7); if (live) live.textContent = ''; D.ok?.(D.sel); }
}
export function drawDialog(g) {
  if (!D.on) return; layout(); const k = ease.out(clamp(D.t * 6, 0, 1)), y = D.y + Math.round((1 - k) * 24); g.globalAlpha = k; panel(g, D.x, y, D.w, D.h); let i;
  const s = A.data.ui.snowcap.r; for (i = 4; i < D.w - 4; i += s[2]) { const w = Math.min(s[2], D.w - 4 - i); g.drawImage(A.img.ui, s[0], s[1], w, s[3], D.x + i, y - 4, w, s[3]); }
  if (D.por) { const p = A.data.portraits[D.who].r, py = y + Math.round((D.h - 64) / 2) + 1; g.fillStyle = '#c98a34'; g.fillRect(D.x + 7, py - 1, 66, 66); g.fillStyle = '#120f26'; g.fillRect(D.x + 6, py, 1, 64); g.drawImage(A.img.portraits, ...p, D.x + 8, py, 64, 64); }
  let ty = y + 9; if (D.por) { text(g, NAMES[D.who], D.x + D.tx, ty, '#ffd35a', { shadow: '#120f26' }); ty += 14; } else ty += 4;
  const P = D.pages[D.page]; let left = Math.floor(D.n); P.forEach((l, j) => { if (left > 0) text(g, l, D.x + D.tx, ty + j * 12, '#fff6e6', { n: left, shadow: '#120f26' }); left -= l.length; });
  const full = D.n >= len(P), last = D.page === D.pages.length - 1; if (full && !(D.opts && last)) ui(g, 'next', D.x + D.w - 18, y + D.h - 14 + Math.round(Math.sin(D.t * 6)));
  if (full && D.opts && last) { let x = D.x + D.w - 10; D.boxes = []; const ws = D.opts.map(o => textW(o) + 18); x -= ws.reduce((a, b) => a + b + 6, 0) - 6; D.opts.forEach((o, j) => { button(g, x, y + D.h - 25, ws[j], 18, o, j === D.sel, { snow: false }); D.boxes.push([x, y + D.h - 25, ws[j], 18]); x += ws[j] + 6; }); } g.globalAlpha = 1;
}
// ── powiadomienia ──────────────────────────────────────────────
const T = { q: [], cur: null }; export const toast = (icon, a, b) => T.q.push({ icon, a, b, t: 0 }); export const clearToasts = () => { T.q = []; T.cur = null; };
function drawToast(g, dt) {
  if (!T.cur) T.cur = T.q.shift(); const c = T.cur; if (!c) return; c.t += dt; if (c.t > 2.9) { T.cur = null; return; } const w = Math.max(textW(c.a), textW(c.b || '')) + 48, k = ease.out(clamp(c.t * 4, 0, 1)) * ease.out(clamp((2.9 - c.t) * 4, 0, 1)), x = V.safe.l + (V.W - V.safe.l - V.safe.r - w) / 2, y = V.safe.t + 52 - (1 - k) * 24;
  g.globalAlpha = k; panel(g, x, y, w, 32); spr(g, c.icon, x + 21, y + 24 + Math.round(Math.sin(c.t * 5))); text(g, c.a, x + 38, y + 4 + (c.b ? 0 : 6), '#ffd35a'); if (c.b) text(g, c.b, x + 38, y + 15, '#fff6e6'); g.globalAlpha = 1;
}
// ── HUD ────────────────────────────────────────────────────────
let gk = 0, og = -1, ot = 0, last = '';
export function drawHud(g, G, dt, vis) {
  const S = G.story.S, x = V.safe.l + 7, y = V.safe.t + 6; G.hudA = lerp(G.hudA ?? 0, vis ? 1 : 0, 1 - Math.exp(-7 * dt)); const a = G.hudA; if (a < .02) { drawToast(g, dt); return; } g.globalAlpha = a; const n = S.gifts.length; if (n !== og) { gk = og < 0 ? 0 : 1; og = n; } gk = Math.max(0, gk - dt * 2.2);
  if (S.intro) { ui(g, 'gift', x, y - Math.round(Math.sin(gk * 3.14) * 5)); outlined(g, `${n}/8`, x + 14, y - 1, gk > 0 ? '#ffd35a' : '#fff6e6'); for (let i = 0; i < 4; i++) { const has = S.orn.includes(i), q = A.data.world['orn' + i], X = x + 48 + i * 17; g.globalAlpha = a * (has ? 1 : .32); if (!has) g.filter = 'none'; g.drawImage(A.img.world, ...q.r, X - Math.round(q.r[2] / 2), y - 4, q.r[2], q.r[3]); g.globalAlpha = a; } }
  const goal = G.story.goal(); if (goal?.text) { if (goal.text !== last) { last = goal.text; ot = 0; } ot += dt; const maxw = Math.min(230, V.W - V.safe.l - V.safe.r - 48), L = wrap(goal.text, maxw), yy = y + (S.intro ? 18 : 2); g.globalAlpha = a * clamp(ot * 3, 0, 1); ui(g, 'sel', x + 1 + (ot < 3 ? Math.round(Math.abs(Math.sin(ot * 6)) * 2) : 0), yy + 3); L.forEach((l, i) => outlined(g, l, x + 11, yy + i * 11, ot < 3 ? '#ffd35a' : '#dbe5ff')); }
  g.globalAlpha = 1; drawToast(g, dt);
}
export function drawPointer(g, G) { // delikatna strzałka do celu na krawędzi ekranu
  if (!G.opts.hints) return; const w = G.world, t = G.story.goal(), q = t && G.story.route(t); if (!q) return; const sx = q.x - w.cx, sy = q.y - w.cy - 30, m = 26, T = w.t, R = A.data.ui.arrow.r; const top = V.safe.t + 46, bot = V.H - V.safe.b - 22; const on = sx > m && sx < V.W - m && sy > top - 26 && sy < bot;
  const px = w.player.x - w.cx, py = w.player.y - w.cy - 18; if (Math.hypot(q.x - w.player.x, q.y - w.player.y) < 34) return; g.save(); if (on) { g.translate(Math.round(sx), Math.round(sy - 12 - Math.abs(Math.sin(T * 3.4)) * 5)); g.rotate(Math.PI); } else { const an = Math.atan2(sy + 14 - py, sx - px); const c = Math.cos(an), s = Math.sin(an), k = Math.min(c > 0 ? (V.W - m - V.safe.r - px) / c : c < 0 ? (px - m - V.safe.l) / -c : 1e9, s > 0 ? (bot - py) / s : s < 0 ? (py - top) / -s : 1e9); g.globalAlpha = .8 + .2 * Math.sin(T * 4); g.translate(Math.round(px + c * k), Math.round(py + s * k)); g.rotate(Math.round((an + Math.PI / 2) / (Math.PI / 4)) * Math.PI / 4); }
  g.drawImage(A.img.ui, ...R, -4, -4, R[2], R[3]); g.restore();
}
export function drawPrompt(g, G) {
  const u = G.near; if (!u || D.on) return; const w = G.world, x = u.x - w.cx, y = u.y - w.cy - (u.h || 44) - Math.round(Math.abs(Math.sin(w.t * 3)) * 2), lab = u.label, lw = textW(lab), tw = lw + (inp.I.showTouch ? 0 : 22); const X = clamp(x - tw / 2, 4 + V.safe.l, V.W - tw - 4 - V.safe.r); if (!inp.I.showTouch) { ui(g, 'key', X, y); text(g, 'E', X + 9, y - 1, '#34468a', { align: 'c' }); } outlined(g, lab, X + (inp.I.showTouch ? 0 : 22), y + 1, '#fff6e6');
}
// ── menu ───────────────────────────────────────────────────────
export class Menu {
  constructor(items, o = {}) { this.items = items; this.sel = 0; this.t = 0; Object.assign(this, { w: 156, h: 20, gap: 7 }, o); }
  place(cx, y) { this.boxes = this.items.map((it, i) => [Math.round(cx - this.w / 2), Math.round(y + i * (this.h + this.gap)), this.w, this.h]); }
  update(dt) {
    this.t += dt; if (!this.boxes || this.t < .2) { while (inp.takeTap()); return; } const n = this.items.length; if (inp.pressed('down')) { this.sel = (this.sel + 1) % n; snd.play('ruch'); } if (inp.pressed('up')) { this.sel = (this.sel + n - 1) % n; snd.play('ruch'); }
    const at = p => this.boxes.findIndex(b => p.x >= b[0] && p.x <= b[0] + b[2] && p.y >= b[1] - 3 && p.y <= b[1] + b[3] + 3); const h = inp.I.hover; if (h && (h.x !== this.hx || h.y !== this.hy)) { this.hx = h.x; this.hy = h.y; const i = at(h); if (i >= 0 && i !== this.sel) { this.sel = i; } }
    const it = this.items[this.sel]; if (it.adj && (inp.pressed('left') || inp.pressed('right'))) { it.adj(inp.pressed('left') ? -1 : 1); snd.play('ruch'); }
    let t, go = inp.pressed('act'); while ((t = inp.takeTap())) { const i = at(t); if (i >= 0) { this.sel = i; go = true; } } if (go) { inp.eat('act'); snd.play('wybor'); (this.items[this.sel].adj ? () => this.items[this.sel].adj(1, true) : this.items[this.sel].fn)(); }
  }
  draw(g, a = 1) { g.globalAlpha = a; this.items.forEach((it, i) => { const b = this.boxes[i]; button(g, ...b, typeof it.label === 'function' ? it.label() : it.label, i === this.sel); }); g.globalAlpha = 1; }
}
export const bars = n => ['wył.', '♥', '♥♥', '♥♥♥'][n];
export function drawPause(g, G, menu, k) {
  g.globalAlpha = .62 * k; g.fillStyle = '#0a0d26'; g.fillRect(0, 0, V.W, V.H); g.globalAlpha = 1; const S = G.story.S, tall = V.H > V.W, w = tall ? Math.min(210, V.W - 14) : Math.min(396, V.W - V.safe.l - V.safe.r - 16), h = tall ? 300 : 192, x = Math.round((V.W - w) / 2), y = Math.round((V.H - h) / 2 + (1 - ease.out(k)) * 20); panel(g, x, y, w, h);
  outlined(g, 'Pauza', x + w / 2, y + 6, '#ffd35a', '#120f26', { align: 'c', big: true }); const jx = x + 14, jy = y + 38, jw = tall ? w - 28 : 178; const R = G.story.journal(); let yy = jy; R.forEach((r, i) => { const q = A.data.world['orn' + r.i]; g.globalAlpha = r.done ? 1 : .35; g.drawImage(A.img.world, ...q.r, jx, yy - 3, q.r[2], q.r[3]); g.globalAlpha = 1; text(g, r.name, jx + 23, yy - 3, r.done ? '#ffd35a' : '#fff6e6'); const L = wrap(r.st, jw - 23).slice(0, 2); L.forEach((l, j) => text(g, l, jx + 23, yy + 7 + j * 10, '#9fb2e0')); yy += tall ? 27 : 32; });
  text(g, `Prezenty: ${S.gifts.length}/8   Sekrety: ${S.secrets.length}/3`, jx, y + (tall ? 146 : h - 24), '#dbe5ff'); menu.w = tall ? 170 : 156; if (tall) menu.place(x + w / 2, y + 168); else menu.place(x + w - 14 - menu.w / 2, jy); menu.draw(g);
}
