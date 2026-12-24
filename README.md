# Wiktoria i zagubione światełka

Świąteczna przygoda pixel art dla Wiktorii. Około 8–10 minut spokojnego grania: cztery magiczne ozdoby, osiem prezentów, trzy sekrety i finał na placu.

## Uruchomienie

```bash
npm start
```

Otwórz <http://localhost:8080>. Potrzebny jest tylko Node.js, gra nie ma żadnych zależności (`npm install` przydaje się wyłącznie do testów). Terminal pokaże też adres do otwarcia na telefonie w tej samej sieci Wi-Fi. Tryb offline i ikonka na ekranie wymagają jednak adresu `https://`, czyli opublikowanej wersji.

**Sterowanie:** WASD lub strzałki, `E` / spacja, `Esc`. Na telefonie: palec po lewej stronie prowadzi postać, przycisk po prawej to rozmowa i akcja. Działa też pad.

## Co możesz zmienić

Wszystko jest w [`public/config.js`](public/config.js):

- `wiadomosc` – napis w finale (`|` dzieli linie),
- `podpis` – mały dopisek pod spodem,
- `kartka` – list w czerwonej skrzynce obok domku Wiktorii,
- `zdjecia` – pliki wrzuć do `public/zdjecia/` i dopisz na liście; pokażą się jako polaroidy po napisie,
- `muzyka` – podmień pliki w `public/assets/audio/` albo wpisz inne ścieżki. Efekty mają te same nazwy co zdarzenia, np. `prezent.m4a`.

Po każdej zmianie uruchom:

```bash
npm run build
```

To odświeża listę plików trybu offline. Bez tego telefon może pokazywać starą wersję.

## Publikacja (GitHub Pages lub dowolny hosting)

Gra to zwykłe pliki statyczne w `public/`. Na GitHubie: wypchnij projekt na gałąź `main`, a w **Settings → Pages** ustaw **Source: GitHub Actions**. Resztę zrobi `.github/workflows/pages.yml`. Na innym hostingu wystarczy wgrać zawartość `public/`.

> Zdjęcia i teksty na publicznej stronie zobaczy każdy, kto zna adres. `noindex` tylko prosi wyszukiwarki, żeby jej nie pokazywały.

**Na iPhonie:** otwórz adres w Safari → Udostępnij → Do ekranu początkowego. Poczekaj chwilę przy pierwszym uruchomieniu, a potem gra działa bez internetu.

## Testy

```bash
npm install
```

```bash
npm test
```

`tests/mapa.mjs` sprawdza, czy wszędzie da się dojść. `tests/pwa.mjs` testuje offline, dotyk, zapis i płynność. `tests/przejscie.mjs` przechodzi całą grę w układzie komputera oraz telefonu w pionie i poziomie. Potrzebny jest Google Chrome.

## Budowa

| Miejsce | Co tam jest |
| --- | --- |
| `public/src/story.js` | zadania, dialogi, postacie |
| `public/src/world.js` | mapa, kolizje, światło, cząsteczki |
| `public/src/scenes.js` | ekran tytułowy, finał, zdjęcia |
| `public/src/hud.js` | dialogi, licznik, pauza |
| `tools/art/` | skrypty rysujące całą grafikę |
| `tools/audio.py` | generator muzyki i efektów |
| `docs/wiktoria-spritesheet.png` | arkusz animacji Wiktorii |

Grafikę i dźwięk można wygenerować ponownie (Python 3, `numpy pillow scipy` w `tools/.venv`): `tools/.venv/bin/python tools/art/build.py`.

**Capacitor:** ustaw `webDir: 'public'`. Ścieżki są względne, a Service Worker sam wyłącza się w aplikacji natywnej.

## Prawa

Grafika, muzyka i efekty powstały na potrzeby tej gry. W finale brzmi własna aranżacja „Cichej nocy” (F. X. Gruber, 1818, domena publiczna). Duży font: Jersey 15, licencja OFL (`public/assets/OFL-Jersey15.txt`).
