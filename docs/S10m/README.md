# S10m — rekombinacja odmiennych hipotez
18.12.2026 · v0.10.41. Dwie nowe podobne angielskie strony C (64 ścinki, 8 braków, seed 20261228). A/B zawierają teksty z S10l z nową symulacją i są tylko elementem technicznego przebiegu generatora; nie są pomiarem S10m.
## Protokół
Generator S10c/S10i, retencja S10l bez zmian. Ramię kontrolne: 12 układów S10l (62), z nich 3 (64), świeży agent (73). Challenger: rodzic plus trzy hipotezy S10l jako ziarna. Każda uporządkowana para ziaren: wyrównanie etykiet stron wg zgodności pozycji, cykle permutacji z dopasowaniem luk; dokładne podzbiory nietrywialne przy <=8 cyklach, w pozostałych przypadkach wiązka 64 wg geometrii. Dodatkowo bloki dawcy: wiersz, para przyległych wierszy, kolumna, ćwiartki na każdej stronie. Przeszczep przez zamiany nieutrwalonych pól; odrzucenie wyniku, gdy liczność fragmentów strony zmienia się względem biorcy. Zachowanie identyfikatorów i liczby luk. Deduplikacja przy zamiennej numeracji stron. Do shortlisty 12: chroniony rodzic i trzy pierwotne hipotezy (unikalne), następnie najwyższa jakość bez utraty probabilistycznych blokad rodzica, najkorzystniejsza geometria, reszta z jakością .4 geo +.2 granice +.25 kontekst +.15 leksyka (rangi w koszu); .7 jakości +.3 minimalnej odległości do wybranych (0.6 pozycje, 0.4 przypisanie stron), minus .10 za max 5 utraconych blokad (skalowane). Zatem ochrona rodzica oznacza jego dostępność, nie gwarancję, że wynik agenta zachowa wszystkie blokady. Top3 identyczna reguła S10l (72), agent (74). Obie listy 12, po 3 do rankingu; OCR powtarzanych obrazów cache. Challenger ma dodatkowy generator, nie jest to porównanie równego czasu CPU ani pełnego kosztu od wejścia. Osobni świeży agenci oceniają tylko obrazy, układy zamrożone przed otwarciem klucza. Model nie jest konkretnym Terra. Brak automatycznej akceptacji całej strony.

## Wynik C
| etap | liczba | max par/97 | max pozycji/64 | max przypisań stron/64 |
|---|---:|---:|---:|---:|
| Początkowa wiązka | 3 | 38 | 2 | 44 |
| S10l lista | 12 | 45 | 15 | 44 |
| S10l top3 | 3 | 45 | 1 | 36 |
| Rekombinacja pełny kosz | 647 | 45 | 3 | 46 |
| Rekombinacja lista | 12 | 45 | 1 | 44 |
| Rekombinacja top3 | 3 | 45 | 1 | 36 |

Maksima względem klucza (oracle) osobne; mogą pochodzić z różnych układów. 647 = 4 ziarna, 319 cykli, 324 przeszczepy (po deduplikacji, tag pierwszego pochodzenia); przeszczepy osiągają oracle 45 par, 3 pozycji i 46 przypisań; cykle 45, 1, 44; ziarna 45, 1, 44. Dwa układy w pełnym koszu jednocześnie osiągają lub przekraczają wszystkie maksima top3 S10l (45 par, 1 pozycja, 36 przypisań); nie dowodzi to, że jeden jest lepszy od rodzica we wszystkich kryteriach. 12 OCR na ramię, challenger 8 nowych i 4 z cache, 12 probabilistycznych blokad rodzica dostępnych dla preferencji (nie gwarantowana fizyczna poprawność).

| wybór | pary/97 | pozycje/64 | przypisania stron/64 |
|---|---:|---:|---:|
| Rodzic | 38 | 0 | 44 |
| S10l top1 automatyczny | 42 | 1 | 32 |
| S10m top1 automatyczny | 42 | 1 | 32 |
| S10l + agent | 42 | 1 | 32 |
| S10m + agent | 43 | 0 | 36 |

Oba rankingi U>V>W, niezależne losowe etykiety, różne układy/dwaj agenci. Kontrola wyższa pewność niż challenger; żaden układ niekompletny. Główna strata jest przed rekombinacją: 15→1 pozycji S10l przy redukcji listy 12 do 3. Rekombinacja ograniczona do tej trójki i rodzica nie odzyskuje hipotezy o dobrym położeniu; nawet 647 układów osiąga tylko 3 pozycje. 46 przypisań w pełnym koszu sugeruje poprawę separacji, lecz nie zachowaną w top3. Pojedyncza cyfrowa próba C i różni agenci, brak potwierdzenia na fizycznych ścinkach. 13/13 testów celowanych; 419 odkrytych, 416 zaliczonych, 3 importy torch niedostępne.

## Decyzja
Bez promocji, S09i referencja, S10d czeka na skany. S10n: nie redukować źródeł rekombinacji do top3; porównać dopasowany budżet przeszukania z dodatkową ochroną hipotez o różnych przesunięciach, granicach i przypisaniach stron z listy 12, z zamrożonymi regułami bez klucza. Testować również alternatywną selekcję na etapie listy→top3; osobno mierzyć strata oracle i końcowy wybór. Cel i architektura bez zmian.
