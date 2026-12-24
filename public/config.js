// ─────────────────────────────────────────────────────────────
//  TWOJE USTAWIENIA – ten plik możesz śmiało edytować.
//  Po zmianach uruchom w folderze projektu:  npm run build
// ─────────────────────────────────────────────────────────────
export default {
  // Napis w scenie finałowej. Znak | oznacza podział na linie.
  wiadomosc: 'Wesołych Świąt,|Wiktoria!',

  // Mniejszy dopisek pod spodem (może być pusty: '')
  podpis: 'Michał',

  // Kartka w czerwonej skrzynce pocztowej obok domku Wiktorii.
  kartka: [
    'Wiktorio, jeśli to czytasz, śnieg już pewnie skrzypi pod butami.',
    'To miasteczko powstało specjalnie dla Ciebie. Nie spiesz się i zajrzyj w każdy zaułek!',
  ],

  // Zdjęcia pokazywane po napisie końcowym. Wrzuć pliki do public/zdjecia/
  // i dopisz je tutaj, np.:
  //   { plik: 'zdjecia/plaza.jpg', opis: 'Zachód słońca nad morzem' },
  zdjecia: [],

  // Dźwięk. Podmień plik w public/assets/audio/ albo wpisz tu inną ścieżkę
  // (mp3, m4a, ogg, wav). '' lub null = cisza.
  muzyka: {
    tytul: 'assets/audio/muzyka-tytul.m4a',
    miasteczko: 'assets/audio/muzyka-miasteczko.m4a',
    las: 'assets/audio/muzyka-las.m4a',
    final: 'assets/audio/muzyka-final.m4a',
  },
};
