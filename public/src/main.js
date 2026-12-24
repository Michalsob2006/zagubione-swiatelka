// Pętla gry, ekrany i przejścia.
import { A, V, loadAll, g2, ui, text, textW, outlined, panel, clamp, lerp, ease, world as spr } from './gfx.js';
import * as inp from './input.js'; import * as snd from './audio.js'; import { World, Actor } from './world.js'; import { Story } from './story.js';
import { D, say, choice, updateDialog, drawDialog, drawHud, drawPointer, drawPrompt, drawPause, Menu, bars, toast, clearToasts } from './hud.js';
import { Vista, logo, message, photos } from './scenes.js'; import config from '../config.js';
const cv = document.getElementById('gra'), probe = document.getElementById('sonda'), g = g2(cv, { alpha: false }), wait = s => new Promise(ok => setTimeout(ok, s * 1000));
const G = window.gra = { state: 'load', locked: 0, near: null, world: null, vista: null, menu: null, iris: 1, irisTo: 1, bars: 0, barsTo: 0, white: 0, t: 0, opts: { hints: true }, lock(n) { this.locked = Math.max(0, this.locked + n); }, get busy() { return this.locked > 0 || D.on || this.moving; } };
try { Object.assign(G.opts, JSON.parse(localStorage.getItem('wiktoria-opcje') || '{}')); } catch { }
const saveOpts = () => { try { localStorage.setItem('wiktoria-opcje', JSON.stringify(G.opts)); } catch { } };
const story = G.story = new Story(G); G.dlg = () => D.on;

// ── ekran ──
function resize() {
  const dpr = window.devicePixelRatio || 1, r = document.documentElement, cw = r.clientWidth || innerWidth, ch = innerHeight, w = cw * dpr, h = ch * dpr, coarse = matchMedia('(pointer: coarse)').matches; if (!w || !h) return;
  const s = h > w ? w / (cw < 600 ? 236 : 330) : Math.min(w / (coarse && ch < 600 ? 420 : 480), h / (coarse && ch < 600 ? 224 : 270)); V.scale = Math.max(1, Math.round(s)); V.W = Math.ceil(w / V.scale); V.H = Math.ceil(h / V.scale); V.touch = coarse;
  if (cv.width !== V.W || cv.height !== V.H) { cv.width = V.W; cv.height = V.H; } cv.style.width = V.W * V.scale / dpr + 'px'; cv.style.height = V.H * V.scale / dpr + 'px'; g.imageSmoothingEnabled = false;
  const c = getComputedStyle(probe), f = p => Math.ceil((parseFloat(c[p]) || 0) * dpr / V.scale); V.safe = { l: f('paddingLeft'), r: f('paddingRight'), t: f('paddingTop'), b: Math.ceil(f('paddingBottom') * .7) }; G.world?.camera?.(0, true);
}
addEventListener('resize', resize); addEventListener('orientationchange', () => setTimeout(resize, 250)); window.visualViewport?.addEventListener('resize', resize);
const pauseNow = () => { if (G.state === 'play' && !G.busy) openPause(); };
document.addEventListener('visibilitychange', () => { if (document.hidden) { if (G.state === 'play') story.save(); pauseNow(); inp.releaseAll(); } snd.suspend(document.hidden); }); addEventListener('pagehide', () => { if (G.state === 'play') story.save(); });

// ── mapy ──
function enter(name, x, y, dir) {
  const S = story.S, w = G.world = new World(name, story); const p = w.player = new Actor({ id: 'wik', sheet: 'wik', x, y, dir: dir === 'left' || dir === 'right' ? 'side' : dir || 'down', flip: dir === 'left' }); w.actors.push(p); w.camera(0, true); story.populate(w); w.camera(0, true);
  if (w.blocked(p.x, p.y)) for (let r = 4, ok = 0; r < 90 && !ok; r += 4) for (let a = 0; a < 6.28; a += .4) { const X = x + Math.cos(a) * r, Y = y + Math.sin(a) * r; if (!w.blocked(X, Y)) { p.x = X; p.y = Y; ok = 1; break; } }
  S.map = name; snd.music(name === 'forest' ? 'las' : 'miasteczko'); G.near = null;
}
const iris = async (to, s = .5) => { G.irisS = 1 / s; G.irisTo = to; while (Math.abs(G.iris - to) > .001) await wait(.016); };
G.travel = async (name, x, y, dir, fx) => { if (G.moving) return; G.moving = true; if (fx) snd.play(fx); await iris(0, .42); enter(name, x, y, dir); await wait(.12); G.moving = false; story.save(); await iris(1, .5); };

// ── ekran tytułowy ──
const cyc = k => d => { const v = snd.vol[k]; snd.setVol(k, (v + d + 4) % 4); };
const soundItems = () => [{ label: () => 'Muzyka: ' + bars(snd.vol.m), adj: cyc('m') }, { label: () => 'Dźwięki: ' + bars(snd.vol.s), adj: cyc('s') }];
async function toTitle() {
  G.state = 'title'; G.world = null; clearToasts(); G.bars = G.barsTo = 0; const had = story.load(), done = had && story.S.done; G.vista = new Vista({ lit: done ? 1 : 0, back: false, t: 0 }); G.tt = 0; inp.I.joyOn = false; snd.music('tytul'); mainMenu(had, done); G.irisTo = 1; G.irisS = 1.6;
}
function mainMenu(had, done) {
  const it = []; if (had) it.push({ label: done ? 'Spacer po miasteczku' : 'Kontynuuj', fn: () => start(false) }, { label: 'Nowa przygoda', fn: async () => { if (await choice(null, 'Zacząć od początku? Poprzedni zapis zniknie.', ['Tak, od nowa', 'Jednak nie']) === 0) start(true); } }); else it.push({ label: 'Rozpocznij przygodę', fn: () => start(true) });
  if (done) it.push({ label: 'Obejrzyj finał', fn: async () => { G.locked = 1; await iris(0); sky(); } }); it.push({ label: 'Dźwięk', fn: () => { G.menu = new Menu([...soundItems(), { label: 'Wróć', fn: () => mainMenu(had, done) }]); } });
  const alone = matchMedia('(display-mode: standalone)').matches || navigator.standalone; if (V.touch && !alone && !window.Capacitor) it.push({ label: 'Dodaj do ekranu', fn: () => say(null, /iP(hone|ad|od)|Macintosh/.test(navigator.userAgent) ? ['W Safari dotknij „Udostępnij”, a potem „Do ekranu początkowego”. Gra pojawi się z własną ikonką i zadziała też bez internetu.'] : ['W menu przeglądarki wybierz „Zainstaluj aplikację” lub „Dodaj do ekranu głównego”. Gra zadziała też bez internetu.']) }); G.menu = new Menu(it);
}
async function start(fresh) {
  if (G.moving) return; G.moving = true; await iris(0, .6); if (fresh) story.reset(); const S = story.S; G.vista = null; G.menu = null; G.state = 'play'; G.locked = 0; G.bars = G.barsTo = 0; inp.I.joyOn = true; clearToasts(); if (S.hung >= 4 && !S.done) { S.map = 'town'; S.x = 690; S.y = 622; } enter(S.map, S.x, S.y, S.dir === 'side' ? 'right' : S.dir); G.moving = false; if (S.hung >= 4 && !S.done) { G.finale(); return; }
  if (!fresh) return iris(1, .7); const w = G.world, p = w.player; G.lock(1); G.barsTo = 1; w.cam.focus = { x: 700, y: 548 }; w.camera(0, true); story.save(); iris(1, 1.4); await wait(2.6); w.cam.k = 1.5; w.cam.focus = { x: p.x, y: p.y - 8 }; await wait(2.7); w.cam.focus = null; await p.go(p.x, p.y + 10); p.speed = 40;
  await say('wik', ['Zimno, cicho i… ciemno?', 'Choinka na rynku powinna już świecić. Może Mikołaj wie, co się stało.']); w.cam.k = null; G.barsTo = 0; G.lock(-1); if (inp.I.showTouch) toast('flake', 'Przesuń palcem po lewej', 'Przycisk po prawej: rozmowa'); else toast('flake', 'WASD lub strzałki', 'E lub spacja: rozmowa'); story.save();
}
// ── pauza ──
function openPause() {
  if (G.state !== 'play') return; G.state = 'pause'; G.pt = 0; snd.play('wybor', .7); story.save(); const it = [{ label: 'Wróć do gry', fn: closePause }, ...soundItems(), { label: () => 'Podpowiedzi: ' + (G.opts.hints ? 'tak' : 'nie'), adj: () => { G.opts.hints = !G.opts.hints; saveOpts(); } }];
  if (document.fullscreenEnabled && !V.touch) it.push({ label: () => document.fullscreenElement ? 'Zamknij pełny ekran' : 'Pełny ekran', fn: () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => { }) }); it.push({ label: 'Ekran tytułowy', fn: async () => { if (G.moving) return; G.moving = true; await iris(0, .4); G.moving = false; toTitle(); } }); G.menu = new Menu(it, { h: 19, gap: it.length > 5 ? 4 : 5 });
}
function closePause() { G.state = 'play'; G.menu = null; inp.endFrame(); }

// ── finał ──
G.finale = async () => {
  const S = story.S; let w = G.world; S.finalLock = true; G.lock(1); clearToasts(); G.near = null; G.barsTo = 1; snd.music(null, 2.5); await wait(.5); await iris(0, .8);
  // wszyscy schodzą się na plac
  enter('town', 690, 634, 'up'); snd.music(null, .3); w = G.world; w.uses = []; w.exits = []; w.items = []; const cast = [['santa', 742, 632], ['lamper', 640, 648], ['zosia', 664, 662], ['antek', 716, 660], ['marta', 812, 654], ['jan', 606, 636], ['ola', 772, 678], ['dog', 798, 684], ['cat', 678, 648]];
  if (!w.baker) { w.baker = new Actor({ id: 'baker', sheet: 'baker', x: 776, y: 634 }); w.actors.push(w.baker); } else { w.baker.x = 776; w.baker.y = 634; } for (const [id, x, y] of cast) { let a = w[id]; if (!a) continue; a.think = null; a.goal = null; a.x = x; a.y = y; a.anim = 'idle'; a.solid = false; } const crowd = w.actors.filter(a => a !== w.player && a.id !== 'snowman'); for (const a of crowd) { a.solid = false; a.dir = 'up'; if (!A.data.anims[a.sheet].idle_up) a.dir = 'down'; }
  w.wave = 0; w.treeH = 0; w.dim = .8; w.cam.focus = { x: 690, y: 545 }; w.camera(0, true); w.cam.k = 1.1; await wait(.3); await iris(1, 1.4); await wait(.5); await say('santa', 'No to… na trzy? Raz. Dwa…'); const slide = async (o, k, to, s) => { const a = o[k], t0 = G.t; for (; ;) { const q = clamp((G.t - t0) / s, 0, 1); o[k] = lerp(a, to, ease.io(q)); if (q >= 1) return; await wait(.016); } };
  w.cam.focus = { x: 690, y: 500 }; await slide(w, 'dim', .42, 1.4); snd.play('magia'); w.wave = 1; w.burst(690, 428, 50, ['#ffffff', '#ffe08a', '#ffd35a'], 90); await wait(.5); snd.play('ozdoba', .9, .8); await slide(w, 'treeH', 1, 2.2); snd.play('fala-swiatel'); snd.music('final', .4); w.shake = .5; w.burst(690, 500, 60, ['#ff5a5a', '#ffd35a', '#6fe08a', '#6fb8ff', '#ff9ad0'], 130);
  slide(w, 'dim', 1.12, 3); w.cam.focus = { x: 690, y: 560 }; const grow = slide(w, 'wave', 1700, 5.5); await wait(.7); [[628, 616], [650, 624], [734, 612], [758, 618], [612, 608], [776, 610], [660, 610], [722, 622]].forEach((q, i) => setTimeout(() => { w.items.push({ kind: 'gift', flat: 1, s: 'gift' + i % 5, x: q[0], y: q[1], t: 0, pop: .01, r: 0, take() { } }); w.burst(q[0], q[1] - 8, 8); snd.play('prezent', .35, 1 + i * .05); }, i * 170));
  crowd.forEach((a, i) => setTimeout(() => { if (A.data.anims[a.sheet].joy) a.play('joy', 7, true); }, 500 + i * 130)); w.player.dir = 'down'; w.player.play('joy', 8, true); w.snowK = 1.4; for (let i = 0; i < 7; i++) { w.burst(600 + Math.random() * 180, 440 + Math.random() * 90, 20, ['#ff5a5a', '#ffd35a', '#6fe08a', '#6fb8ff', '#ff9ad0']); await wait(.55); }
  S.done = true; S.x = 690; S.y = 640; S.map = 'town'; S.dir = 'down'; story.save(); await grow; await wait(1);
  for (const [x0, y0, x1, y1] of [[1000, 590, 1110, 596], [240, 830, 300, 880], [440, 400, 520, 440]]) { await iris(0, .45); w.cam.focus = { x: x0, y: y0 }; w.camera(0, true); w.cam.k = .5; w.cam.focus = { x: x1, y: y1 }; iris(1, .5); await wait(3); } await iris(0, .7); sky(true);
};
async function sky(first) {
  G.state = 'sky'; G.world = null; G.locked = 1; D.on = false; inp.I.joyOn = false; G.menu = null; G.barsTo = 1; G.mt = -1; G.endK = 0; const v = G.vista = new Vista({ lit: 1, back: true, tx: .5, up: -70, mx: V.H > V.W ? .8 : .925, snow: 1.3 }); snd.music('final'); G.irisTo = 1; G.irisS = .7; const t0 = G.t, S = story.S; let skip = false; G.skip = () => skip = true; const w8 = async s => { const t = G.t; while (G.t - t < s && !skip) await wait(.03); };
  const go = (async () => { while (G.t - t0 < 4.5) { const k = ease.io(clamp((G.t - t0) / 4.5, 0, 1)); v.up = lerp(-70, 0, k); v.aurora = k; await wait(.016); } v.up = 0; v.aurora = 1; })(); await w8(1.4); v.sleigh = { x: -140, y: Math.max(64, Math.min(V.H * .3, 100)), v: Math.max(52, V.W / 6.5) }; snd.play('dzwon-maly', .3, 1.6); await w8(4.2); await go; G.mt = 0; v.back = false; snd.play('ozdoba', .8); skip = false; await w8(7); if (!first) G.tapped = false; G.hint = true; G.tapped = false; while (!G.tapped) await wait(.05); G.hint = false;
  if (config.zdjecia?.length) { await photos(config.zdjecia); inp.endFrame(); } v.joy = true; const tm = Math.max(1, Math.round(S.time / 60)); G.end = { time: tm }; G.menu = new Menu([{ label: 'Wróć do miasteczka', fn: async () => { if (G.moving) return; G.end = null; S.finalLock = false; start(false); } }, { label: 'Ekran tytułowy', fn: async () => { if (G.moving) return; G.moving = true; await iris(0, .5); G.moving = false; G.locked = 0; G.end = null; S.finalLock = false; toTitle(); } }]); S.finalLock = false; story.save();
}
// ── pętla ──
let saveT = 0;
function update(dt) {
  G.t += dt; inp.poll(); const d = G.irisS || 2; G.iris = G.iris < G.irisTo ? Math.min(G.irisTo, G.iris + dt * d) : Math.max(G.irisTo, G.iris - dt * d); G.bars = lerp(G.bars, G.barsTo, 1 - Math.exp(-4 * dt)); const talking = D.on; inp.I.joyOn = G.state === 'play' && !talking;
  if (D.on) updateDialog(dt);
  if (G.state === 'title') { G.tt += dt; const v = G.vista; v.update(dt); v.px = Math.sin(G.t * .06) * 34; if (!talking && !D.on && !G.moving) G.menu?.update(dt); }
  else if (G.state === 'sky') { G.vista.update(dt); if (G.mt >= 0) G.mt += dt; if (G.menu) { G.endK = Math.min(1, G.endK + dt * 1.6); if (!G.moving) G.menu.update(dt); } else if (inp.pressed('act') || inp.pressed('pause') || inp.takeTap()) { if (G.hint) G.tapped = true; else if (G.mt >= 0) G.skip?.(); } }
  else if (G.state === 'pause') { G.pt += dt; if (inp.pressed('pause') && G.pt > .1) closePause(); else if (!G.moving) G.menu.update(dt); }
  else if (G.state === 'play') {
    const w = G.world, p = w.player, S = story.S, free = !G.busy && !talking; if (!S.done) S.time += dt;
    if (free) { w.move(p, inp.I.x, inp.I.y, dt); } else if (p.anim === 'walk' && !p.goal) { p.anim = 'idle'; p.vx = p.vy = 0; } w.update(dt); w.camera(dt);
    if (free && !p.goal) {
      for (const i of [...w.items]) if (Math.hypot(i.x - p.x, (i.y - p.y) * 1.2) < i.r) { w.items.splice(w.items.indexOf(i), 1); w.burst(i.x, i.y - 8); p.anim = 'idle'; p.vx = p.vy = 0; i.take(); break; }
      let best = null, bd = 1e9; for (const u of w.uses) { if (u.when && !u.when()) continue; const dx = u.x - p.x, dy = u.y - p.y; let dd = Math.hypot(dx, dy * 1.15); if (dd > u.r + (u.actor ? 3 : 0)) continue; const f = p.dir === 'side' ? (p.flip ? -dx : dx) : p.dir === 'up' ? -dy : dy; dd -= f * .35; if (dd < bd) { bd = dd; best = u; } } if (best !== G.near) { if (best) snd.play('ruch', .35); G.near = best; }
      let act = inp.pressed('act'); const tp = inp.takeTap(); if (tp && G.near) { const u = G.near; if (Math.hypot(tp.x + w.cx - u.x, tp.y + w.cy - (u.y - (u.h || 44) * .6)) < 40) act = true; }
      if (act && G.near && !G.busy) { inp.eat('act'); const u = G.near; G.near = null; G.lock(1); Promise.resolve(u.fn()).catch(e => { console.error(e); }).finally(() => G.lock(-1)); }
      else if (!G.busy) { for (const e of w.exits || []) if (p.x > e.x && p.x < e.x + e.w && p.y > e.y && p.y < e.y + e.h) { e.go(); break; } if (inp.pressed('pause')) openPause(); }
      saveT += dt; if (saveT > 4 && !G.busy) { saveT = 0; story.save(); }
    } else G.near = null;
    if (w.name !== 'bakery') { const f = w.byId[w.name === 'town' ? 'fire' : 'fire2']; snd.ambient('wiatr', w.name === 'forest' ? .34 : .2); snd.ambient('ogien', f ? clamp(1 - Math.hypot(p.x - f.x, p.y - f.y) / 150, 0, 1) * .7 : 0); } else { snd.ambient('wiatr', .05); snd.ambient('ogien', .45); }
  } if (G.state !== 'play' && G.state !== 'pause') { snd.ambient('wiatr', .16); snd.ambient('ogien', 0); } inp.endFrame();
}
function draw(dt) {
  const W = V.W, H = V.H; g.globalAlpha = 1;
  if (G.state === 'title') { const v = G.vista, tall = H > W * 1.1; v.tx = tall ? .5 : .7; v.mx = tall ? .82 : .66; v.my = tall ? 64 + V.safe.t : 60; v.hero = tall ? null : Math.round(W * .7); v.draw(g); const cx = tall ? W / 2 : V.safe.l + Math.max(130, Math.round(W * .29)), y = logo(g, cx, tall ? Math.round(H * .13) + V.safe.t : Math.round(H * .07), G.tt, tall ? W - 12 : 230), n = G.menu.items.length; const mh = n * 27 - 7; G.menu.place(cx, tall ? Math.min(y + 26, H * .42) : Math.min(y + 8 + Math.max(0, (H - y - mh) / 2 - 20), H - mh - 8 - V.safe.b)); if (!D.on) G.menu.draw(g, clamp(G.tt * 1.6 - 1.2, 0, 1)); drawDialog(g); }
  else if (G.state === 'sky') {
    const v = G.vista; v.draw(g); if (G.mt >= 0) message(g, config.wiadomosc, G.end ? '' : config.podpis, G.mt, Math.round(H > W ? H * .16 : H * .09) + V.safe.t); if (G.hint && G.mt % 1.4 < .9) ui(g, 'next', W - 26 - V.safe.r, H - 30 - V.safe.b - (H > W ? 22 : 0));
    if (G.end) { const k = ease.out(G.endK), S = story.S, l1 = `Czas przygody: ${G.end.time} min`, l2 = `Sekrety: ${S.secrets.length}/3`, tall = H > W; const w = 196, x = Math.round(tall ? W / 2 - w / 2 : W - V.safe.r - w - 14), h = 98, y = Math.round((tall ? H * .47 : H - h - 24 - V.safe.b) + (1 - k) * 60); g.globalAlpha = k; panel(g, x, y, w, h); g.globalAlpha = k; text(g, l1, x + w / 2, y + 6, '#fff6e6', { align: 'c' }); text(g, l2, x + w / 2, y + 19, '#ffd35a', { align: 'c' }); G.menu.w = 170; G.menu.place(x + w / 2, y + 42); G.menu.draw(g, k); }
  } else if (G.world) { G.world.draw(g); if (G.state === 'play') { const vis = G.bars < .3 && !G.world.cam.focus; if (vis && !G.busy) { drawPointer(g, G); } }
    barsDraw(W, H); if (G.state === 'play') { drawHud(g, G, dt, G.bars < .3 && !D.on); drawPrompt(g, G); if (!G.busy) inp.drawTouch(g, !!G.near); drawDialog(g); } else if (G.state === 'pause') drawPause(g, G, G.menu, clamp(G.pt * 6, 0, 1)); }
  if (G.state === 'sky') barsDraw(W, H, .5); if (G.iris < 1) irisDraw(W, H);
}
function barsDraw(W, H, k = 1) { const b = Math.round(H * .085 * G.bars * k); if (b < 1) return; g.globalAlpha = 1; g.fillStyle = '#07091c'; g.fillRect(0, 0, W, b); g.fillRect(0, H - b, W, b); }
function irisDraw(W, H) { const p = G.world?.player, w = G.world, cx = p && !w.cam.focus ? p.x - w.cx : W / 2, cy = p && !w.cam.focus ? p.y - 18 - w.cy : H / 2, R = Math.hypot(Math.max(cx, W - cx), Math.max(cy, H - cy)), r = ease.io(G.iris) * R; g.globalAlpha = 1; g.fillStyle = '#07091c'; if (r < 1) { g.fillRect(0, 0, W, H); } else for (let y = 0; y < H; y += 2) { const d = y - cy, q = Math.abs(d) < r ? Math.round(Math.sqrt(r * r - d * d) / 2) * 2 : 0; g.fillRect(0, y, Math.max(0, Math.round(cx - q)), 2); g.fillRect(Math.round(cx + q), y, W, 2); } if (G.iris < .3 && !p) { g.globalAlpha = 1; } }
let last = 0; function frame(t) { requestAnimationFrame(frame); let dt = Math.min(.05, (t - last) / 1000 || 0); last = t; if (G.speed) for (let i = 1; i < G.speed; i++) update(dt); update(dt); draw(dt); }
// ── start ──
resize(); inp.init(cv); const bar = document.getElementById('pasek');
loadAll(p => { if (bar) bar.style.transform = `scaleX(${p})`; }).then(() => { document.getElementById('ladowanie')?.remove(); G.iris = 0; toTitle(); requestAnimationFrame(frame); }).catch(e => { console.error(e); document.getElementById('blad').hidden = false; });
if ('serviceWorker' in navigator && window.isSecureContext && !window.Capacitor && !/[?&]dev/.test(location.search)) addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => { }));
