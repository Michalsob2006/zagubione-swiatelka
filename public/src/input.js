// Klawiatura, dotyk (pływający joystick) i pad.
import { V, ui, uiSize, clamp } from './gfx.js';
import { unlock } from './audio.js';
const K = {}, hit = new Set(); let joy = null, act = null; const taps = [];
export const I = { x: 0, y: 0, hover: null, showTouch: false, joyOn: true };
const MAP = { KeyW: 'up', ArrowUp: 'up', KeyS: 'down', ArrowDown: 'down', KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right', KeyE: 'act', Space: 'act', Enter: 'act', Escape: 'pause', KeyP: 'pause' };
export const pressed = n => hit.has(n); export const eat = n => hit.delete(n); export const takeTap = () => taps.shift(); export const endFrame = () => { hit.clear(); taps.length = 0; };
export const releaseAll = () => { for (const k in K) K[k] = false; joy = act = null; hit.clear(); };
export const actPos = () => ({ x: V.W - V.safe.r - 36, y: V.H - V.safe.b - 38 }), pausePos = () => ({ x: V.W - V.safe.r - 18, y: V.safe.t + 18 });
export function init(cv) {
  const pt = e => { const r = cv.getBoundingClientRect(); return { x: (e.clientX - r.left) / r.width * V.W, y: (e.clientY - r.top) / r.height * V.H }; };
  addEventListener('keydown', e => { const n = MAP[e.code]; if (!n || e.metaKey || e.ctrlKey || e.altKey) return; e.preventDefault(); I.showTouch = false; unlock(); if (!e.repeat) { hit.add(n); K[n] = true; } });
  addEventListener('keyup', e => { const n = MAP[e.code]; if (n) K[n] = false; });
  addEventListener('blur', releaseAll);
  cv.addEventListener('pointerdown', e => {
    e.preventDefault(); unlock(); const p = pt(e); I.hover = p; I.showTouch = e.pointerType === 'touch'; try { cv.setPointerCapture(e.pointerId); } catch { }
    if (I.showTouch && I.joyOn) {
      const a = actPos(), q = pausePos(); if (Math.hypot(p.x - q.x, p.y - q.y) < 20) { hit.add('pause'); return; }
      if (Math.hypot(p.x - a.x, p.y - a.y) < 32) { act = { id: e.pointerId }; hit.add('act'); K.act = true; return; }
      if (!joy && p.x < V.W * .62) { joy = { id: e.pointerId, ox: clamp(p.x, 34 + V.safe.l, V.W), oy: clamp(p.y, 40, V.H - 34 - V.safe.b), x: p.x, y: p.y }; return; }
    } taps.push(p);
  });
  cv.addEventListener('pointermove', e => { const p = pt(e); if (joy?.id === e.pointerId) { joy.x = p.x; joy.y = p.y; const dx = p.x - joy.ox, dy = p.y - joy.oy, d = Math.hypot(dx, dy); if (d > 40) { joy.ox += dx * (1 - 40 / d); joy.oy += dy * (1 - 40 / d); } } else if (e.pointerType !== 'touch') I.hover = p; });
  const up = e => { if (joy?.id === e.pointerId) joy = null; if (act?.id === e.pointerId) { act = null; K.act = false; } }; for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) cv.addEventListener(n, up);
  for (const n of ['contextmenu', 'selectstart', 'gesturestart', 'dblclick']) document.addEventListener(n, e => e.preventDefault());
  document.addEventListener('touchmove', e => { if (!e.target.closest?.('.zdjecia')) e.preventDefault(); }, { passive: false });
}
const pad = {};
export function poll() {
  let x = (K.right ? 1 : 0) - (K.left ? 1 : 0), y = (K.down ? 1 : 0) - (K.up ? 1 : 0);
  if (joy) { const dx = joy.x - joy.ox, dy = joy.y - joy.oy, d = Math.hypot(dx, dy); if (d > 5) { const m = Math.min(1, (d - 3) / 20); x = dx / d * m; y = dy / d * m; } }
  const gp = navigator.getGamepads ? [...navigator.getGamepads()].find(Boolean) : null;
  if (gp) { const b = i => gp.buttons[i]?.pressed; let gx = gp.axes[0] || 0, gy = gp.axes[1] || 0; if (b(14)) gx = -1; if (b(15)) gx = 1; if (b(12)) gy = -1; if (b(13)) gy = 1; if (Math.hypot(gx, gy) > .28) { x = gx; y = gy; } for (const [n, v] of [['act', b(0)], ['pause', b(9)], ['up', gy < -.5], ['down', gy > .5], ['left', gx < -.5], ['right', gx > .5]]) { if (v && !pad[n]) hit.add(n); pad[n] = v; } }
  const d = Math.hypot(x, y); if (d > 1) { x /= d; y /= d; } I.x = x; I.y = y;
}
export function drawTouch(g, prompt) {
  if (!I.showTouch) return; const [jw] = uiSize('joy'), [kw] = uiSize('knob'), c = joy ? { x: joy.ox, y: joy.oy } : { x: V.safe.l + 50, y: V.H - V.safe.b - 48 };
  g.globalAlpha = joy ? .95 : .45; ui(g, 'joy', c.x - jw / 2, c.y - jw / 2); let dx = 0, dy = 0; if (joy) { dx = joy.x - joy.ox; dy = joy.y - joy.oy; const d = Math.hypot(dx, dy); if (d > 24) { dx *= 24 / d; dy *= 24 / d; } } ui(g, 'knob', c.x + dx - kw / 2, c.y + dy - kw / 2);
  const a = actPos(), [aw] = uiSize('act'); g.globalAlpha = act ? 1 : prompt ? .95 : .4; ui(g, 'act', a.x - aw / 2, a.y - aw / 2 + (act ? 1 : 0)); const q = pausePos(), [pw] = uiSize('pause'); g.globalAlpha = .75; ui(g, 'pause', q.x - pw / 2, q.y - pw / 2); g.globalAlpha = 1;
}
