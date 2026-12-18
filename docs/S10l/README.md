# S10l — ochrona alternatyw dwóch wymieszanych stron
18.12.2026 · v0.10.40. Nowy cyfrowy kosz (seed 20261227), cztery strony, 132 fragmenty, jak S10k; główny pomiar wyłącznie C (64 ścinki dwóch podobnych tekstów angielskich, po cztery braki na stronę). A/B przeszły generator S10c/S10i, ale nie są przedmiotem porównania selekcji S10l.
## Protokół
S10c (12 startów i dwie rundy po 12 dzieci po 40 000 prób), S10i i pełny kosz przesunięć S10k identyczne dla obu ramion. Kontrola S10k: wspólny ranking geometrii/granic, limit 12 (rodzic + 4 geo + 4 mieszane + 3 granice); OCR pełnych plansz; top3 wielokryterialny wg S10k (arm 61/63). Challenger S10l (arm 62/64): wspólny pełny kosz, rodzic, 2 najlepsze geometrie, 1 granice, 1 kontekst wierszy, 1 leksyka (unikalne); pozostałe miejsca do 12 w kolejności .5 jakości + .5 odległości od najbliższego już zachowanego kandydata. Jakość .4 geo + .2 granice + .25 kontekst + .15 leksyka, wartości rangowane. Odległość .6 Hamming pozycji + .4 różnica przypisania stron, niezależne minimum przy zamianie etykiet stron; pomijamy wspólne luki. Proksy kontekstu: zgodność fazy linii w sąsiednich wycinkach poziomych oraz regularność odstępów między pikami atramentu w projekcji wierszy strony. Leksyka: TF-IDF trigramów znakowych z OCR fragmentów (słowa ≥4 znaki; min. 2 fragmenty), średnia podobieństwa w obrębie strony minus między stronami. Nie jest to dowód semantycznego następstwa zdań, tym bardziej przy podobnych tematach. Top3 challengera: max geometrii, distinct max .30 geo+.20 granice+.20 OCR+.20 kontekst+.10 leksyka, ostatni z premią odległości .55 jakości+.45 odległości. Każde ramię maks. 12 wywołań OCR układów, po 3 do rankingu agenta, wspólne wyniki cache; dodatkowe obliczenia wskaźników w challengerze nie są pomiarem równego czasu. Dwaj świeży agenci, osobne losowe etykiety, bez klucza (izolacja proceduralna, nie systemowa); klucz otwierany w ewaluacji po zamrożeniu decyzji. Nie wykorzystano konkretnego modelu Terra. Żadna pełna rekonstrukcja nie jest automatycznie akceptowana.

## Wynik C
| etap | liczba | maksimum par/94 | maksimum pozycji/64 | maksimum przypisań stron/64 |
|---|---:|---:|---:|---:|
| Początkowa wiązka | 3 | 52 | 2 | 42 |
| Pełny kosz | 227 | 56 | 27 | 42 |
| S10k lista | 12 | 55 | 27 | 42 |
| S10l lista | 12 | 55 | 27 | 42 |
| S10k top3 | 3 | 54 | 2 | 42 |
| S10l top3 | 3 | 54 | 27 | 42 |

Maksima względem klucza (oracle) osobne, mogą pochodzić z różnych układów, nie są osiągalnym wynikiem selekcji bez klucza. 12 OCR na ramię, 19 unikalnych układów łącznie dzięki cache.

| wybór | pary/94 | pozycje/64 | przypisania stron/64 |
|---|---:|---:|---:|
| Rodzic | 52 | 2 | 42 |
| S10k top1 automatyczny | 54 | 2 | 42 |
| S10l top1 automatyczny | 54 | 2 | 42 |
| Agent S10k (V) | 54 | 2 | 42 |
| Agent S10l (V) | 45 | 27 | 36 |

Kontrola agent V>U>W, challenger V>W>U, oba pośrednia pewność wyboru, oba oceniły, że żaden dokument nie jest kompletny. Poprawiona retencja wyraźnie zachowała inny typ rozwiązania, ale wybór semantyczny pogorszył styki i przypisania stron. Nie dowodzi to poprawy całego systemu. Różni agenci, próba pojedyncza, brak fizycznego testu i kalibracji proksów. Zmiana shortlisty i top3 łącznie, nie izoluje wpływu każdego z nich; tutaj najlepsza pozycja była w obu shortlistach i dopiero kontrola top3 ją straciła.

## Decyzja
Bez promocji. S09i pozostaje punktem odniesienia, S10d czeka na prawdziwe skany. S10m: sprawdzić rekombinację dobrych fragmentów dwóch hipotez (wysokie styki vs wysokie prawdopodobieństwo położenia), z zachowaniem identyfikatorów i alternatywy rodzica; porównać dopasowany budżet do samodzielnych hipotez, osobno mierzyć poprawne przypisania stron, styki, pozycje. Nie akceptować automatycznie całej strony. Cel i zakres niezmienione. Testy 8/8 celowanych, 415 odkrytych, 412 zaliczonych, 3 importy torch niedostępne.
