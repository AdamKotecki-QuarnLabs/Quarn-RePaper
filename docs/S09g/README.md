# S09g • Położenie a zgodność druku

17 grudnia 2026 · v0.10.11 · [Plan główny](protocol.md) · [UnShredder i pochodzenie danych](../S09f/sources.md)

## Wynik

W [S09f](../S09f/README.md) liczyliśmy zgodność numeru, boku i zwrotu. Wszystkie trzy trafienia miały przesunięcie błędne o 30 albo 62 px, czyli około jednego lub dwóch wierszy tekstu. Po dodaniu kryterium pionu ±3 px wynik wyjściowy to 0/36. Po wyrównaniu wierszy i zastosowaniu sieci S09b ten sam test daje 18/36. Poprawa dotyczy jednej drukowanej strony pociętej na paski. Na ścinkach krzyżowych DARPA dotychczasowe S09e nadal wygrywa z przeniesioną siecią.

## Bez wzorca i orientacji · UnShredder

Używamy 30 pasków z maskami z obrazu p01_Shreds.png, pionową osią, losowymi zwrotami i permutacją S09f. Każdy pasek porównujemy z 29 innymi w obu zwrotach. Wspólna lista ma pięć różnych numerów, pokrywa oba boki. Wzorzec p01.png nie wchodzi do rankingu. Zachowano wszystkie 18 par oszacowanych wcześniej z wnętrz pasków po uwzględnieniu skali i skosu. W parach występują 22 różne paski spośród 23 z wiarygodną lokalizacją. Nie znamy wszystkich styków. Oba kierunki jednego styku są zależne.

| Ustalenie pionu | Wybór sąsiada | Pion ±3 px | W piątce | W piątce i pion ±3 px | Pierwsze miejsce |
|---|---|---:|---:|---:|---:|
| Brzeg S09f | Podobieństwo śladów | 8 | 3 | 0 | 1 |
| Brzeg S09f | Sieć S09b, dodatkowa kontrola | 8 | 5 | 4 | 1 |
| Wiersze tekstu | Podobieństwo śladów | 36 | 0 | 0 | 0 |
| Wiersze tekstu | Pas bliższy brzegu | 36 | 1 | 1 | 0 |
| Wiersze tekstu | Sieć S09b | 36 | 18 | 18 | 7 |

Wariant podstawowy odtworzył listy S09f co do bajtu. Dla każdej właściwej pary mierzymy pion nawet wtedy, gdy wypada poza piątkę. W S09f spośród 33 pominiętych kierunków 25 miało błędne wyrównanie, 8 poprawne. Sama poprawa pionu nie wystarcza do wyboru sąsiada. W końcowym wariancie mediana bezwzględnego błędu spadła z 31,25 do 0,25 px względem szacunkowego klucza. Te liczby nie oznaczają dokładności fizycznej poniżej piksela. 32/36 mieści się w tolerancji 1 px, 36/36 w 3 px. Wśród 18 trafień 16 spełnia także warunek 1 px.

Znaleziono przynajmniej jednego sąsiada dla 16 z 22 pasków z ocenianym stykiem. Trafienia dotyczą 12 z 18 par, w tym 6 w obie strony. Przy pięciu kandydatach na każdy bok (do dziesięciu na pasek) wynik to 25/36. Przykład 19 i 24 daje 0,5 px błędu zamiast 31,5. Numer 24 wskazuje 19 na pierwszym miejscu. W odwrotną stronę 24 jest czwarty na swoim boku i wypada z piątki. Paski 26 i 14 zostały poprawnie wyrównane, ale nie są w piątce.

[Wyniki](metrics.csv) · [Każdy kierunek](pairs.csv) · [Zyski i straty](changes.csv) · [Listy sieci](cnn.csv)

### Metoda i kontrola ze wzorcem

Położenie w pionie pochodzi z porównania profili zadrukowania wnętrza, po odjęciu wolnych zmian jasności. Algorytm szuka maksimum korelacji między −180 a +180 px bez znajomości wysokości ze wzorca. Ocena krawędzi wykorzystuje trzy zamrożone jednowymiarowe sieci konwolucyjne [S09b](../S09b/README.md), uczone wyłącznie na DeepRec D2. Użyto wag dla nadruku, wyłączono kanały geometrii. Uśredniamy wyniki sieci przed normalizacją rankingu. Zastosowaliśmy przybliżone przeskalowanie sygnałów i 41 okien wzdłuż pasków. Nie odtwarzamy utraconych pikseli i nie rozpoznajemy liter jako znaków tekstowych.

Dodatkowe porównanie known23 w tabeli wyników dopuszcza tylko te same 23 paski w znanym zwrocie. W każdym zapytaniu jest 22 alternatywnych sąsiadów. Wysokości z klucza podano wszystkim kombinacjom, również błędnym. Przy prostym porównaniu śladów uzyskano 0/36 zarówno z pionem liczonym z wierszy, jak i z pionem ze wzorca. Sieć w obu przypadkach uzyskała 18/36, choć trafiła odpowiednio 13 i 12 różnych par. Zaokrąglamy referencyjną wysokość do pełnych pikseli. Wartość ta nie stanowi gwarancji zgodności pojedynczej litery.

### Co wpływa na wynik sieci?

[Próby kontrolne](controls.md) i [test wnętrza](interior.md) wykonano po pierwszej ocenie. Samo podobieństwo położenia wierszy daje 7/36 w piątce, odsunięcie profili druku o 8 px w głąb paska 3/36. Przesunięcie cech kandydata na wejściu sieci o +32 lub −32 px daje odpowiednio 3 i 1 trafienie. Podmiana profili pomiędzy paskami daje 1 trafienie. W tych próbach zachowujemy raportowane położenie z wierszy. Sprawdzamy wpływ zaburzenia cech na ranking. Nie dowodzi to rozpoznawania tożsamości liter. [Wyniki](controls.csv) · [Kierunki](details.csv)

W [kontroli długości](length.md) wysokość nadal wyznacza cały fizyczny pasek. Dla jednego okna (26 px wzdłuż brzegu) osiągnięto średnio 3/36, dla 3 okien 5,13, dla 7 okien 8,49, dla 15 okien 12,59 i dla 41 okien 18. Okna w obrazie mają odstęp 28 px między środkami. Podany rozmiar to rozpiętość od pierwszej do ostatniej próbki włącznie. Bloki nakładają się. Nie utworzono cyfrowych ścinków. [Średnie](length_summary.csv) · [Każde położenie](starts.csv)

## Przeniesienie na DARPA Puzzle 1

[Plan porównania](darpa_plan.md). Wszystkie 189 ścinków, ten sam niepełny klucz z ilustracji S08l.2. Długie boki zachowują przesunięcia z S09d, boczne pozycje w piątce oraz blokadę numerów zajętych przez krótkie boki. Odtworzenie S09e porównano bajt po bajcie po usunięciu dwukrotnej normalizacji i przywróceniu blokady numeru 103 dla 135. Nie zmieniono list krótkich boków. Sieć ocenia trzy okna we wspólnym obszarze każdej z 124 608 dopuszczonych kombinacji ustawień. Wariant łączony uśrednia oceny obu metod po normalizacji.

| Metoda na długich bokach | Długi / 78 | Krótki / 54 | Razem / 132 | Różne styki / 66 |
|---|---:|---:|---:|---:|
| S09e | 17 | 11 | 28 | 16 |
| Sieć S09b | 2 | 11 | 13 | 9 |
| Średnia ocen | 7 | 11 | 18 | 11 |

[Wyniki](cross.csv) · [Kierunki i przesunięcia](cross_pairs.csv). **Zostaje S09e dla cięcia krzyżowego.** W DARPA równocześnie zmieniają się rodzaj pisma, papier, liczba kandydatów i długość krawędzi. To kontrola przeniesienia, nie walidacja metody na koszu wielu stron. Nadal otwarte są zdjęcia A–B–A oraz niezależny test S10. Ręczne zatwierdzanie pozostaje włączone.

## Powtórzenie

W roboczej kopii repozytorium z danymi [według S09f](../S09f/sources.md). Do rankingu pasków przekazujemy jedynie test.png w katalogu blind i wagi. Do DARPA potrzebne są katalog workL2 z wydzielonymi obiektami i macierz matrix.npz z pomiarów S09e. Pliki evidence.npz i windows.npz z osobnego pakietu pomiarów zawierają odpowiednio wszystkie krzywe przesunięć i wyniki okien. Wykorzystano CPU, PyTorch 2.16.0, OpenCV 5.1.0, NumPy 2.3.5, SciPy, Pillow, ReportLab i Inter. Skróty mogą być wrażliwe na wersje narzędzi. Testy regresji nie wymagają pobrania obrazów źródłowych.

```bash
mkdir -p tmp09g/blind out09g
cp tmp09f/test.png tmp09g/blind/
export OPENBLAS_NUM_THREADS=1
python rank_s09g.py tmp09g/blind tmp09g docs/S09b/weights.npz
sha256sum -c docs/S09g/frozen.sha256
python eval_s09g.py tmp09g/blind tmp09g docs/S09b/weights.npz
python controls_s09g.py tmp09g/blind docs/S09b/weights.npz
python interior_s09g.py tmp09g/blind tmp09g docs/S09b/weights.npz
python darpa_s09g.py workL2 tmp09f/s09e/matrix.npz docs/S09b/weights.npz
python eval_extra_s09g.py tmp09g/blind tmp09f/s09e/matrix.npz
python length_s09g.py tmp09g/blind docs/S09b/weights.npz tmp09g
python eval_length_s09g.py
python evidence_s09g.py tmp09f out09g
python report_s09g.py tmp09g out09g
cat docs/S09g/*.sha256 | sha256sum -c
python -m unittest discover
```
