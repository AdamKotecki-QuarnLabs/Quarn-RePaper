# S09u · Budżet adaptacyjny przed oceną Terra
18.12.2026 · v0.10.25 · [protokół](protocol.md) · [miary](metrics.csv) · [decyzje](decisions.csv).

12 nowych wierszy kotwic (po trzy na czterech znanych obrazach), bez wierszy kotwic S09s, 20 anonimowych kandydatów na kosz. Sześć kompletnych, sześć z jednym brakującym elementem (po dwa na pozycjach 1, 2 i 3). Wspólny start 12/20 propozycji, dwa kolejne kroki po 12 dla każdej strategii, czyli 36 na korzeń i 432 na ramię. 108 ślepych paneli Terra (12 wspólnych + 4 × 24), 1296 zaprezentowanych układów licząc wspólny start tylko raz. Równa liczba propozycji, nie czas ani tokeny. Znany kierunek i kotwica, cięcie cyfrowe prostokątne.

| Przydział | Top3 po kroku 1 /6 | Top3 po kroku 2 /6 | Prawidłowy układ zaproponowany w kroku 3 /6 | Top1 końcowy /6 | Top3 końcowy /6 | Błędne akceptacje na brakujących /6 |
|---|---:|---:|---:|---:|---:|---:|
| 4+4+4 | 5 | 4 | 2 | 2 | 2 | 0 |
| 6+4+2 | 5 | 4 | 2 | 2 | 2 | 3 |
| 8+3+1 | 5 | 5 | 4 | 3 | 4 | 1 |
| Dynamiczny | 5 | 5 | 4 | 4 | 4 | 1 |

Top1 końcowy na kompletnych: równy i umiarkowany korzenie 6,7; silny 6,7,12 (prawdziwy 1 w top3); dynamiczny 1,6,9,12. Dynamiczny nie dominuje we wszystkich przypadkach: traci korzeń 7 odzyskiwany przez pozostałe strategie, ale odzyskuje 1 i 9 względem równego. Na kompletnych końcowe poprawne akceptacje 2/2/3/4, błędne 0/2/2/0; na brakujących odmowy 6/3/5/5. Wspólny start (wszystkie kosze): prawdziwy pierwszy fragment dostępny 10/12, zaproponowany 10/10, zachowany 8/10, pierwszy 7/10, 2 błędne akceptacje w dwóch brakach pierwszego fragmentu. 
W kroku 2 na kompletnych wszystkie zaoferowane prawdziwe prefiksy były top1 we wszystkich strategiach (4/4,4/4,5/5,5/5). W kroku 3 prawidłowe układy zaproponowane 2/2/4/4, zachowane wszystkie; silny raz sklasyfikował prawidłowy na dalszym miejscu. Na pozostałych błędy wiążą się z brakiem prawidłowego układu w propozycjach, nie tylko oceną Terra. Pierwszy krok stracił jeden kompletny korzeń 4 mimo obecności prawdziwej opcji. Brak cofania.
Dynamiczny przydział średnio 6,00/2,92/3,08 na krok 2 i 6,00/1,92/4,08 na krok 3; 10+1+1 w kolejności gałęzi w 4 i 6 korzeniach; 1+1+10 w 2 i 3. Zatem nie jest to prosta preferencja pierwszego układu. Zabezpieczona co najmniej jedna propozycja na gałąź, koszt lokalny + 0,015 razy (ranga-1), bez strojenia po wynikach. 

**Decyzja:** dynamiczna alokacja jest najlepszym kandydatem do następnego testu (4/6 pełnych top1 vs 2/6 przy równym budżecie), ale nie promujemy silnika: 6 kompletnych korzeni, znane strony, różne wywołania tego samego modelu, brak fizycznego cięcia i niepełna skuteczność odrzucania niekompletnych. Wynik nie dowodzi przewagi na populacji dokumentów. S09i pozostaje championem.

**S09v:** poprawić pokrycie propozycji, a nie tylko alokację. Zamrozić porównanie rankingu kreski vs wielocechowy ranking (szersze lokalne okno, zgodność wysokości linii, tekst OCR jako sygnał pomocniczy) oraz mieszanie z dynamicznym przydziałem 12 propozycji. Wykorzystać nowe strony nieużywane w S09q–u; odrębnie analizować, co generator odrzuca, co sędzia odrzuca i brakujące części. S10 fizyczna nadal priorytetem.

Audyt dryfu: zakres zachowany, wyłącznie oryginalne piksele. Dwa nowe testy, regresja 362 poprawne, 3 błędy importu bez PyTorch. 388 zgodnych sum SHA-256 po powtórzeniu z zamrożonymi ocenami.
 
## Reprodukcja
```sh
sha256sum -c docs/S09u/pre.sha256
python budget_s09u.py generate tmp09u --pack /ścieżka/RePaper_S01c_paski.zip --extra /ścieżka/do/2col_i_eurotext --previous /ścieżka/do/S09s/pomiary
python budget_s09u.py prepare tmp09u --arm start
# Po wygenerowaniu każdego panelu: skopiować zamrożone judgments z pakietu.
# Kolejność: start, equal2, moderate2, strong2, dynamic2, equal3, moderate3, strong3, dynamic3.
python budget_s09u.py eval tmp09u --docs docs/S09u
python -m unittest test_s09u
```
