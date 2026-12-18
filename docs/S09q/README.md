# S09q · Czy kontekst słów rozstrzyga?
18.12.2026 · v0.10.21 · [protokół](protocol.md) · [miary](metrics.csv) · [decyzje](decisions.csv).

Pełny klucz pochodzenia prostokątnych wycinków dwóch stron, D2 angielska (skan) i Ranca niemiecka (obraz referencyjny), używanych wcześniej w S01c, ale innych niż DARPA. 152 i 153 kwalifikujące się cięcia. 16 głównych par (8 na źródło), unikalne wiersze po obu stronach w obrębie głównego zbioru; nie dobierano według ocen Terra. W obu opcjach taki sam obrys, brak ciemnego atramentu w wąskim pasie styku (próg 140). Negatywy pochodzą z innego wiersza tej samej strony. Dwie ślepe oceny GPT-6.1 Terra, 24 panele na ramię. Geometria jest identyczna z definicji, więc nie ma informatywnego wyboru geometrycznego.

| Ramię | Trafne | Błędne | Odmowy | Identyczne T | Spójne po zmianie A/B |
|---|---:|---:|---:|---:|---:|
| Pełny kontekst | 16 | 0 | 0 | 4/4 | 4/4 |
| Wąski pas | 0 | 0 | 16 | 4/4 | 4/4 |

Pełne: D2 8/8, Ranca 8/8, 16/16 uzasadnień tekstowych, kontrola zamiany także poprawna 4/4. Losowe wymuszenie A/B daje średnio 8/16. Stały wybór B dawałby 10/16. Wąski pas jest w praktyce pozbawiony czytelnych kresek; odmowa jest właściwa, nie oznacza 16 błędów. Test dwumianowy warunkowo względem niezależnego losowania A/B: p=0,0000153; nie podstawiać za walidację na populacji dokumentów. Tylko dwie strony.
  
**Decyzja: pozytywna kontrola mechanizmu kontekstu, bez promocji silnika (champion S09i).** Pierwszy jednoznaczny wynik w kontrolowanym cyfrowym zadaniu znanego klucza. Test nie izoluje czystej semantyki od gramatyki, pisowni i innych cech pełnego okna. Nie sprawdza kreski na przeciętej literze ani wyszukiwania bez klucza, prawdziwego obrysu, obrotów, ubytków, wielu stron i dużej puli. Materiał wcześniej wykorzystany w projekcie. Nie przypisujemy 100% rekonstrukcji.
  
**S09r:** rozszerzyć na co najmniej trzy niezależne strony, cyfrowe cięcia przez wyraz i spacje; kontrola z zachowanymi prawdziwymi lokalnymi kreskami (szerszy pas, dopasowana faza i geometria), pełny kontekst oraz tekst-only z OCR; pula co najmniej pięciu kandydatów zawierająca prawdziwego sąsiada i osobna próba bez niego. Następnie integracja top3 i cofania tylko po wykazaniu przewagi nad rankingiem geometrycznym. S10 fizyczna próba pozostaje priorytetem.

Audyt dryfu: zakres rekonstrukcji zachowany, wyłącznie oryginalne piksele. Nie generujemy treści. Symulator służy wyłącznie pomiarowi. 2 nowe testy, regresja 352 poprawne, 3 błędy importu bez PyTorch.

## Reprodukcja
```sh
sha256sum -c docs/S09q/pre.sha256
python context_s09q.py /ścieżka/RePaper_S01c_paski.zip tmp09q
(cd tmp09q; sha256sum -c ../docs/S09q/panels.sha256)
# Oceny z pakietu pomiarów umieścić w tmp09q.
(cd tmp09q; sha256sum -c ../docs/S09q/frozen.sha256)
python eval_s09q.py tmp09q docs/S09q
python -m unittest test_s09q
```
