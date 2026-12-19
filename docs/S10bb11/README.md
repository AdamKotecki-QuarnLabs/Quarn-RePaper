# S10bb11 — pierwszy rozłączny transfer pomocniczy
19.12.2026 · v0.10.92 · trzy osobne domeny, bez promocji.

## Protokół
[protocol.json](protocol.json) zapisany przed pierwszym obliczeniem. 320 fizycznych ścinków PairingNet, 119 fragmentów 45 rzeczywistych grup Dunhuang (tylko badanie niekomercyjne), dwa zestawy CUMCM 209+209 rastrów z S10bb10. Dane z prawami niejasnymi nie są redystrybuowane. Przygotowanie: anonimowe losowe ID (stałe ziarna), osobne NPZ bez klucza i JSON w katalogu prywatnym. Predyktor otrzymał wyłącznie NPZ; nie czytał JSON ani obrazów źródłowych stron. Klucze (w tym przygotowanie) nie były formalnie izolowane OS od tego samego operatora, więc jest to kontrola rozdzielenia wejść, nie niezależny ślepy audyt. Zamrożono skróty kodu, wejść i protokołu, zapisano predykcje i skróty przed oceną. Powtórzenie czterech predykcji dało identyczne bajty. Nie jest to pomiar zamrożonego silnika P5: trzy jawne punkty odniesienia do transferu. Nie dostrajano, nie wybierano metody po danych do produkcji.

Miary: Top-k oczekiwana liczba trafień znanych par w k pierwszych pozycjach, równomiernie rozstrzygając remisy (możliwe ułamki). MRR — średnia odwrotność pozycji z uwzględnieniem remisów. Nieoznaczone pary PairingNet pozostają nieznane, nie są prawdziwymi negatywami. Dunhuang sprawdza **wspólny dokument**, nie styki. Makro: średnia po zapytaniach (każde ID równa waga, recall partnerów), różna od mikro na parach. CUMCM: strona i pion znane, 11×19, brak mieszania wielu stron lub obrotów. Indeksowane pary prawe i dolne liczone raz.

## A — PairingNet
404 skierowane pozytywy, 310 ID z przynajmniej jednym oznaczonym partnerem, dla każdego kandydaci 319. Kształt: 32 okna konturu po 96 px długości, 13 próbek, normalizacja względem cięciwy i porównanie odwróconych przebiegów, minimalna odległość. Wygląd: histogram LAB 3×16, maska wypełniona konturem. Suma rang wierszami.

| Metoda | Top1 | Top3 | Top5 | Top20 | MRR |
|---|---:|---:|---:|---:|---:|
| Losowy oczekiwany (319 kandydatów) | 1.27 | 3.80 | 6.33 | 25.33 | — |
| Kształt | 1 | 4 | 6 | 41 | .0218 |
| Wygląd | 52 | 124 | 153 | 267 | .2577 |
| Suma rang | 19 | 42 | 54.5 | 122.5 | .1058 |

Top5 wyglądu 37.9%, kształt 1.5%, fuzja 13.5%, losowo 1.57%. Przewaga wyglądu nad prostą geometrią; nie dowodzi przewagi nad istniejącym PairingNet ani skuteczności rejestracji styku. Duży wpływ podobieństwa tej samej barwy i dokumentu. 202 pary z autorskiego klucza, 120 komponentów, brak page IDs / pełnego grafu; nie szacujemy precyzji. Nie wprowadzamy fuzji do modelu.

## B — Dunhuang
246 skierowanych relacji wspólnej grupy, 119 zapytań, 118 kandydatów. Referencje ekspertów wyłączone z predykcji. Wygląd LAB i gradienty (histogram orientacji i rozkład amplitudy). JPEG w całości, PNG maska alpha; tło może dostarczać sygnału niepożądanego. Normalizacja przez skalowanie do maks. 512 px w przygotowaniu.

| Metoda | Top1 | Top3 | Top5 | Top20 | MRR | Makro Recall@5 |
|---|---:|---:|---:|---:|---:|---:|
| Losowy oczekiwany | 2.08 | 6.25 | 10.42 | 41.69 | — | 4.24% |
| Wygląd | 16 | 45 | 59 | 104.5 | .1587 | 28.25% |
| Tekstura | 21 | 38 | 46 | 111 | .1584 | 24.26% |
| Suma rang | 30 | 50 | 67 | 116 | .2019 | 33.85% |

Fuzja daje najlepszy opisowy wynik tej próby: MRR .2019, makro 33.85%. Nie uogólniamy na polskie współczesne dokumenty. Brak etykiet położeń i ograniczenie CC BY-NC-SA: tylko badanie niekomercyjne, bez użycia do treningu produktu.

## C — CUMCM 3/4 (nowe zestawy)
Zachowano koszt S07 L1 brzegu, podzielony przez długość i 255. Osobno 198 prawych i 190 dolnych styków na stronę. 12 zachłannych startów z losowym ziarnem, wybór na podstawie sumy błędów krawędzi, trzy konkurencyjne kandydatury, 6000 prób zamiany dwóch pozycji w każdej, tylko ścisła poprawa kosztu. Nie stosowano semantyki/OCR, nie ma promocji. Lokalna lista kierunkowa:

| Strona | Prawo Top1/198 | Prawo Top3/198 | Dół Top1/190 | Dół Top3/190 |
|---|---:|---:|---:|---:|
| 3 | 165.31 | 171.94 | 79.81 | 87.44 |
| 4 | 157.20 | 168.73 | 45.83 | 61.49 |

Globalne wyniki z 388 możliwych styków:

| Strona | Pierwszy najlepszy wg kosztu | Wspólna pula top3 (suma unikalnych prawidłowych styków, nie jeden layout) | Po 6000 prób, najlepszy wg kosztu | Pula top3 po udoskonaleniu | Pozycje dokładne w końcowym top1 /209 |
|---|---:|---:|---:|---:|---:|
| 3 | 171 | 252 | 169 | 252 | 0 |
| 4 | 139 | 212 | 137 | 210 | 2 |

Optymalizacja kosztu: 35.210→33.397 na 3; 31.825→30.285 na 4, liczba poprawnych styków **spadła** o 2 na każdej stronie. Koszt prawidłowego klucza (wyłącznie po zapisaniu predykcji): 20.470 i 21.441; więc wyszukiwanie utkwiło daleko od prawidłowego rozwiązania, ale poprawa samego celu lokalnego nie gwarantuje prawidłowości. 252/388 i 210/388 to potencjał trzech hipotez, nie wynik gotowego algorytmu; nie wolno łączyć automatycznie ich styków, mogą być sprzeczne. Klucze dwóch źródeł uczestników zgodne, fizyczność niepotwierdzona. Brak rzeczywistej kompletnej rekonstrukcji.

## Werdykt i S10bb12
Nie zmieniamy modelu. Najpierw porównać obiektywną rolę komponentów geometrii vs wyglądu na oddzielnych grupach; w CUMCM przejść od pojedynczych zamian do przesuwania spójnych grup i hipotez całych wierszy, bez strojenia parametrów na ujawnionym kluczu. Top3 zachować jako konkurencyjne układy, ocena kontekstu tekstowego i kontrola geometrii osobno, test na przyszłym rozłącznym materiale. W PairingNet sprawdzić pozyskane korespondencje do niezależnego audytu transformacji, nie użyć ich jako wejścia predyktora. Brak nowych fizycznych par spełniających S10d, P5 bez predykcji i zmian.

## Reprodukcja i testy
Skrypty prepare_s10bb11.py, pairing_static_s10bb11.py, transfer_s10bb11.py, evaluate_s10bb11.py. Prepare potrzebuje oryginalnych plików S10bb10, rozpakowanego CUMCM z manifestem, prywatnego klucza i inventory. Przykład: python prepare_s10bb11.py BB10 EXTRACTED_ROOT BB11, następnie python transfer_s10bb11.py pairing BB11/input/pairing.npz BB11/pred/pairing.npz. Dla pozostałych rodzajów dunhuang i cumcm. Po zamrożeniu skrótów: python evaluate_s10bb11.py pairing BB11/pred/pairing.npz BB11/private/pairing.json result.json. Analogicznie pozostałe. Nie włączać kluczy do katalogu predykcji. Pełne wyniki JSON i skróty w tym katalogu. 6 nowych testów, 710/710 regresji; zamrożone SHA modelu, runnera i protokołu P5 bez zmian. Brak zmian modelu produkcyjnego i zakresu.
