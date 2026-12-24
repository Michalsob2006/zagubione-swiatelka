// Tworzy public/sw.js: lista wszystkich plików gry do działania offline + numer wersji z ich zawartości.
import { readdirSync, readFileSync, writeFileSync, statSync } from 'node:fs'; import { createHash } from 'node:crypto'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../public'), files = [], h = createHash('sha256'); let size = 0;
(function walk(d) { for (const n of readdirSync(d).sort()) { if (n.startsWith('.') || n === 'sw.js' || /\.txt$|icon-1024/.test(n)) continue; const f = path.join(d, n); if (statSync(f).isDirectory()) { walk(f); continue; } const r = path.relative(root, f).split(path.sep).join('/'), b = readFileSync(f); files.push(r); h.update(r).update(b); size += b.length; } })(root);
const v = h.digest('hex').slice(0, 12);
writeFileSync(path.join(root, 'sw.js'), `// Plik generowany: npm run build
const WERSJA = 'swiatelka-${v}', PLIKI = ${JSON.stringify(['./', ...files.map(encodeURI)], null, 1)};
self.addEventListener('install', e => e.waitUntil(caches.open(WERSJA).then(c => c.addAll(PLIKI.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('swiatelka-') && n !== WERSJA).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(WERSJA), hit = await c.match(e.request.mode === 'navigate' ? './' : e.request, { ignoreSearch: true }); if (!hit) return fetch(e.request);
    const zakres = /^bytes=(\\d+)-(\\d*)$/.exec(e.request.headers.get('range') || ''); if (!zakres) return hit; // Safari prosi o fragmenty plików audio
    const b = await hit.arrayBuffer(), a = +zakres[1], z = zakres[2] ? +zakres[2] : b.byteLength - 1; return new Response(b.slice(a, z + 1), { status: 206, headers: { 'Content-Range': \`bytes \${a}-\${z}/\${b.byteLength}\`, 'Content-Type': hit.headers.get('Content-Type') || '', 'Accept-Ranges': 'bytes' } });
  })());
});
`); console.log(`sw.js: ${files.length} plików, ${(size / 1e6).toFixed(1)} MB, wersja ${v}`);
