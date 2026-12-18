# S10k — wielokryterialna retencja hipotez
18.12.2026 · v0.10.39. Nowy cyfrowy kosz (seed 20261226), cztery strony, 132 fragmenty: A pełna 6×6, B cztery braki, C dwie podobne strony po cztery braki. S10d nadal oczekuje na rzeczywiste skany.

## Protokół
S10c 12 startów i dwie rundy po 12 dzieci po 40 000 prób; rodzic top1 wiązki 3. S10i dostarcza pięć propozycji; A/B operator wierszy i kolumn, C warm geometry i warm chain. Wspólny generowany kosz zawiera cykliczne przesunięcia plansz A/B (36 na układ), C iloczyn oryginalnego przesunięcia oraz trzech najlepszych wg geometrii i trzech wg marginesów na każdej stronie. Deduplikacja, strony C traktowane jako nieuporządkowany zestaw. Dla każdej grupy: rodzic plus do 4 najlepszych wg geometrii, 4 wg .55 geometrii + .45 granic strony, 3 wg granic strony (niepowtarzające się, limit 12). Wyniki przeliczane na rangi w danej puli, bez strojenia po kluczu. Granice: mediany odległości do pierwszego i ostatniego piksela atramentu na wiersz oraz pierwszego/ostatniego wiersza atramentu; ignorujemy 3 px i niemal czarne piksele maski. Otwory neutralne. OCR Tesseract (domyślny angielski, PSM 6), suma rozpoznanych znaków alfanumerycznych ważona ufnością słowa; białe luki. Jest to wskaźnik czytelności, nie pełna semantyka lub pomiar poprawności następstwa zdań, zwłaszcza dla polskich stron.
Ramiona z identycznym koszem 12: 52 top3 geometryczne; 53 trzy różne warianty, kolejno maksimum geometrii, maksimum .55 geometrii + .45 granic oraz maksimum .4 geometrii + .25 granic + .35 OCR. Osobne niezależne losowe etykiety U/V/W; świeży agent rankuje wszystkie trzy warianty w każdym ramieniu na podstawie obrazów (C obie strony łącznie). 54 i 55 to rankingi agentów; nie są konkretnym modelem Terra. Izolacja proceduralna, nie systemowa. Klucz poza repo, otwarty dla pomiaru po zamrożeniu układów i obu decyzji. Żadna pełna rekonstrukcja nie jest automatycznie akceptowana.

## Wynik
| metoda | A pary/60 | A poz./36 | B pary/47 | B poz./32 | C pary/95 | C poz./64 | razem pary/202 | razem poz./132 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Rodzic | 47 | 0 | 38 | 21 | 40 | 4 | 125 | 25 |
| Top1 geometryczny (wspólny dla obu ramion) | 52 | 0 | 38 | 21 | 48 | 1 | 138 | 22 |
| Geometria + agent (54) | 52 | 0 | 38 | 21 | 48 | 1 | 138 | 22 |
| Wielokryterialny + agent (55) | 54 | 32 | 38 | 24 | 48 | 1 | 140 | 57 |

C poprawne przypisania stron 50→54/64 w obu ramionach, ale pozycje spadły 4→1. A zachowuje poprawniejszą hipotezę o położeniu i agent ją wybiera. B +3 pozycje bez dodatkowych styków. Obaj agenci C wybrali tę samą geometrię i wskazują duże przerwy w ciągłości. Różne osoby oceniają ramiona, zatem porównanie końcowych wyborów obejmuje różnicę agentów; różnica pokrycia top3 jest od nich niezależna.

### Generacja a retencja
Maksima względem klucza (oracle), osobno dla styków i pozycji, mogą pochodzić z różnych układów. To nie wynik osiągalny bez klucza.
| kosz | A liczba | B liczba | C liczba | suma max par | suma max pozycji |
|---|---:|---:|---:|---:|---:|
| Początkowa wiązka | 3 | 3 | 3 | 135 | 30 |
| Pełny generowany | 180 | 144 | 228 | 146 | 75 |
| Wspólna lista | 12 | 12 | 12 | 146 | 63 |
| Top3 geometria | 3 | 3 | 3 | 143 | 26 |
| Top3 wielokryterialny | 3 | 3 | 3 | 146 | 59 |

Dla C pełny kosz ma 17 dokładnych pozycji vs 5 na liście 12 i odpowiednio 3 i 1 w top3. To strata jeszcze przed oceną semantyczną. Eksploracyjnie wskaźniki rankingu na liście 12 są niestabilne (np. korelacja rang OCR z dokładnymi pozycjami A +.316, B -.314, C +.043); nie są skalibrowane. Pełne wyniki w metrics.json, wybory oddzielnie. Jedna syntetyczna próba, 3 grupy, bez statystyki potwierdzającej.
24/24 celowanych testów, 411 odkrytych, 408 zaliczonych, 3 importy torch niedostępne. 

## Decyzja i audyt zakresu
S09i pozostaje punktem odniesienia; bez promocji. Cel i architektura bez zmian, brak fizycznej walidacji. S10l — na świeżym koszu zachować osobną hipotezę dla odmiennych przesunięć i przypisań stron C jeszcze przed ograniczeniem listy 12; oceniać lokalną ciągłość między wierszami i wspólną treść obu stron (nie tylko pewność OCR), porównanie przy identycznym budżecie i odrębny pomiar oracle na etapach generacji/retencji. S10d nadal wymaga prawdziwych ścinków.
