// Świat gry: mapa, kolizje, postacie, cząsteczki, światło i kolejność rysowania.
import { A, V, mk, g2, world as spr, chr, ui, addLight, lerp, clamp, BULB, light, ease } from './gfx.js';
import * as snd from './audio.js';
const unrle = a => { let n = 0; for (let i = 1; i < a.length; i += 2) n += a[i]; const o = new Uint8Array(n); let p = 0; for (let i = 0; i < a.length; i += 2) { o.fill(a[i], p, p + a[i + 1]); p += a[i + 1]; } return o; };
const RIVER = [[1140, -30], [1112, 140], [1078, 300], [1094, 450], [1100, 600], [1076, 760], [1012, 900], [984, 1090]];
const riverX = y => { for (let i = 1; i < RIVER.length; i++) if (y <= RIVER[i][0 + 1]) { const [a, b] = [RIVER[i - 1], RIVER[i]]; return lerp(a[0], b[0], (y - a[1]) / (b[1] - a[1])); } return 984; };
const AMB = { town: [82, 98, 172], forest: [66, 92, 150], bakery: [168, 128, 132] };
const cache = {};
let L, E, F; // warstwy: światło, świecące piksele, pomocnicza

export class Actor {
  constructor(o) { Object.assign(this, { dir: 'down', flip: false, anim: 'idle', t: Math.random() * 3, dist: 0, vx: 0, vy: 0, z: 0, solid: true, sh: 22, speed: 40 }, o); }
  face(x, y) { const dx = x - this.x, dy = y - this.y; if (Math.abs(dx) > Math.abs(dy) * .9) { this.dir = 'side'; this.flip = dx < 0; } else this.dir = dy < 0 ? 'up' : 'down'; }
  frame() {
    const an = A.data.anims[this.sheet]; let n = this.anim;
    if (n === 'walk' || n === 'idle') { n = `${n}_${this.dir}`; if (!an[n]) n = an[`${this.anim}_side`] && this.anim === 'walk' ? 'walk_side' : an.idle_down ? 'idle_down' : 'idle_side'; }
    const f = an[n] || an.idle_down; let i;
    if (this.anim === 'walk') i = Math.floor(this.dist / (this.stride || 4.4)) % f.length;
    else if (this.anim === 'idle') i = (this.t % 3.9 < .13 && f[2]) ? 2 : (this.t % 1.9 < .95 ? 0 : 1);
    else { i = Math.floor(this.t * (this.fps || 8)); i = this.loop ? i % f.length : Math.min(i, f.length - 1); }
    return f[i % f.length];
  }
  play(anim, fps = 8, loop = false) { this.anim = anim; this.fps = fps; this.loop = loop; this.t = 0; }
  go(x, y) { return new Promise(ok => { this.goal = { x, y, ok }; }); }
  step(dt, w) {
    this.t += dt; this.think?.(dt, w);
    if (this.goal) {
      const dx = this.goal.x - this.x, dy = this.goal.y - this.y, d = Math.hypot(dx, dy), s = this.speed * dt;
      if (d <= s) { this.x = this.goal.x; this.y = this.goal.y; const ok = this.goal.ok; this.goal = null; this.anim = 'idle'; ok?.(); }
      else { this.x += dx / d * s; this.y += dy / d * s; this.dist += s; this.anim = 'walk'; this.face(this.goal.x, this.goal.y); }
    }
  }
}

export class World {
  constructor(name, story) {
    this.name = name; this.story = story; const m = this.m = A.data.maps[name]; this.w = m.w; this.h = m.h;
    if (!cache[name]) cache[name] = { solid: unrle(m.solid), zone: unrle(m.zone) }; Object.assign(this, cache[name]); this.gw = m.w / m.gs | 0;
    this.objs = m.objs.map(o => { const s = A.data.world[o.s]; return { ...o, spr: s, a: 1, g: this.group(o), tall: s.r[3] > 46 }; }); this.byId = {}; for (const o of this.objs) if (o.id) this.byId[o.id] = o;
    this.actors = []; this.items = []; this.uses = []; this.parts = []; this.steps = []; this.blocks = []; this.cam = { x: 0, y: 0, ox: 0, oy: 0, focus: null }; this.t = 0; this.wave = null; this.dim = 1; this.shake = 0; this.snowK = 1; this.glint = 0;
    this.wires = (m.wires || []).filter(w => Math.abs(w.b[0] - w.a[0]) > Math.abs(w.b[1] - w.a[1]) * .35).map(w => { const n = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), p = []; for (let i = 0; i <= n; i++) { const t = i / n; p.push([Math.round(lerp(w.a[0], w.b[0], t)), Math.round(lerp(w.a[1], w.b[1], t) + 64 * t * (1 - t) * Math.min(1, n / 130))]); } return { g: w.g, p, y: Math.max(w.a[1], w.b[1]) }; });
    this.smoke = []; for (const o of this.objs) for (const q of o.spr.smoke || []) this.smoke.push({ x: o.x + q[0], y: o.y + q[1], t: Math.random() });
    if (name === 'town') { this.waves = Array.from({ length: 150 }, (_, i) => ({ x: (i * 37) % 74 - 37, y: (i * 97.3) % 1100, l: 3 + i * 7 % 9, s: 10 + i % 7 })); this.floes = Array.from({ length: 7 }, (_, i) => ({ y: i * 160, k: i % 3, d: (i * 13) % 26 - 13 })); }
    this.flakes = Array.from({ length: 260 }, (_, i) => ({ x: Math.random() * 1000, y: Math.random() * 1000, l: i % 3, p: Math.random() * 6.3 }));
    this.birds = [];
  }
  group(o) { if (this.name !== 'town') return 'on'; if (o.s === 'tree') return 'tree'; if (o.s.startsWith('stall')) return 3; if (o.x > 1020) return 4; if (o.y > 690) return o.x > 760 ? 3 : 2; return o.x < 330 && o.y > 600 ? 2 : 1; }
  cell(a, x, y) { const i = x / 4 | 0, j = y / 4 | 0; return x < 0 || y < 0 || i >= this.gw || j * 4 >= this.h ? 255 : a[j * this.gw + i]; }
  zoneAt(x, y) { return this.cell(this.zone, x, y); }
  blocked(x, y) { // prostokąt stóp 10×6
    for (const [a, b] of [[-5, -5], [0, -5], [4.9, -5], [-5, 0], [0, 0], [4.9, 0], [-5, -2.5], [4.9, -2.5]]) if (this.cell(this.solid, x + a, y + b)) return true;
    for (const r of this.blocks) if (x + 5 > r.x && x - 5 < r.x + r.w && y > r.y && y - 5 < r.y + r.h) return true; return false;
  }
  lit(g, x, y) { if (this.wave != null) return Math.hypot(x - 690, (y - 520) * 1.25) < this.wave; return g === 'on' || this.story.lit(g); }

  // ── ruch gracza ─────────────────────────
  move(p, ix, iy, dt) {
    const z = this.zoneAt(p.x, p.y), iceNow = z === 3, sp = 94, k = iceNow ? 1.5 : 13; p.zone = z; const tx = ix * sp * (iceNow ? 1.25 : 1), ty = iy * sp * (iceNow ? 1.25 : 1) * .92;
    p.vx = lerp(p.vx, tx, 1 - Math.exp(-k * dt)); p.vy = lerp(p.vy, ty, 1 - Math.exp(-k * dt)); if (!ix && Math.abs(p.vx) < 2) p.vx = 0; if (!iy && Math.abs(p.vy) < 2) p.vy = 0;
    const ox = p.x, oy = p.y, n = Math.max(1, Math.ceil(Math.max(Math.abs(p.vx), Math.abs(p.vy)) * dt / 2)); let mx = p.vx * dt / n, my = p.vy * dt / n;
    for (let i = 0; i < n; i++) {
      if (mx) { if (!this.blocked(p.x + mx, p.y)) p.x += mx; else { let ok = 0; if (Math.abs(iy) < .3) for (const s of [1, -1]) if (!ok && !this.blocked(p.x + mx, p.y + s * 5) && !this.blocked(p.x, p.y + s)) { p.y += s * Math.abs(mx) * .7; ok = 1; } if (!ok) p.vx *= iceNow ? -.25 : 0; if (!ok) mx = 0; } }
      if (my) { if (!this.blocked(p.x, p.y + my)) p.y += my; else { let ok = 0; if (Math.abs(ix) < .3) for (const s of [1, -1]) if (!ok && !this.blocked(p.x + s * 6, p.y + my) && !this.blocked(p.x + s, p.y)) { p.x += s * Math.abs(my) * .7; ok = 1; } if (!ok) p.vy *= iceNow ? -.25 : 0; if (!ok) my = 0; } }
    }
    for (const a of this.actors) { if (a === p || !a.solid) continue; const dx = p.x - a.x, dy = (p.y - a.y) * 1.5, d = Math.hypot(dx, dy); if (d < 13 && d > .01) { const q = (13 - d) / d, sl = (ix || iy) ? 46 * dt : 0; const nx = p.x + dx * q - (Math.abs(iy) >= Math.abs(ix) ? -Math.sign(dx || 1) * sl : 0), ny = p.y + dy * q / 1.5 + (Math.abs(ix) > Math.abs(iy) ? Math.sign(dy || 1) * sl : 0); if (!this.blocked(nx, ny)) { p.x = nx; p.y = ny; } else { p.x = ox; p.y = oy; } } }
    const d = Math.hypot(p.x - ox, p.y - oy); p.dist += d; const want = Math.hypot(ix, iy) > .12;
    if (want) { if (Math.abs(ix) > Math.abs(iy) * (p.dir === 'side' ? .8 : 1.2)) { p.dir = 'side'; p.flip = ix < 0; } else p.dir = iy < 0 ? 'up' : 'down'; }
    const an = want && (d > .05 * dt * 60 || iceNow) ? 'walk' : 'idle'; if (p.anim !== an) { p.anim = an; if (an === 'idle') p.t = .3; else p.dist = 4.4; p.stepAt = p.dist + (an === 'walk' ? 9 : 0); }
    if (iceNow && Math.hypot(p.vx, p.vy) > 60) { p.slide = (p.slide || 0) - dt; if (p.slide <= 0) { snd.play('slizg', .8, .9 + Math.random() * .25); p.slide = .5; } if (Math.random() < dt * 14) this.puff(p.x - p.vx * .06, p.y, 1, '#e8f4ff'); }
    if (an === 'walk' && p.dist > p.stepAt) { p.stepAt = p.dist + 17.6; p.foot = !p.foot; this.footstep(p, z); }
  }
  footstep(p, z) {
    const r = 1 + Math.random() * 3 | 0; if (z === 2 || z === 4) snd.play('krok-drewno-' + r, z === 4 ? .8 : .55, .9 + Math.random() * .2); else if (z !== 3) snd.play('krok-snieg-' + r, .8, .9 + Math.random() * .2);
    if (z === 0 || z === 1) { const s = p.foot ? 3 : -3, side = p.dir === 'side'; this.steps.push({ x: p.x + (side ? 0 : s), y: p.y - (side ? (p.foot ? 0 : 3) : 1), side, t: 0 }); if (this.steps.length > 260) this.steps.shift(); if (z === 0) this.puff(p.x + (side ? 0 : s), p.y, 2, '#e9f0fb', .5); }
  }
  // ── cząsteczki ──────────────────────────
  part(o) { if (this.parts.length < 520) this.parts.push({ vx: 0, vy: 0, g: 0, t: 0, life: 1, c: '#ffffff', s: 1, ...o }); }
  puff(x, y, n, c, k = 1) { for (let i = 0; i < n; i++) this.part({ x: x + (Math.random() - .5) * 6, y: y - 1, vx: (Math.random() - .5) * 26 * k, vy: -Math.random() * 22 * k, g: 60, life: .25 + Math.random() * .25, c }); }
  burst(x, y, n = 18, cols = ['#fff6c8', '#ffd35a', '#ffffff'], sp = 60) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.28, v = sp * (.3 + Math.random() * .8); this.part({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v * .8 - 14, g: 46, life: .6 + Math.random() * .7, c: cols[i % cols.length], glow: 1, star: i % 3 === 0, drag: 1.8 }); } }

  // ── aktualizacja ────────────────────────
  update(dt) {
    this.t += dt; for (const a of this.actors) a.step(dt, this); for (const i of this.items) i.t += dt; for (const s of this.steps) s.t += dt; while (this.steps[0]?.t > 45) this.steps.shift();
    for (const s of this.smoke) { s.t -= dt; if (s.t <= 0 && this.near(s.x, s.y, 60)) { s.t = .55 + Math.random() * .3; this.part({ x: s.x, y: s.y, vx: 5 + Math.random() * 5, vy: -13 - Math.random() * 4, life: 3 + Math.random(), smoke: 1 }); } }
    for (const id of ['fire', 'fire2']) { const f = this.byId[id]; if (f && Math.random() < dt * 5) this.part({ x: f.x + Math.random() * 8 - 4, y: f.y - 18, vx: Math.random() * 10 - 3, vy: -26 - Math.random() * 18, life: .9, c: Math.random() < .5 ? '#ffb83e' : '#ff7a2e', glow: 1, wob: 1 }); }
    this.glint -= dt; if (this.glint < 0 && this.name !== 'bakery') { this.glint = .11; const x = this.cx + Math.random() * V.W, y = this.cy + Math.random() * V.H, z = this.zoneAt(x, y); if (z === 0 || z === 3) this.part({ x, y, life: .7, twk: 1, glow: 1, c: '#f4f9ff' }); }
    for (const b of this.birds) this.bird(b, dt);
    let j = 0; for (const p of this.parts) { p.t += dt; if (p.t >= p.life) continue; p.vy += p.g * dt; if (p.drag) { p.vx *= 1 - p.drag * dt; p.vy *= 1 - p.drag * dt; } p.x += (p.vx + (p.wob ? Math.sin(p.t * 9 + p.y) * 12 : 0)) * dt; p.y += p.vy * dt; this.parts[j++] = p; } this.parts.length = j;
    this.shake = Math.max(0, this.shake - dt * 2);
    const P = this.player; if (P) for (const o of this.objs) { let a = 1; if (o.tall && o.y > P.y) { const s = o.spr, x = o.x + s.o[0], y = o.y + s.o[1], in_ = s.r[2] * .12; if (P.x > x + in_ - 4 && P.x < x + s.r[2] - in_ + 4 && P.y - 4 > y + (o.s[0] === 'f' || o.s === 'tree' ? s.r[3] * .2 : 0) && P.y - 24 < y + s.r[3]) a = .38; } if (o.a !== a) o.a = Math.abs(o.a - a) < .03 ? a : lerp(o.a, a, 1 - Math.exp(-10 * dt)); }
  }
  bird(b, dt) {
    const P = this.player; b.t = (b.t || 0) + dt; if (b.fly) { b.x += b.vx * dt; b.y += b.vy * dt; b.vy -= 20 * dt; if (b.t > 14 && !this.near(b.hx, b.hy, 20)) { b.fly = 0; b.x = b.hx; b.y = b.hy; } }
    else if (!b.tame && P && Math.hypot(P.x - b.x, P.y - b.y) < 36) { b.fly = 1; b.t = 0; b.vx = (b.x < P.x ? -1 : 1) * (50 + Math.random() * 30); b.vy = -34; } else if (Math.random() < dt * .5) { b.x += Math.random() * 6 - 3; b.flip = Math.random() < .5; }
  }
  near(x, y, m) { return x > this.cx - m && x < this.cx + V.W + m && y > this.cy - m && y < this.cy + V.H + m + 30; }
  camera(dt, snap) {
    const c = this.cam, f = c.focus || this.player, tx = f.x + (c.focus ? 0 : clamp((this.player.vx || 0) * .28, -24, 24)), ty = f.y - 16 + (c.focus ? 0 : clamp((this.player.vy || 0) * .22, -14, 14)); const k = snap ? 1 : 1 - Math.exp(-(c.k || 4.2) * dt); c.x = lerp(c.x, tx, k); c.y = lerp(c.y, ty, k);
    const lim = (v, view, size) => size <= view ? size / 2 : clamp(v, view / 2, size - view / 2); let x = lim(c.x, V.W, this.w), y = lim(c.y, V.H, this.h);
    // kamera trzyma się siatki pikseli gracza - bez drgań postaci
    const bx = Math.round(f.x), by = Math.round(f.y), h = (v, o) => Math.abs(v - o) > .75 ? Math.round(v) : o; c.ox = h(x - f.x, c.ox); c.oy = h(y - f.y, c.oy); x = lim(bx + c.ox, V.W, this.w); y = lim(by + c.oy, V.H, this.h);
    this.cx = Math.floor(x - V.W / 2); this.cy = Math.floor(y - V.H / 2); if (this.shake > 0) { this.cx += Math.round(Math.sin(this.t * 50) * this.shake * 2); }
  }

  // ── rysowanie ───────────────────────────
  draw(g) {
    const W = V.W, H = V.H, cx = this.cx, cy = this.cy, T = this.t; if (!L || L.width !== W || L.height !== H) { L = mk(W, H); E = mk(W, H); F = mk(W, H); } const l = g2(L), e = g2(E); e.clearRect(0, 0, W, H);
    g.globalAlpha = 1; g.fillStyle = this.name === 'bakery' ? '#0f0d1c' : '#22366e'; g.fillRect(0, 0, W, H);
    if (this.waves && cx + W > 930 && cx < 1200) {
      g.fillStyle = '#4574c4'; g.fillRect(930 - cx, 0, 270, H); for (const w of this.waves) { const y = (w.y + T * w.s) % 1100, x = riverX(y) + w.x + Math.sin(T + w.y) * 2; if (y < cy || y > cy + H) continue; g.fillStyle = w.l % 2 ? '#8dbcf0' : '#3560ae'; g.fillRect(Math.round(x - cx), Math.round(y - cy), w.l, 1); if (w.l > 8) { g.fillStyle = '#c4e2ff'; g.fillRect(Math.round(x - cx) + 2, Math.round(y - cy) - 1, 3, 1); } }
      for (const f of this.floes) { const y = (f.y + T * 9) % 1120 - 20; spr(g, 'floe' + f.k, riverX(y) + f.d + Math.sin(T * .4 + f.y) * 4 - cx, y - cy); }
    }
    g.drawImage(A.img['ground_' + this.name], -cx, -cy);
    for (const s of this.steps) { const a = Math.min(1, (45 - s.t) / 12) * .55, x = Math.round(s.x - cx), y = Math.round(s.y - cy); if (x < -4 || y < -4 || x > W || y > H) continue; g.globalAlpha = a; g.fillStyle = '#7488c0'; g.fillRect(x - 1, y - 1, 3, s.side ? 1 : 2); g.fillStyle = '#6276b0'; g.fillRect(x - 1, y - 1, s.side ? 1 : 3, 1); g.fillStyle = '#ffffff'; g.fillRect(x - 1, y + (s.side ? 0 : 1), 3, 1); } g.globalAlpha = 1;
    if (this.m.bridge) { const [bx, by] = this.m.bridge; spr(g, 'bridge', bx - cx, by - 12 - cy); }
    // odbicia na lodzie
    if (this.name === 'town') for (const a of this.actors) if (this.zoneAt(a.x, a.y + 3) === 3 && this.near(a.x, a.y, 40)) { const k = a.frame(), s = A.data.chars[k].r, o = A.data.chars[k].o; g.save(); g.beginPath(); for (let y = 1; y < 26; y += 4) { let x0 = null; for (let x = -16; x <= 16; x += 4) { const ice = this.zoneAt(a.x + x, a.y + y) === 3; if (ice && x0 === null) x0 = x; if ((!ice || x === 16) && x0 !== null) { g.rect(Math.round(a.x - cx) + x0, Math.round(a.y - cy) + y, x - x0, 4); x0 = null; } } } g.clip(); g.globalAlpha = .2; g.translate(Math.round(a.x - cx), Math.round(a.y - cy) + 1); g.scale(a.flip ? -1 : 1, -1); g.drawImage(A.img.chars, ...s, o[0], o[1], s[2], s[3]); g.restore(); }
    // kolejka rysowania według linii stóp
    const Q = []; for (const o of this.objs) { const s = o.spr, x = o.x + s.o[0] - cx, y = o.y + s.o[1] - cy; if (!o.off && x < W && y < H && x + s.r[2] > 0 && y + s.r[3] > 0) Q.push([o.y, 0, o]); }
    if (this.m.bridge) { const [bx, by] = this.m.bridge; Q.push([by - 47, 2, { s: 'rail0', x: bx, y: by - 47, spr: A.data.world.rail0, g: 4, a: 1 }], [by - 13, 2, { s: 'rail1', x: bx, y: by - 13, spr: A.data.world.rail1, g: 4, a: 1 }]); }
    for (const a of this.actors) if (!a.hidden && this.near(a.x, a.y, 40)) Q.push([a.y + (a.yo || 0) + .2, 1, a]); for (const i of this.items) if (this.near(i.x, i.y, 30)) Q.push([i.y + .1, 3, i]); for (const b of this.birds) Q.push([b.fly ? 9999 : b.y, 4, b]);
    Q.sort((a, b) => a[0] - b[0]);
    const am = AMB[this.name], d = this.dim; l.globalCompositeOperation = 'source-over'; l.globalAlpha = 1; l.fillStyle = `rgb(${am[0] * d | 0},${am[1] * d | 0},${am[2] * d | 0})`; l.fillRect(0, 0, W, H); l.globalCompositeOperation = 'lighter';
    const halo = []; const lamp = (x, y, k, a = 1) => { const f = .94 + .06 * Math.sin(T * 7 + x) * Math.sin(T * 11.3 + y); const [r, c, h] = { lamp: [66, '#ffb765', 15], street: [92, '#ffb35c', 24], win: [50, '#ff9f4e', 0], candle: [58, '#ffb052', 14], fire: [104, '#ff9040', 0], crystal: [44, '#4ac8ff', 0], star: [70, '#ffd66a', 26] }[k]; if (!this.near(x, y, r)) return; addLight(l, x - cx, y - cy, r, c, f * a); if (h) halo.push([x, y, h, c, f * a * .5]); };
    for (const [, k, o] of Q) {
      if (k === 0 || k === 2) {
        const s = o.spr, X = o.x - cx, Y = o.y - cy; if (o.wob) { g.save(); } g.globalAlpha = e.globalAlpha = o.a; const kx = o.wob ? Math.round(Math.sin(T * 40) * o.wob) : 0;
        g.drawImage(A.img.world, ...s.r, X + s.o[0] + kx, Y + s.o[1], s.r[2], s.r[3]); if (o.wob) g.restore();
        e.globalCompositeOperation = 'destination-out'; e.drawImage(A.img.world, ...s.r, X + s.o[0], Y + s.o[1], s.r[2], s.r[3]); e.globalCompositeOperation = 'source-over'; if (s.e) e.drawImage(A.img.world_e, ...s.r, X + s.o[0], Y + s.o[1], s.r[2], s.r[3]);
        g.globalAlpha = 1; e.globalAlpha = 1; for (const q of s.lights || []) lamp(o.x + q[0], o.y + q[1] + 6, q[2], o.a);
        if (o.s === 'lamp1') lamp(o.x + s.flame[0], o.y + s.flame[1] + 4, 'street'); if (o.s.startsWith('crystal')) lamp(o.x, o.y - 8, 'crystal', .75 + .2 * Math.sin(T * 1.7 + o.x));
        if (o.id === 'fire' || o.id === 'fire2') { const f = 'flame' + (Math.floor(T * 11) % 8), dy = o.id === 'fire' ? -15 : -7; spr(e, f, X, Y + dy, 'world_e'); lamp(o.x, o.y - 16, 'fire', .95 + .1 * Math.sin(T * 13)); }
        if (s.bell) { const b = 'bell' + o.s.slice(-1), sw = Math.round(Math.sin(T * 9) * (o.ring || 0) * 3); const q = A.data.world[b]; spr(g, b, X + s.bell[0] + sw, Y + s.bell[1] - q.o[1]); spr(e, b, X + s.bell[0] + sw, Y + s.bell[1] - q.o[1], 'world_e'); lamp(o.x, o.y - 24, 'crystal', .5 + (o.ring || 0) * .6); }
        if (o.s === 'tree') this.tree(g, e, l, o, X, Y, halo);
        if (s.bulbs && o.s !== 'tree') this.bulbs(e, l, s.bulbs, o.x, o.y, o.g, o.a);
      } else if (k === 1) {
        const f = o.frame(), X = Math.round(o.x - cx), Y = Math.round(o.y - cy); if (o.sh) spr(g, 'sh' + o.sh, X, Y + (o.sh === 22 ? 4 : 3)); const y = Y - Math.round(o.z); chr(g, f, X, y, o.flip); e.globalCompositeOperation = 'destination-out'; chr(e, f, X, y, o.flip); e.globalCompositeOperation = 'source-over';
        addLight(l, X, Y - 16, o.sh === 16 ? 30 : 46, o === this.player ? '#9a94a8' : '#948078', this.name === 'bakery' ? .3 : .62); if (o.hold) o.hold(g, e, X, y, l);
      } else if (k === 3) this.item(g, e, l, o, halo); else { const f = A.data.anims.bird[o.fly ? 'fly' : 'idle_down'], q = f[Math.floor(T * (o.fly ? 12 : 1.4) + (o.hx || 0)) % f.length]; if (!o.fly) spr(g, 'sh16', o.x - cx, o.y - cy + 2); chr(g, q, o.x - cx, o.y - cy, o.fly ? o.vx > 0 : o.flip); }
    }
    for (const q of this.m.lamps || []) { const [x, y, r, k] = q; addLight(l, x - cx, y - cy, r, k === 'fire' ? '#ff8a3c' : '#ffc27a', (k === 'fire' ? .9 + .1 * Math.sin(T * 11) : .85)); }
    for (const w of this.wires) this.wire(g, e, l, w);
    for (const p of this.parts) if (p.smoke) { const k = p.t / p.life; g.globalAlpha = .55 * (1 - k); const n = 'smoke' + (k < .25 ? 0 : k < .6 ? 1 : 2), s = A.data.ui[n].r; ui(g, n, p.x - cx - s[2] / 2, p.y - cy - s[3] / 2); } g.globalAlpha = 1;
    this.extra?.(g, e, l, cx, cy);
    g.globalCompositeOperation = 'multiply'; g.drawImage(L, 0, 0); g.globalCompositeOperation = 'source-over'; g.drawImage(E, 0, 0);
    g.globalCompositeOperation = 'lighter'; for (const [x, y, r, c, a] of halo) addLight(g, x - cx, y - cy, r, c, a); g.globalCompositeOperation = 'source-over';
    for (const p of this.parts) if (!p.smoke) { const k = p.t / p.life, x = Math.round(p.x - cx), y = Math.round(p.y - cy); if (p.twk) { g.globalAlpha = Math.sin(k * 3.14) * .9; if (k > .3 && k < .7) ui(g, 'spark0', x - 1, y - 1); else { g.fillStyle = p.c; g.fillRect(x, y, 1, 1); } continue; } g.globalAlpha = p.glow ? 1 - k * k : .8 * (1 - k); g.fillStyle = p.c; if (p.star && k < .6) { g.fillRect(x - 1, y, 3, 1); g.fillRect(x, y - 1, 1, 3); } else g.fillRect(x, y, p.s, p.s); } g.globalAlpha = 1;
    if (this.name !== 'bakery') this.snow(g, W, H); else { for (let i = 0; i < 16; i++) { const x = 60 + (i * 53 + T * 4) % 200, y = 70 + (i * 37 + T * 3 + Math.sin(T + i) * 6) % 120; g.globalAlpha = .18 + .14 * Math.sin(T * 2 + i); g.fillStyle = '#ffe9b8'; g.fillRect(Math.round(x - cx), Math.round(y - cy), 1, 1); } g.globalAlpha = 1; }
    vignette(g, W, H);
  }
  bulbs(e, l, B, ox, oy, grp, a = 1) {
    const cx = this.cx, cy = this.cy, T = this.t; let n = 0; e.globalAlpha = a; for (const q of B) { const x = ox + q[0], y = oy + q[1]; if (!this.lit(grp, x, y)) continue; const X = Math.round(x - cx), Y = Math.round(y - cy), tw = .5 + .5 * Math.sin(T * 2.4 + q[2] * 1.9 + q[0] * .13); if (X < -6 || Y < -6 || X > V.W + 6 || Y > V.H + 6) continue; this.bulb(e, X, Y, q[2], tw); if (n++ % 4 === 0) addLight(l, X, Y + 5, 20, BULB[q[2]], .30 + .2 * tw); } e.globalAlpha = 1;
  }
  bulb(e, X, Y, c, tw) { const a = e.globalAlpha; e.globalAlpha = a * (.20 + .26 * tw); e.fillStyle = BULB[c]; e.fillRect(X - 2, Y - 1, 5, 3); e.fillRect(X - 1, Y - 2, 3, 5); e.globalAlpha = a * (.75 + .25 * tw); e.fillRect(X, Y - 1, 1, 3); e.fillRect(X - 1, Y, 3, 1); e.globalAlpha = a; e.fillStyle = tw > .45 ? '#fffbe8' : BULB[c]; e.fillRect(X, Y, 1, 1); }
  wire(g, e, l, w) {
    const cx = this.cx, cy = this.cy, T = this.t; g.fillStyle = '#2a2846'; for (const [x, y] of w.p) { const X = x - cx, Y = y - cy; if (X >= 0 && Y >= 0 && X < V.W && Y < V.H) g.fillRect(X, Y, 1, 1); }
    for (let i = 4, n = 0; i < w.p.length - 3; i += 8, n++) { const [x, y] = w.p[i], X = x - cx, Y = y - cy + 2; if (X < -4 || Y < -4 || X > V.W + 4 || Y > V.H + 4) continue; if (this.lit(w.g, x, y + 50)) { const tw = .5 + .5 * Math.sin(T * 2.2 + n * 1.7); this.bulb(e, X, Y, n % 5, tw); if (n % 3 === 0) addLight(l, X, Y + 44, 26, '#ffcf8a', .32); } else { g.fillStyle = '#4a4668'; g.fillRect(X, Y - 1, 1, 3); g.fillStyle = '#2a2846'; } }
  }
  tree(g, e, l, o, X, Y, halo) {
    const st = this.story.S.hung, s = o.spr, T = this.t; e.globalAlpha = o.a; g.globalAlpha = o.a; (s.balls || []).slice(0, st * 2).forEach((b, i) => { const c = [['#7f1f3a', '#dc4a50', '#ffb0a0'], ['#8a5a24', '#f4c354', '#fff6c8'], ['#2c5a9a', '#6fb8ff', '#e8f6ff']][i % 3], x = X + b[0], y = Y + b[1]; for (const [q, k, a, h] of [[c[0], 0, -2, 5], [c[1], 0, -2, 4], [c[1], -1, -3, 5]]) { g.fillStyle = q; g.fillRect(x - 2 + (k ? 1 : 0), y + a, k ? 3 : 5, h); } g.fillStyle = c[2]; g.fillRect(x - 1, y - 2, 1, 1); });
    const lit = this.wave != null && this.wave > 0 || this.story.S.done; if (lit) { const h = this.treeH ?? 1; for (const q of s.bulbs) { if (-q[1] > 180 * h) continue; const tw = .5 + .5 * Math.sin(T * 2.6 + q[2] * 2 + q[1] * .2); this.bulb(e, X + q[0], Y + q[1], q[2], tw); } addLight(l, X, Y - 50, 120, '#ffc87a', .9 * h); addLight(l, X, Y - 4, 150, '#ffb45c', .75 * h); }
    s.hooks.slice(0, st).forEach((h, i) => { if (i < 3) { spr(g, 'orn' + i, X + h[0], Y + h[1] + 10); spr(e, 'orn' + i, X + h[0], Y + h[1] + 10, 'world_e'); } else { spr(g, 'star', X + h[0], Y + h[1] + 14); if (lit) { spr(e, 'star', X + h[0], Y + h[1] + 14, 'world_e'); addLight(l, X + h[0], Y + h[1], 96, '#ffe08a', 1); halo.push([o.x + h[0], o.y + h[1] - 2, 44 + Math.round(Math.sin(T * 2) * 2) * 2, '#ffd66a', .75]); } } }); e.globalAlpha = g.globalAlpha = 1;
  }
  item(g, e, l, i, halo) {
    const X = i.x - this.cx, bob = i.flat ? 0 : Math.round(Math.sin(i.t * 3) * 1.5 + 1.5), Y = i.y - this.cy, pop = i.pop != null ? ease.back(clamp((i.t - i.pop) * 3, 0, 1)) : 1; if (pop <= 0) return;
    spr(g, 'sh16', X, Y + 2); const hop = i.kind === 'gift' && !i.flat && i.t % 2.6 < .5 ? Math.abs(Math.sin(i.t % 2.6 * 12.5)) * 3 : 0; const y = Y - (i.kind === 'gift' ? hop : 6 + bob) - (1 - pop) * 14; spr(g, i.s, X, y); if (A.data.world[i.s].e) spr(e, i.s, X, y, 'world_e');
    addLight(l, X, Y - 6, 30, i.kind === 'flake' ? '#7ac8ff' : '#ffd890', .8 + .15 * Math.sin(i.t * 3)); if (i.star) halo.push([i.x, i.y - 14, 30, '#ffd66a', .7]); if (Math.random() < .035) this.part({ x: i.x + Math.random() * 18 - 9, y: i.y - 4 - Math.random() * 14, vy: -6, life: .8, glow: 1, c: i.kind === 'flake' ? '#c4ecff' : '#ffe9a6', star: Math.random() < .4 });
  }
  snow(g, W, H) {
    const T = this.t, n = Math.min(this.flakes.length, W * H / 900 * this.snowK) | 0; for (let i = 0; i < n; i++) {
      const f = this.flakes[i], sp = [15, 24, 36][f.l] * (this.snowK > 1.1 ? .8 : 1), par = [.75, 1, 1.25][f.l]; let x = f.x + Math.sin(T * .7 + f.p) * 9 + T * 7 - this.cx * par, y = f.y + T * sp - this.cy * par; x = ((x % (W + 8)) + W + 8) % (W + 8) - 4; y = ((y % (H + 8)) + H + 8) % (H + 8) - 4; x = Math.round(x); y = Math.round(y);
      g.globalAlpha = [.45, .7, .92][f.l]; g.fillStyle = f.l ? '#f4f8ff' : '#b9c9ee'; if (f.l === 2) { g.fillRect(x, y - 1, 1, 3); g.fillRect(x - 1, y, 3, 1); } else g.fillRect(x, y, 1 + (f.l === 1 && i % 2), 1 + (f.l === 1 && i % 2));
    } g.globalAlpha = 1;
  }
}
let vg; export function vignette(g, W, H) { if (!vg || vg.width !== W || vg.height !== H) { vg = mk(W, H); const c = vg.getContext('2d'), I = c.createImageData(W, H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const a = Math.hypot((x / W - .5) * 2, (y / H - .5) * 2), v = clamp((a - .78) / .65, 0, 1) * .5, q = Math.floor(v * 24 + ((x + y) % 2) * .5) / 24; const i = (y * W + x) * 4; I.data[i] = 8; I.data[i + 1] = 8; I.data[i + 2] = 32; I.data[i + 3] = q * 255; } c.putImageData(I, 0, 0); } g.drawImage(vg, 0, 0); }
