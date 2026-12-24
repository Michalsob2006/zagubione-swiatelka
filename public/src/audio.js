// Dźwięk: brak pliku lub blokada przeglądarki nigdy nie zatrzymuje gry.
import config from '../config.js';
const FX = ['krok-snieg-1', 'krok-snieg-2', 'krok-snieg-3', 'krok-drewno-1', 'krok-drewno-2', 'krok-drewno-3', 'prezent', 'przedmiot', 'ozdoba', 'zadanie', 'dalej', 'wybor', 'ruch', 'glos-1', 'glos-2', 'glos-3', 'glos-4', 'zapal', 'dzwon-maly', 'dzwon-sredni', 'dzwon-duzy', 'pomylka', 'drzwi', 'slizg', 'magia', 'fala-swiatel', 'kot', 'sowa', 'wiatr', 'ogien'];
let ctx, mus, sfx; const buf = {}, wait = {}; let now = null, want = null; const loops = {};
export const vol = { m: 2, s: 2 };
try { Object.assign(vol, JSON.parse(localStorage.getItem('wiktoria-dzwiek') || '{}')); } catch { }
const LOOP = { 'assets/audio/muzyka-tytul.m4a': 51.42857, 'assets/audio/muzyka-miasteczko.m4a': 65.45455, 'assets/audio/muzyka-las.m4a': 64, 'assets/audio/muzyka-final.m4a': 108, 'assets/audio/wiatr.m4a': 8, 'assets/audio/ogien.m4a': 6 };
const L = [0, .3, .62, .95];
export function setVol(k, v) { vol[k] = v; try { localStorage.setItem('wiktoria-dzwiek', JSON.stringify(vol)); } catch { } apply(); }
function apply() { if (!ctx) return; mus.gain.setTargetAtTime(L[vol.m] * .62, ctx.currentTime, .08); sfx.gain.setTargetAtTime(L[vol.s], ctx.currentTime, .05); }
async function get(url) {
  if (!url || !ctx) return null; if (buf[url]) return buf[url];
  return wait[url] ||= fetch(url).then(r => r.ok ? r.arrayBuffer() : null).then(b => b && new Promise((ok, no) => ctx.decodeAudioData(b, ok, no))).then(b => buf[url] = b).catch(() => null);
}
export function unlock() { // przeglądarki pozwalają grać dopiero po geście użytkownika
  if (!ctx) {
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    try { ctx = new AC(); } catch { return; } mus = ctx.createGain(); sfx = ctx.createGain(); mus.gain.value = 0; mus.connect(ctx.destination); sfx.connect(ctx.destination); apply();
    FX.forEach(n => get(`assets/audio/${n}.m4a`)); if (want) music(want);
  }
  if (ctx.state !== 'running') ctx.resume().catch(() => { });
}
export function suspend(on) { if (!ctx) return; (on ? ctx.suspend() : ctx.resume()).catch(() => { }); }
export async function music(name, fade = 1.6) {
  want = name; if (!ctx || now?.name === name) return;
  const old = now; now = { name }; const me = now;
  if (old?.g) { old.g.gain.setTargetAtTime(0, ctx.currentTime, fade / 4); old.s.stop(ctx.currentTime + fade * 1.5); }
  const url = name && config.muzyka[name], b = await get(url); if (!b || now !== me) return;
  const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = b; s.loop = true;
  let off = 0; const len = LOOP[url]; if (len && b.duration > len + .3 && b.duration < len + .9) { s.loopStart = off = .3; s.loopEnd = .3 + len; } // własne utwory mają zakładkę do idealnej pętli
  g.gain.value = 0; g.gain.setTargetAtTime(1, ctx.currentTime, fade / 3); s.connect(g).connect(mus); s.start(0, off); me.s = s; me.g = g;
}
export function play(n, v = 1, rate = 1, pan = 0) {
  if (!ctx || ctx.state !== 'running' || !vol.s) return; const b = buf[`assets/audio/${n}.m4a`]; if (!b) return;
  const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = v; let out = g;
  if (pan && ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, pan)); g.connect(p); out = p; } s.connect(g); out.connect(sfx); s.start();
}
export async function ambient(n, v) { // pętle tła: wiatr, ogień
  if (!ctx) return; let l = loops[n];
  if (!l) { if (v <= .001) return; loops[n] = l = {}; const b = await get(`assets/audio/${n}.m4a`); if (!b) return; l.g = ctx.createGain(); l.g.gain.value = 0; l.s = ctx.createBufferSource(); l.s.buffer = b; l.s.loop = true; l.s.loopStart = .3; l.s.loopEnd = .3 + (LOOP[`assets/audio/${n}.m4a`] || b.duration - .35); l.s.connect(l.g).connect(sfx); l.s.start(); }
  if (l.g && Math.abs((l.v ?? 0) - v) > .01) { l.v = v; l.g.gain.setTargetAtTime(v, ctx.currentTime, .4); }
}
