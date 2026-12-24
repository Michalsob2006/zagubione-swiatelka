// Fabuła: zadania, postacie, dialogi i rozmieszczenie rzeczy do odkrycia.
import { Actor } from './world.js'; import { say, choice, toast } from './hud.js'; import * as snd from './audio.js'; import { A, world as spr, addLight, V } from './gfx.js'; import config from '../config.js';
const KEY = 'wiktoria-zapis-1', fresh = () => ({ map: 'town', x: 600, y: 912, dir: 'down', start: false, intro: false, gifts: [], orn: [], bakery: 0, box: [], lamps: 0, lampsLit: [], pond: 0, flakes: [], star: 0, foxAt: 0, bells: [], secrets: [], cat: false, hung: 0, done: false, time: 0, focus: null });
const GIFTS = [['town', 470, 224, 0, 'za piekarnią'], ['town', 92, 630, 1, 'między domami na zachodzie'], ['town', 330, 1002, 2, 'na południe od stawu'], ['town', 1328, 926, 3, 'w zagajniku za rzeką'], ['town', 806, 972, 4, 'na ścieżce za domem Mikołaja'], ['forest', 128, 350, 0, 'na zachodniej polanie w lesie'], ['forest', 574, 638, 1, 'przy leśnej chatce'], ['bakery', 238, 196, 3, 'w samej piekarni']];
const FLAKES = [[210, 860], [262, 838], [318, 866], [286, 906], [226, 912], [372, 914]];
const FOX = [[400, 605], [470, 530], [498, 450], [450, 350], [402, 280], [440, 185], [560, 160], [680, 182], [735, 292], [848, 400], [836, 560], [846, 700]];
const LAMPS = [[975, 578], [1196, 582], [1356, 430], [398, 676], [318, 452]];
const ORN = ['Piernikowe Serce', 'Szklana Latarenka', 'Lodowa Bombka', 'Wigilijna Gwiazda'];
const wait = s => new Promise(ok => setTimeout(ok, s * 1000));
export class Story {
  constructor(G) { this.G = G; this.S = fresh(); }
  load() { try { const d = JSON.parse(localStorage.getItem(KEY)); if (d && d.start && A.data.maps[d.map]) { this.S = { ...fresh(), ...d }; return true; } } catch { } return false; }
  has() { try { return !!JSON.parse(localStorage.getItem(KEY))?.start; } catch { return false; } }
  save() { const p = this.G.world?.player; if (p && !this.G.busy && !this.S.finalLock) { this.S.x = Math.round(p.x); this.S.y = Math.round(p.y); this.S.dir = p.dir; this.S.map = this.G.world.name; } if (this.S.start) try { localStorage.setItem(KEY, JSON.stringify(this.S)); } catch { } }
  reset() { this.S = fresh(); this.S.start = true; }
  lit(g) { const S = this.S; if (S.done) return true; return g === 1 ? S.bakery >= 3 : g === 4 ? S.lamps >= 3 : g === 2 ? S.pond >= 3 : g === 3 ? S.star >= 4 : false; }
  // ── cel i podpowiedzi ─────────────────────────────────────────
  goal() {
    const S = this.S; if (S.done) return null; if (!S.intro) return { text: 'Porozmawiaj z Mikołajem przy choince', map: 'town', x: 742, y: 634 };
    const q = {
      bakery: () => S.bakery >= 3 ? null : S.bakery === 0 ? { text: 'Zajrzyj do piekarni pani Haliny', map: 'bakery', x: 228, y: 132 } : S.box.length < 3 ? (n => ({ text: `Rozdaj pierniczki sąsiadom (${S.box.length}/3)`, map: 'town', ...n }))([['jan', 584, 694], ['marta', 1010, 640], ['snowman', 462, 902]].filter(b => !S.box.includes(b[0])).map(b => ({ x: b[1], y: b[2] })).sort((a, b) => this.dist(a) - this.dist(b))[0]) : { text: 'Wróć do pani Haliny', map: 'bakery', x: 228, y: 132 },
      lamps: () => S.lamps >= 3 ? null : S.lamps === 0 ? { text: 'Odwiedź latarnika Feliksa za mostkiem', map: 'town', x: 1186, y: 634 } : S.lampsLit.length < 5 ? (n => ({ text: `Zapal zgaszone latarnie (${S.lampsLit.length}/5)`, map: 'town', ...n }))(LAMPS.map((l, i) => ({ x: l[0], y: l[1], i })).filter(l => !S.lampsLit.includes(l.i)).sort((a, b) => this.dist(a) - this.dist(b))[0]) : { text: 'Porozmawiaj z panem Feliksem na placu', map: 'town', x: 660, y: 704 },
      pond: () => S.pond >= 3 ? null : S.pond === 0 ? { text: 'Sprawdź, co się dzieje nad stawem', map: 'town', x: 226, y: 794 } : S.flakes.length < 6 ? (n => ({ text: `Zbierz lodowe gwiazdki na stawie (${S.flakes.length}/6)`, map: 'town', ...n }))(FLAKES.map((l, i) => ({ x: l[0], y: l[1], i })).filter(l => !S.flakes.includes(l.i)).sort((a, b) => this.dist(a) - this.dist(b))[0]) : { text: 'Zanieś gwiazdki Zosi', map: 'town', x: 226, y: 794 },
      star: () => S.star >= 4 ? null : S.star === 0 ? { text: 'Poszukaj gwiazdy w lesie za mostkiem', map: 'forest', x: 330, y: 606 } : S.star === 1 ? { text: 'Idź za lisem', map: 'forest', x: FOX[S.foxAt][0], y: FOX[S.foxAt][1] } : S.star === 2 ? { text: 'Zadzwoń dzwonami: od najmniejszego do największego', map: 'forest', x: 870, y: 700 } : { text: 'Zabierz gwiazdę', map: 'forest', x: 870, y: 734 },
    };
    if (S.focus && q[S.focus]) { const r = q[S.focus](); if (r) return r; } const act = Object.keys(q).filter(k => S[k] > 0 && q[k]()), rest = act.length ? act : ['bakery', 'pond', 'lamps', 'star'].filter(k => q[k]()); if (rest.length) return q[rest[0]]();
    if (S.gifts.length < 8) { const l = GIFTS.map((g, i) => ({ map: g[0], x: g[1], y: g[2], i })).filter(g => !S.gifts.includes(g.i)); const n = l.filter(g => g.map === this.G.world.name).sort((a, b) => this.dist(a) - this.dist(b))[0] || l[0]; return { text: `Odszukaj pozostałe prezenty: ${GIFTS[n.i][4]}`, ...n }; }
    if (S.hung === 0 && !S.ready) return { text: 'Wróć do Mikołaja przy choince', map: 'town', x: 742, y: 634 }; return { text: `Ozdób choinkę (${S.hung}/4)`, map: 'town', x: 690, y: 616 };
  }
  dist(p) { const q = this.G.world?.player || this.S; return Math.hypot(p.x - q.x, p.y - q.y); }
  route(t) { const m = this.G.world.name; if (!t.map || t.map === m) return t; if (m === 'town') return t.map === 'bakery' ? { x: 411, y: 362 } : { x: 1322, y: 134 }; return m === 'forest' ? { x: 212, y: 856 } : { x: 151, y: 210 }; }
  journal() {
    const S = this.S; return [{ i: 0, name: ORN[0], done: S.bakery >= 3, st: ['Pani Halina w piekarni na pewno coś wie.', `Pierniczki rozdane: ${S.box.length}/3`, 'Wróć do piekarni.', 'Odzyskane!'][Math.min(3, S.bakery >= 3 ? 3 : S.bakery === 0 ? 0 : S.box.length < 3 ? 1 : 2)] }, { i: 1, name: ORN[1], done: S.lamps >= 3, st: S.lamps >= 3 ? 'Odzyskana!' : S.lamps ? `Latarnie zapalone: ${S.lampsLit.length}/5` : 'Pan Feliks mieszka za mostkiem.' }, { i: 2, name: ORN[2], done: S.pond >= 3, st: S.pond >= 3 ? 'Odzyskana!' : S.pond ? `Lodowe gwiazdki: ${S.flakes.length}/6` : 'Ktoś martwi się nad stawem.' }, { i: 3, name: ORN[3], done: S.star >= 4, st: S.star >= 4 ? 'Odzyskana!' : S.star ? (S.star === 1 ? 'Lis zna drogę przez las.' : 'Dzwony: od najmniejszego do największego.') : 'Spadła gdzieś w lesie.' }];
  }
  // ── nagrody ───────────────────────────────────────────────────
  async ornament(i, g) {
    const { G, S } = this, p = G.world.player; if (S.orn.includes(i)) return; S.orn.push(i); S.focus = null; G.lock(1); snd.play('ozdoba'); await this.lift('orn' + i, 1.5, i === 3); toast('orn' + i, ORN[i], `Ozdoby: ${S.orn.length}/4`); G.lock(-1);
    if (g) { snd.play('zadanie', .8); G.world.burst(p.x, p.y - 30, 26, ['#ff5a5a', '#ffd35a', '#6fe08a', '#6fb8ff']); } this.save(); if (S.orn.length === 4) setTimeout(() => toast('star', 'Masz wszystkie ozdoby!', S.gifts.length < 8 ? `Prezenty: ${S.gifts.length}/8` : 'Mikołaj czeka przy choince'), 1500);
  }
  async lift(s, t = 1.1, star) { const p = this.G.world.player, w = this.G.world; p.dir = 'down'; p.vx = p.vy = 0; p.play('pickup', 9); await wait(.32); p.hold = (g, e, x, y, l) => { spr(g, s, x, y - 47 - Math.round(Math.sin(w.t * 5))); if (A.data.world[s].e) spr(e, s, x, y - 47 - Math.round(Math.sin(w.t * 5)), 'world_e'); addLight(l, x, y - 52, 40, '#ffd890', 1); }; w.burst(p.x, p.y - 52, star ? 34 : 14); await wait(t); p.hold = null; p.anim = 'idle'; }
  async joy(a, t = 1) { a.play('joy', 9, true); await wait(t); a.anim = 'idle'; }

  // ── zaludnianie map ───────────────────────────────────────────
  populate(w) {
    const { S, G } = this, use = (x, y, r, label, fn, o = {}) => (w.uses.push({ x, y, r, label, fn, ...o }), w.uses.at(-1));
    const npc = (id, x, y, fn, o = {}) => { const a = new Actor({ id, sheet: o.sheet || id, x, y, ...o }); w.actors.push(a); if (fn) a.use = use(x, y, 27, o.label || 'Porozmawiaj', async () => { const p = w.player; if (!o.still) a.face(p.x, p.y); p.face(a.x, a.y); a.goal = null; a.talking = true; try { await fn(a, p); } finally { a.talking = false; } }, { actor: a, h: o.h }); w[id] = a; return a; };
    GIFTS.forEach((g, i) => { if (g[0] === w.name && !S.gifts.includes(i)) w.items.push({ kind: 'gift', s: 'gift' + g[3], x: g[1], y: g[2], t: i * .7, r: 14, take: () => this.gift(i, g[3]) }); });
    this[w.name](w, use, npc);
    if (S.cat && !w.cat) this.catFollow(w, npc);
  }
  async gift(i, k) { const { S, G } = this; if (S.gifts.includes(i)) return; S.gifts.push(i); G.lock(1); snd.play('prezent'); await this.lift('gift' + k, .75); G.lock(-1); toast('gift' + k, 'Znaleziony prezent!', `Prezenty: ${S.gifts.length}/8`); if (S.gifts.length === 8) setTimeout(() => toast('gift0', 'To już wszystkie prezenty!', S.orn.length < 4 ? `Ozdoby: ${S.orn.length}/4` : 'Mikołaj czeka przy choince'), 1200); this.save(); }
  secret(id, icon, txt) { if (this.S.secrets.includes(id)) return; this.S.secrets.push(id); snd.play('magia', .8); toast(icon, 'Odkryty sekret!', txt); this.save(); }

  town(w, use, npc) {
    const { S, G } = this, D = S.done; const say2 = (a, ...l) => say(a, l);
    // Mikołaj
    npc('santa', 742, 630, async a => {
      if (D) return say2('santa', 'Ho, ho, ho! Tak pięknie świecącego miasteczka nie widziałem od stu lat.', 'Odpocznij, pospaceruj, pogłaszcz kota. Święta są właśnie od tego.');
      if (!S.intro) {
        await say2('santa', 'Ho, ho… ho. Wiktoria! Jak dobrze, że jesteś.', 'Psotny północny wiatr zerwał z choinki cztery magiczne ozdoby i porozrzucał prezenty po całej okolicy.');
        await say2('wik', 'To dlatego na placu jest tak ciemno…'); await say2('santa', 'Właśnie. Bez ozdób światełka nie zapłoną, a moje kolana nie przepadają już za zaspami.'); await say2('wik_joy', 'Zostaw to mnie. Znajdę ozdoby i wszystkie prezenty!');
        await say2('santa', 'Wiedziałem! Zacznij, gdzie chcesz: w piekarni, nad stawem, u latarnika Feliksa za mostkiem albo w lesie, dokąd spadła gwiazda.', 'I rozglądaj się za prezentami. Jest ich osiem. Wiatr lubi zakamarki!');
        S.intro = true; snd.play('zadanie'); toast('orn3', 'Nowa przygoda!', '4 ozdoby i 8 prezentów'); this.save(); return;
      }
      if (S.orn.length < 4) { const l = 4 - S.orn.length; return say2('santa', S.orn.length ? `Świetnie ci idzie! Brakuje jeszcze ${l === 1 ? 'jednej ozdoby' : `${{ 2: 'dwóch', 3: 'trzech' }[l]} ozdób`}. Widzisz, jak miasteczko budzi się do życia?` : 'Piekarnia, staw, latarnik za mostkiem i las. W każdym z tych miejsc wiatr coś zostawił.'); }
      if (S.gifts.length < 8) { const m = GIFTS.map((g, i) => [i, g[4]]).filter(g => !S.gifts.includes(g[0])); return say2('santa', 'Masz wszystkie ozdoby! Zostały jeszcze prezenty.', `Wiatr szepnął mi, że jeden leży ${m[0][1]}.`); }
      if (!S.ready) { await say2('santa', 'Cztery ozdoby. Osiem prezentów. A niech mnie, udało ci się!', 'Czyń honory, Wiktorio. Choinka czeka na ciebie.'); S.ready = true; this.save(); return; } return say2('santa', 'No dalej, podejdź do choinki. Wszyscy wstrzymali oddech!');
    });
    // choinka
    use(690, 604, 34, 'Powieś ozdobę', () => this.decorate(w), { h: 60, when: () => S.ready && S.hung < 4 && !D });
    // Pan Jan przy ogniu
    const box = async (id, a) => { S.box.push(id); snd.play('przedmiot'); await this.lift('cookies', .7); toast('cookies', 'Pierniczki dostarczone!', `${S.box.length}/3`); if (S.box.length === 3) S.focus = 'bakery'; this.save(); };
    npc('jan', 584, 694, async a => {
      if (S.bakery === 1 && !S.box.includes('jan')) { await say2('jan', 'Paczka od Haliny? Poznaję po zapachu! Cynamon, goździki i odrobina skórki pomarańczowej.'); await box('jan'); return say2('jan', 'Dziękuję, Wiktorio. Teraz ogień grzeje podwójnie.'); }
      return say2('jan', D ? 'No i jak tu nie wierzyć w Mikołaja, co?' : S.box.includes('jan') ? 'Zostawiłem sobie jeden pierniczek na później. No dobrze, okruszek.' : 'Ogrzej się przy ogniu. Wiatr dziś psotny, a wieczór długi.');
    }, { dir: 'side' });
    npc('marta', 1010, 636, async a => {
      if (S.bakery === 1 && !S.box.includes('marta')) { await say2('marta', 'Dla mnie? Pani Halina pamiętała! W zeszłym roku mówiłam, że uwielbiam te z lukrem.'); await box('marta'); return say2('marta', 'Zjem na mostku. Stąd najlepiej widać, jak płynie kra.'); }
      return say2('marta', D ? 'Światła odbijają się w rzece. Mogłabym tu stać do rana.' : 'Lubię ten mostek. Za nim jest dom latarnika i ścieżka do lasu.');
    });
    npc('snowman', 462, 904, async a => {
      if (S.bakery === 1 && !S.box.includes('snowman')) { await say2('snowman', 'Paczka? Dla mnie? Naprawdę?', 'Nie jadam pierników, topnieję przy ciepłym. Ale jeszcze nikt nigdy nie przyniósł mi prezentu!'); await box('snowman'); return say2('snowman', 'Postawię je tu i będę na nie patrzeć aż do wiosny.'); }
      return say2('snowman', S.box.includes('snowman') ? 'To najlepszy dzień w moim życiu. Mam trzy dni.' : 'Dzień dobry! Jestem Bolek. Świetna czapka. Zamieniłbym się, ale mój melonik przymarzł.');
    }, { still: true, solid: true, h: 50 });
    // Zosia, Antek i staw
    const flake = () => FLAKES.forEach((f, i) => { if (!S.flakes.includes(i) && !w.items.some(q => q.fi === i)) w.items.push({ kind: 'flake', fi: i, s: 'flake', x: f[0], y: f[1], t: i, r: 15, take: () => { S.flakes.push(i); snd.play('przedmiot', .9, 1 + S.flakes.length * .06); w.burst(f[0], f[1] - 10, 14, ['#ffffff', '#a4d8f4', '#6fb8ff']); toast('flake', 'Lodowa gwiazdka!', `${S.flakes.length}/6`); if (S.flakes.length === 6) S.pond = 2; this.save(); } }); });
    npc('zosia', 226, 788, async a => {
      if (S.pond === 0) { if (!S.intro) return say2('zosia', 'Cześć, Wiktoria! Mikołaj cię szukał. Stoi przy dużej choince.'); await say2('zosia', 'Wiatr zrzucił na lód magiczną bombkę i rozpadła się na sześć gwiazdek!', 'Są na środku stawu. A ja… no, trochę się boję ślizgać.'); await say2('wik', 'Spokojnie, ja się poślizgam za nas dwie.'); S.pond = 1; S.focus = 'pond'; flake(); this.save(); return say2('antek', 'Na lodzie trzeba się rozpędzić i skręcać wcześniej! Patrz na mnie!'); }
      if (S.pond === 1) return say2('zosia', `Widzę jeszcze ${6 - S.flakes.length === 1 ? 'jedną gwiazdkę' : `gwiazdki: ${6 - S.flakes.length}`}. Uważaj na zakrętach!`);
      if (S.pond === 2) { await say2('zosia', 'Masz wszystkie! Patrz, co się dzieje, kiedy są razem…'); G.lock(1); snd.play('magia'); for (let i = 0; i < 6; i++) { w.burst(a.x + Math.cos(i) * 16, a.y - 30 + Math.sin(i) * 12, 7, ['#ffffff', '#a4d8f4']); await wait(.14); } G.lock(-1); S.pond = 3; await this.ornament(2, true); await say2('zosia', 'Znowu jest cała! A światełka nad stawem… świecą!'); await this.joy(a, .9); return; }
      return say2('zosia', D ? 'To najpiękniejsza choinka na świecie!' : 'Chyba też spróbuję jazdy. Ale najpierw za rękę z Antkiem.');
    });
    if (S.pond === 1) flake();
    npc('antek', 330, 900, async () => say2('antek', D ? 'Wesołych Świąt! Patrz, piruet!' : 'Nie mogę się zatrzymać! To znaczy… nie chcę!'), { solid: false, label: 'Zagadaj', t: 0, think(dt) { if (this.talking || G.world !== w) { this.anim = 'idle'; return; } this.a = (this.a ?? 0) + dt * .62; const ox = this.x; this.x = 272 + Math.cos(this.a) * 84; this.y = 884 + Math.sin(this.a) * 38; this.dir = 'side'; this.flip = this.x < ox; this.anim = 'walk'; this.dist += dt * 9; this.use.x = this.x; this.use.y = this.y; if (Math.random() < dt * 5) w.puff(this.x, this.y, 1, '#e8f4ff'); } });
    // latarnik
    const allLit = S.lamps === 2 || S.lamps >= 3; npc('lamper', allLit ? 660 : 1186, allLit ? 704 : 634, async a => {
      if (S.lamps === 0) { await say2('lamper', 'Dobry wieczór, panienko. Wiatr zdmuchnął mi pięć latarni, a drabina przymarzła do płotu.', 'Weź mój zapalnik. Wystarczy podejść do latarni i dotknąć knota.'); await say2('wik', 'Pięć latarni. Zapamiętam!'); S.lamps = 1; S.focus = 'lamps'; snd.play('przedmiot'); toast('orn1', 'Zapalnik latarnika', 'Zapal pięć zgaszonych latarni'); this.save(); return; }
      if (S.lamps === 1) return say2('lamper', `Jeszcze ${5 - S.lampsLit.length}. Dwie stoją za mostkiem, jedna tuż przed nim, a dwie po zachodniej stronie miasteczka.`);
      if (S.lamps === 2) { await say2('lamper', 'Przyszedłem zobaczyć je z bliska. Wszystkie świecą!', 'Mam coś dla ciebie. Wiatr zawiesił to na mojej drabinie, a ja już wiem, że miało trafić do ciebie.'); S.lamps = 3; await this.ornament(1, true); return say2('lamper', 'Od czterdziestu lat zapalam światła. Dziś pierwszy raz ktoś zapalił je dla mnie.'); }
      return say2('lamper', D ? 'Tyle świateł, że mogę wreszcie iść na emeryturę. Do jutra.' : 'Popatrz na mostek. Lampki na poręczach też się obudziły.');
    });
    LAMPS.forEach((l, i) => { const o = w.byId['lamp' + i], on = () => { o.s = 'lamp1'; o.spr = A.data.world.lamp1; }; if (S.lampsLit.includes(i) || D) on(); else use(l[0], l[1] + 3, 24, 'Zapal latarnię', async () => { const p = w.player; G.lock(1); p.face(l[0], l[1] - 6); if (p.dir === 'down') p.dir = 'up'; p.dir = 'up'; p.play('reach', 5); snd.play('zapal'); await wait(.45); on(); S.lampsLit.push(i); w.burst(l[0], l[1] - 44, 22, ['#ffb83e', '#ffec94', '#ff7a2e']); await wait(.4); p.anim = 'idle'; G.lock(-1); if (S.lampsLit.length === 5) { S.lamps = 2; S.focus = 'lamps'; const a = w.lamper; if (!w.near(a.x, a.y, 20)) { a.x = 660; a.y = 704; } else { a.solid = false; a.go(660, 704).then(() => a.solid = true); a.speed = 70; } a.use.x = 660; a.use.y = 704; toast('orn1', 'Wszystkie latarnie świecą!', 'Pan Feliks czeka na placu'); } else toast('orn1', 'Latarnia zapalona', `${S.lampsLit.length}/5`); this.save(); }, { h: 66, when: () => S.lamps === 1 && !S.lampsLit.includes(i) }); });
    // Ola z psem spaceruje po placu
    const way = [[610, 744], [760, 748], [890, 640], [960, 606], [890, 640], [760, 748], [610, 744], [470, 700]]; let k = 0; const ola = npc('ola', 610, 744, async () => say2('ola', D ? 'Fafik szczeka na każdą lampkę po kolei. Zejdzie nam do Nowego Roku.' : 'Fafik wywąchał prezent gdzieś za domem Mikołaja, ale boi się tam iść. Tak, ten pies boi się śniegu.'), { solid: false, speed: 30, think(dt) { this.use.x = this.x; this.use.y = this.y; if (this.talking) { this.anim = 'idle'; return; } this.rest = (this.rest || 0) - dt; const p = w.player, q = way[k]; if (this.rest > 0) return; const near = Math.hypot(p.x - this.x, p.y - this.y) < 24; if (near) { this.goal = null; this.anim = 'idle'; this.rest = .6; return; } if (!this.goal) { if (Math.hypot(q[0] - this.x, q[1] - this.y) < 2) { k = (k + 1) % way.length; this.rest = k % 3 === 0 ? 2.5 : 0; } else this.goal = { x: q[0], y: q[1] }; } } });
    npc('dog', 596, 750, null, { solid: false, sh: 16, speed: 42, stride: 5, think() { const dx = ola.x - (ola.flip ? -1 : 1) * 24 - this.x, dy = ola.y + 5 - this.y, d = Math.hypot(dx, dy); if (d > 6) this.goal = { x: this.x + dx, y: this.y + dy }; else { this.goal = null; if (this.anim === 'walk') this.anim = 'idle'; } } });
    // kot Imbir
    if (!S.cat) { const c = npc('cat', 644, 920, async a => { G.lock(1); snd.play('kot'); w.player.dir = 'down'; w.player.play('pickup', 9); w.player.t = 0; for (let i = 0; i < 5; i++) { w.part({ x: a.x + Math.random() * 14 - 7, y: a.y - 14, vy: -16, life: 1.1, c: '#ff8a9a', glow: 1, star: 1, wob: 1 }); await wait(.13); } w.player.anim = 'idle'; G.lock(-1); await say(null, 'Kot Imbir mruczy jak mały traktor. Chyba postanowił iść z tobą.'); S.cat = true; this.secret('cat', 'gift4', 'Imbir idzie z tobą'); w.actors.splice(w.actors.indexOf(a), 1); w.uses.splice(w.uses.indexOf(a.use), 1); this.catFollow(w, npc, a.x, a.y); }, { label: 'Pogłaszcz', sh: 16, solid: false, h: 24, still: true }); }
    // drobiazgi
    use(500, 462, 30, 'Zajrzyj do studni', async () => { if (!S.secrets.includes('well')) { await say(null, 'Wrzucasz monetę. Plusk. Gdzieś w głębi odbija się jedna gwiazda.'); w.burst(500, 412, 26, ['#a4d8f4', '#ffffff', '#ffd35a']); await say('wik', 'Życzenie zostaje tajemnicą.'); this.secret('well', 'orn2', 'Życzenie przy studni'); } else await say(null, 'Woda cicho szemrze. Życzenie jest w dobrych rękach.'); }, { h: 60 });
    use(1268, 742, 26, 'Nasyp okruszków', async () => { if (S.secrets.includes('bird')) return say(null, 'Rudziki jedzą w najlepsze.'); G.lock(1); snd.play('dalej'); await wait(.4); for (let i = 0; i < 4; i++) { const b = { x: 1200 + i * 40, y: 640, hx: 1250 + i * 12, hy: 744 + (i % 2) * 9, tame: 1, fly: 1, vx: 0, vy: 0 }; w.birds.push(b); const t0 = w.t, x0 = b.x, y0 = b.y; b.land = 1; (async () => { for (let k = 0; k < 1; k = (w.t - t0) / 1.3) { b.x = x0 + (b.hx - x0) * k; b.y = y0 + (b.hy - y0) * k - Math.sin(k * 3.14) * 20; b.vx = b.hx - x0; b.vy = 0; await wait(.016); } b.fly = 0; b.x = b.hx; b.y = b.hy; b.flip = i % 2; })(); } await wait(1.6); G.lock(-1); await say(null, 'Z gałęzi sfruwają cztery rudziki. Zima od razu wydaje się cieplejsza.'); this.secret('bird', 'feeder', 'Kolacja dla rudzików'); }, { h: 52 });
    if (S.secrets.includes('bird')) for (let i = 0; i < 4; i++) w.birds.push({ x: 1250 + i * 12, y: 744 + (i % 2) * 9, hx: 1250 + i * 12, hy: 744 + (i % 2) * 9, tame: 1, flip: i % 2 });
    for (const [x, y] of [[470, 420], [486, 428], [820, 390], [1010, 860], [1000, 872], [290, 580], [1240, 540]]) w.birds.push({ x, y, hx: x, hy: y });
    use(658, 916, 24, 'Otwórz kartkę', () => say(null, config.kartka), { h: 36 });
    use(930, 642, 22, 'Przeczytaj', () => say(null, ['→ Mostek, dom latarnika, las.', 'W drugą stronę: rynek, piekarnia, staw.']), { h: 46 });
    use(868, 706, 26, 'Obejrzyj sanie', () => say('wik', D ? 'Puste sanie to dobry znak. Wszystko trafiło tam, gdzie trzeba.' : 'Sanie Mikołaja! Renifery pewnie odpoczywają przed nocą.'), { h: 46 });
    for (const [x, y, t, k] of [[536, 550, 'Szklane bombki w każdym kolorze. W każdej odbija się malutka Wiktoria.', 0], [534, 658, 'Świece, gałązki jodły i sznurki suszonych pomarańczy.', 1], [846, 546, 'Gorące precle! Sprzedawca zostawił kartkę: „Zaraz wracam, szukam czapki”.', 2]]) use(x, y, 32, 'Obejrzyj stragan', () => say(null, t), { h: 74 });
    const door = (id, txt) => { const o = w.objs.find(q => q.s === id), d = o.spr.door; use(o.x + d[0], o.y + d[1] + 4, 20, id === 'h_bakery' ? 'Wejdź' : 'Zapukaj', id === 'h_bakery' ? () => G.travel('bakery', 151, 198, 'up', 'drzwi') : () => (snd.play('drzwi', .6), say(null, txt)), { h: 44 }); };
    door('h_bakery'); door('h_blue', 'Ktoś w środku stroi skrzypce. Prawie mu wychodzi.'); door('h_red', 'Przez okno widać, jak cała rodzina lepi pierogi. Ktoś macha do ciebie mąką.'); door('h_plum', 'Za drzwiami słychać śmiech i szelest papieru do pakowania.'); door('h_gold', '„Proszę nie pukać, pilnujemy karpia” – głosi kartka.'); door('h_santa', 'Drzwi pachną żywicą. W środku ktoś cicho sprawdza listę. Dwa razy.'); door('h_green', 'Na wycieraczce napis: „Najpierw światło, potem kawa. F.”'); door('h_wik', 'Dom poczeka. Najpierw przygoda!');
    w.exits = [{ x: 1290, y: 70, w: 66, h: 82, go: () => S.intro ? G.travel('forest', 214, 826, 'up') : this.wall(w, 'Las może poczekać. Najpierw Mikołaj.', 0, 14) }];
  }
  async wall(w, t, dx, dy) { const p = w.player; this.G.lock(1); p.vx = p.vy = 0; p.dir = 'down'; await p.go(p.x + dx, p.y + dy); this.G.lock(-1); await say('wik', t); }
  catFollow(w, npc, x, y) { const p = w.player, tr = []; const c = npc('cat', x ?? p.x - 14, y ?? p.y + 4, null, { solid: false, sh: 16, speed: 78, stride: 5, think(dt) { const l = tr.at(-1); if (!l || Math.hypot(l[0] - p.x, l[1] - p.y) > 5) tr.push([p.x, p.y]); if (tr.length > 60) tr.shift(); const d = Math.hypot(p.x - this.x, p.y - this.y); if (d > 180) { this.x = p.x - 12; this.y = p.y; tr.length = 0; } if (d > 30 && tr.length) { let q = tr[0]; if (Math.hypot(q[0] - this.x, q[1] - this.y) < 4) { tr.shift(); q = tr[0]; } if (q) this.goal = { x: q[0], y: q[1] }; this.speed = d > 60 ? 100 : 72; } else { this.goal = null; if (this.anim === 'walk') this.anim = 'idle'; } } }); w.cat = c; }

  // ── ozdabianie choinki i wejście w finał ─────────────────────
  async decorate(w) {
    const { S, G } = this, p = w.player; G.lock(1); const i = S.hung, o = w.byId.tree, h = o.spr.hooks[i]; p.dir = 'up'; p.play('reach', 5); snd.play('dalej'); const x0 = p.x, y0 = p.y - 40, x1 = o.x + h[0], y1 = o.y + h[1], T0 = w.t, D = i === 3 ? 1.9 : 1.1; w.cam.focus = i === 3 ? { x: 690, y: 500 } : { x: 690, y: 560 }; w.cam.k = 2.4;
    w.extra = (g, e, l, cx, cy) => { const k = Math.min(1, (w.t - T0) / D), q = k * k * (3 - 2 * k), x = x0 + (x1 - x0) * q + Math.sin(k * 6.28) * 16 * (1 - k), y = y0 + (y1 - y0) * q - Math.sin(k * 3.14) * 22, s = i === 3 ? 'star' : 'orn' + i; spr(g, s, x - cx, y - cy + 10); if (A.data.world[s].e) spr(e, s, x - cx, y - cy + 10, 'world_e'); addLight(l, x - cx, y - cy, 50, '#ffe0a0', 1); if (Math.random() < .5) w.part({ x, y, vy: 8, g: 20, life: .8, c: '#ffe9a6', glow: 1, star: Math.random() < .4 }); };
    while (w.t - T0 < D) await wait(.03); w.extra = null; S.hung++; snd.play('ozdoba', .8, 1 + i * .06); w.burst(x1, y1, 24, ['#ffd35a', '#ffffff', '#ff9ad0', '#6fb8ff']); p.anim = 'idle'; await wait(.6); this.save();
    if (S.hung === 4) { await wait(.4); G.lock(-1); G.finale(); return; } w.cam.focus = null; await this.joy(p, .5); G.lock(-1);
  }

  bakery(w, use, npc) {
    const { S, G } = this; npc('baker', 228, 118, async a => {
      const s = (...l) => say('baker', l); if (S.done) return s('Wiktorio, kochana! Jest świeża blacha makowca. Bierz, zanim Mikołaj się dowie.');
      if (S.bakery === 0) { if (!S.intro) return s('Dobry wieczór, Wiktorio! Mikołaj pytał o ciebie. Stoi przy choince i wzdycha tak, że słychać aż tu.'); await s('Wiktoria! Spadasz mi z nieba. Upiekłam pierniczki dla sąsiadów, ale nie mogę odejść od pieca.', 'Zaniesiesz trzy paczuszki? Pan Jan grzeje się przy ogniu na placu, Marta stoi przy mostku, a Bolek mieszka nad stawem.'); await say('wik', 'Bolek? To chyba bałwan…'); await s('No i? Każdy lubi dostać pierniczki.'); S.bakery = 1; S.focus = 'bakery'; snd.play('przedmiot'); toast('cookies', 'Trzy paczuszki pierniczków', 'Jan, Marta i Bolek'); this.save(); return; }
      if (S.box.length < 3) return s(`Zostało paczuszek: ${3 - S.box.length}. ${!S.box.includes('jan') ? 'Jan jest przy ogniu na placu.' : !S.box.includes('marta') ? 'Marta czeka przy mostku.' : 'Bolek mieszka nad stawem.'}`);
      if (S.bakery < 3) { await s('Wszystkim smakowało? Nawet Bolkowi? Mówiłam!', 'A wiesz, co wiatr wrzucił mi przez komin prosto do ciasta? Zobacz sama.'); S.bakery = 3; await this.ornament(0, true); return s('Piernikowe Serce! Teraz pachnie i choinką, i cynamonem. Leć, kochana!'); } return s('Zaglądaj, kiedy chcesz. Tu zawsze jest ciepło.');
    }, { still: true, solid: false });
    const b = w.uses.at(-1); b.y = 140; b.r = 36; b.h = 66; use(73, 104, 28, 'Ogrzej się', () => say(null, 'Ogień trzaska, a szyby parują. Przez chwilę nie ma na świecie nic ważniejszego.'), { h: 50 }); use(74, 168, 26, 'Spójrz na stolik', () => say(null, 'Kubek gorącej czekolady z karteczką: „Dla Wiktorii”.'), { h: 40 });
    w.exits = [{ x: 130, y: 205, w: 44, h: 20, go: () => G.travel('town', 411, 376, 'down', 'drzwi') }];
  }
  forest(w, use, npc) {
    const { S, G } = this; if (S.star === 1 && S.foxAt >= FOX.length - 1) S.star = 2; const s = (...l) => say('owl', l), foxPos = S.star >= 2 ? [915, 735] : FOX[S.foxAt]; for (const [x, y] of [[420, 260], [600, 170], [150, 420], [690, 640]]) w.birds.push({ x, y, hx: x, hy: y });
    npc('owl', 330, 596, async a => {
      if (S.done) return s('Hu-huu. Stąd widać całe miasteczko. Świeci jak drugie niebo.'); snd.play('sowa', .8);
      if (S.star === 0) { await s('Hu-huu. Szukasz gwiazdy? Widziałam ją. Przeleciała nad drzewami i spadła na najdalszą polanę.', 'Drogę zna tylko lis. Idź za nim, a nie zabłądzisz.', 'A gdy staniesz przed trzema dzwonami, pamiętaj: od najmniejszego do największego.'); S.star = 1; S.focus = 'star'; this.save(); return; }
      return s(S.star >= 4 ? 'Gwiazda wraca na swoje miejsce. Dobrze się spisałaś.' : S.star === 1 ? 'Lis czeka na ścieżce. Jest szybki, ale cierpliwy.' : 'Trzy dzwony. Od najmniejszego do największego. Hu-huu.');
    }, { still: true, solid: false, sh: 0, yo: 14, z: 5, h: 34 });
    const fox = npc('fox', foxPos[0], foxPos[1], async a => say(null, S.star >= 4 ? 'Lis mruży oczy. Wygląda na bardzo z siebie zadowolonego.' : 'Lis przekrzywia głowę i patrzy w głąb ścieżki.'), { still: true, solid: false, sh: 22, speed: 104, stride: 6, label: 'Przywitaj się', h: 26, think() { this.use.x = this.x; this.use.y = this.y; if (S.star !== 1 || this.goal || G.busy) return; const p = w.player; if (S.foxAt < FOX.length - 1) { if (Math.hypot(p.x - this.x, p.y - this.y) < 66) { S.foxAt++; const q = FOX[S.foxAt]; this.goal = { x: q[0], y: q[1], ok: () => { if (S.foxAt < FOX.length - 1) this.flip = p.x < this.x; else { S.star = 2; S.focus = 'star'; toast('bell1', 'Polana Trzech Dzwonów', 'Od najmniejszego do największego'); this.x = q[0]; this.go(915, 735); } } }; w.puff(this.x, this.y, 6, '#e9f0fb'); } } } });
    w.uses.find(u => u.actor === fox).when = () => S.star !== 1;
    // dzwony: obiekty bell0 = średni, bell1 = duży, bell2 = mały
    const size = [1, 2, 0]; [0, 1, 2].forEach(i => { const o = w.byId['bell' + i]; use(o.x, o.y + 6, 24, 'Zadzwoń', async () => {
      const z = size[i]; snd.play('dzwon-' + ['maly', 'sredni', 'duzy'][z]); o.ring = 1; const dec = setInterval(() => { o.ring *= .94; if (o.ring < .04) { o.ring = 0; clearInterval(dec); } }, 40); w.burst(o.x, o.y - 26 - z * 8, 12, ['#a4d8f4', '#ffffff', '#6fb8ff']); w.shake = .25; if (S.star >= 3 || S.star === 0) return; if (S.star === 1) { S.star = 2; }
      if (z === S.bells.length) { S.bells.push(z); if (S.bells.length === 3) { G.lock(1); await wait(.7); w.cam.focus = { x: 870, y: 716 }; snd.play('magia'); await wait(.6); const pd = w.byId.pedestal; for (let k = 0; k < 8; k++) { pd.wob = 1 + k * .25; w.burst(870, 704, 5, ['#dff4ff', '#a4d8f4']); await wait(.12); } pd.wob = 0; pd.s = 'pedestal0'; pd.spr = A.data.world.pedestal0; w.burst(870, 702, 46, ['#ffffff', '#ffd35a', '#a4d8f4'], 90); S.star = 3; snd.play('ozdoba'); this.starItem(w); await wait(1.2); w.cam.focus = null; G.lock(-1); } } else { S.bells = z === 0 ? [0] : []; if (z !== 0 || true) { await wait(.35); snd.play('pomylka', .7); if (!S.bells.length) await say(null, 'Echo cichnie. Dzwony chyba wolą inną kolejność…'); } } this.save();
    }, { h: [54, 72, 46][i] }); });
    if (S.star >= 3) { const pd = w.byId.pedestal; pd.s = 'pedestal0'; pd.spr = A.data.world.pedestal0; if (S.star === 3) this.starItem(w); }
    use(604, 690, 26, 'Usiądź przy ogniu', () => say(null, 'Ktoś zostawił ognisko i dwa kubki. Las szumi prawie jak morze.'), { h: 34 }); use(660, 628, 20, 'Zapukaj', () => (snd.play('drzwi', .6), say(null, 'Na drzwiach kartka: „Jestem w miasteczku. Dołóż do ognia, jeśli zmarzniesz. Jan”.')), { h: 44 });
    w.exits = [{ x: 150, y: 848, w: 130, h: 40, go: () => G.travel('town', 1322, 206, 'down') }];
  }
  starItem(w) { const { S, G } = this; w.items.push({ kind: 'star', star: 1, s: 'orn3', x: 870, y: 736, t: 0, pop: 0, r: 22, take: async () => { S.star = 4; await this.ornament(3, true); await say('wik_joy', 'Jest cieplejsza, niż myślałam!'); if (await choice(null, 'Lis trąca cię nosem. Zna skrót na skraj lasu. Idziesz z nim?', ['Tak, wracamy', 'Zostanę tu']) === 0) G.travel('town', 1322, 206, 'down'); } }); }
}
