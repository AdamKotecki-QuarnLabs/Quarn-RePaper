# S07 • Ile wnosi druga strona ścinka?

16.12.2026 · v0.8.0 · [Protokół](protocol.md) · [Test lokalny](results.json) · [Pełna rekonstrukcja](assembly.json) · [Plan przeniesienia](transfer_plan.md) · [Nowe pary](transfer.json)

**Wniosek.** Na kartce CUMCM 2013 B informacja z obu stron zwiększyła liczbę poprawnie wskazanych sąsiadów z 246 do 296 na 388 przy znanym podziale obrazów na strony. Bez tego podziału wyniki wyniosły 236 i 291. Dodatkowy algorytm składania odtworzył wszystkie 209 pozycji i oba obrazy kartki. Reguła wyboru marginesów powstała po obejrzeniu danych. Na dziesięciu kolejnych parach odtworzono więcej styków z rewersem w każdym przypadku, lecz żadna para nie dała kompletnego układu.

## Materiał i klucz

- [Treść zadania](https://github.com/Amoiensis/Mathmatic_Modeling_CUMCM/blob/master/CUMCM2013/Problem-B/赛题说明.md). Jedna anglojęzyczna kartka dwustronna, załącznik 5. Znamy rozmiar siatki 11 × 19, orientację pionową, przynależność do jednej kartki i parowanie zdjęć. Nazwy a i b nie wskazują wspólnej strony. Nie wiemy, na ile obrazy odzwierciedlają fizyczną pracę niszczarki.
- [Obrazy BMP](https://github.com/liuzheng/cumcm2013B/tree/bc6b8c2613eb14a4d19d3951ae346bc2c217324d/5) pobraliśmy w całości. 418 różnych rastrów o wymiarach 72 × 180 pikseli, 8 bitów w skali szarości. Wszystkie identyfikatory plików Git były zgodne z kopiami [cfdtlee](https://github.com/cfdtlee/2013CUMCM/tree/1391c30c27bb0d64c0cd8bdfea9efd0f326118c6/2013B/附件5) i [chengzhi666](https://github.com/chengzhi666/CUMCM2013B/tree/9d869042f9acfcfba5f107ee5e6d7c089a78e757/problem5/data). SHA-256 pierwszego pliku jest zgodna także ze wskaźnikiem LFS sprawdzonym w S06.
- [Tablice 3 i 4 z pracy B-814](https://github.com/Gaussio/CUMCM_ALL_Promblems-Papers/blob/47bcf85ab7842dbed9aa04b547de8fa3164f27f7/优秀论文_MarkDown/2013/2013-B-814/2013-B-814.md) porównaliśmy z [arkuszem cfdtlee](https://github.com/cfdtlee/2013CUMCM/blob/1391c30c27bb0d64c0cd8bdfea9efd0f326118c6/2013B/附件5/3结果呈现.xlsx). Strony są nazwane odwrotnie. Awers to tablica 3. W wierszu 5 i kolumnie 10 wpis „la” odczytaliśmy jako „1a” zgodnie z arkuszem, lustrzanym „1b” i obrazem nadruku. Po tej korekcie zgadza się 418/418 pól. Sprawdziliśmy obie mozaiki wizualnie. Jest to klucz z rozwiązań uczestników. Nie zakładamy niezależności ich autorów ani urzędowego potwierdzenia.
- Prawidłowy rewers odwraca kolejność kolumn, bez odbijania liter. Dla każdej pary tasujemy kolejność zdjęć i tasujemy całe pary. Obrazy w pamięci nie zawierają nazw. Źródłowe indeksy nie trafiają do algorytmu składania.

## Test główny • wybór sąsiada

Koszt pojedynczego styku to suma bezwzględnych różnic intensywności odpowiadających pikseli brzegowych. Dla prawego sąsiada na awersie sprawdzamy lewego na rewersie. Dla dolnego sąsiada kierunek jest taki sam. Na każdej osi liczba pikseli jest stała, więc przy sumowaniu obu kosztów nie trzeba dzielić przez wspólny mianownik. Wykluczamy oba obrazy ścinka źródłowego. Przy znanej stronie pozostaje 208 kandydatów, w próbie z ukrytym awersem 416. Klucz wskazuje jedynie, które pytania mają prawdziwego sąsiada, oraz maskę dopuszczalnych stron w wariancie warunkowym.

| Podział obrazów na strony | Sygnał | W prawo / 198 | W dół / 190 | Razem / 388 | W pierwszej piątce |
|---|---|---:|---:|---:|---:|
| Znany | Awers | 157 | 89 | 246 · 63,40% | 274 |
| Znany | Rewers | 155 | 76 | 231 · 59,54% | 260 |
| Znany | Obie strony | 182 | 114 | **296 · 76,29%** | 305 |
| Ukryty | Awers | 151 | 85 | 236 · 60,82% | 266 |
| Ukryty | Rewers | 145 | 71 | 216 · 55,67% | 256 |
| Ukryty | Obie strony | 180 | 111 | **291 · 75,00%** | 304 |

Kryterium z protokołu spełnione w obu wariantach. Przy znanej stronie odzyskaliśmy 57 trafień i utraciliśmy 7 względem awersu. Przy ukrytej odzyskaliśmy 63 i utraciliśmy 8. Po losowym przetasowaniu rewersów przy znanym podziale mediana wyniosła 102, zakres 87–122, w żadnej z 500 prób nie osiągnęliśmy 296. Ziarno 20261216. Jeden dokument nie daje podstaw do oszacowania zmienności między kartkami.

Przy ukrytym awersie wszystkie 291 trafień miało jednoznaczne minimum. Na 80 stykach kilku kandydatów dzieliło najlepszy wynik. Przy remisie wybieraliśmy pierwszego po tasowaniu. Wśród 275 styków z widocznym nadrukiem na obu stronach prawidłowych było 254. Przy pustej jednej stronie 37/40, przy pustych obu 0/73. Pusty styk oznacza brak pikseli o intensywności poniżej 128 na obu liniach szwu. Etykieta ta służy wyłącznie do analizy.

## Pełna kartka • próba dodatkowa

1. Zostawiamy pary, które jednoznacznie wskazują się wzajemnie. Powstało 171 styków poziomych i 105 pionowych, wszystkie poprawne według późniejszej oceny. Algorytm wyznacza względne położenia. Konflikt położenia albo strony powoduje odmowę.
2. Osiem grup miało odpowiednio 113, 57, 21, 9, 6, 1, 1, 1 ścinków. Sprawdzamy wszystkie rozmieszczenia bez kolizji z możliwością odwrócenia każdej grupy. Pierwszą grupę ustalamy w jednej orientacji, bo odwrócenie całej kartki daje równoważne rozwiązanie.
3. Znaleziono 16 128 kompletnych ułożeń. Minimalizacja samej sumy niezgodności brzegów dała 24 równorzędne wyniki. Żaden nie był w pełni poprawny. Najlepszy z nich miał 171/209 trafnych pozycji.
4. Po obejrzeniu dokumentu dodaliśmy regułę maksymalizacji sumy szerokości pustych marginesów zewnętrznych obu stron. Najlepsza suma 231 pikseli pozostawiła cztery możliwości. Najniższy koszt szwów w tej czwórce wskazał jeden układ. Weryfikacja dała 209/209 pozycji, 198/198 styków poziomych i 190/190 pionowych. Rozwiązanie zależy od założenia, że kartka ma wolne marginesy.
5. Dziesięć tasowań par i niezależnych zamian a/b odtworzyło ten sam układ. Sprawdzono też po osobnym zapisie każdego ścinka w formacie JPEG przy jakości 95 oraz 85. W obu przypadkach uzyskano 209/209. Po usunięciu jednego piksela z każdej strony każdego obrazu liczba trafień lokalnych spadła do 71/388. Błędne były 30 z 74 wzajemnych dopasowań. Przy 135 grupach nie uruchamialiśmy pełnego przeszukiwania.

Eksport zapisuje dwa obrazy PNG bez dorysowywania pikseli i mapę CSV z nazwami plików, grupami oraz skrótami SHA-256. Kolejność eksportu wyznacza porządek identyfikatorów po rozwiązaniu. W tej próbie side2 odpowiada awersowi z tablicy 3. Porównano wszystkie 418 pól z wejściem piksel po pikselu. Pełne składanie jest niezależne od OCR i od klucza na wejściu. Opracowanie i ocena reguły marginesów na tym samym dokumencie wykluczają traktowanie tego wyniku jako niezależnego pomiaru uogólnienia.

## Dodatkowe pary • DeepRec D2

Wzięliśmy 20 oryginalnych skanów z [S01c](../S01c/README.md) w kolejności indeksów. Dwie kolejne strony stanowiły umowną kartkę dwustronną. Wspólne pole podzieliliśmy cyfrowo na 209 prostokątów o wymiarach 132 × 300 pikseli. Zastosowaliśmy [plan](transfer_plan.md) bez zmiany reguł oceny.

| Podział obrazów | Awers / 3880 | Rewers / 3880 | Obie strony / 3880 |
|---|---:|---:|---:|
| Znany | 2305 · 59,41% | 2671 · 68,84% | 3313 · 85,39% |
| Ukryty | 2197 · 56,62% | 2571 · 66,26% | 3259 · 83,99% |

W obu wariantach informacja z drugiej strony poprawiła wynik na wszystkich dziesięciu parach względem lepszej strony na danej parze. **Pełne rekonstrukcje 0/10.** Sześć odmów przez konflikty pozycji lub strony, trzy przez sprzeczne cykle, jedna przez 14 grup przy limicie 12. Brak wyniku liczymy jako niepowodzenie. Ograniczenia pełnego przeszukiwania są obliczeniowe. To test odporności na inną typografię i inny rodzaj obrazu, bez walidacji fizycznego cięcia.

## Odtworzenie

Python 3.12, NumPy, Pillow, SciPy jak w [S04](../S04/README.md). Odczyt drugiego klucza wymaga dodatkowo openpyxl 3.1.5. Umieść 418 BMP i arkusz 3结果呈现.xlsx we wspólnym katalogu ../corpus7, a plik 2013-B-814.md zapisz jako ../data7gt.md. Potrzebne źródła i wersje podano powyżej. W prywatnym archiwum jest też mapa ścinków obu wynikowych obrazów. Program sprawdza skróty danych. Obrazy nie są kopiowane do publicznego repozytorium.

```bash
export OPENBLAS_NUM_THREADS=1
python -m unittest discover
mkdir -p ../rep7
python run_s07.py ../corpus7 ../data7gt.md > ../rep7/results.json
python control_s07.py ../corpus7 ../data7gt.md > ../rep7/assembly.json
python transfer_s07.py ../datasets.zip > ../rep7/transfer.json
python export_s07.py ../corpus7 ../output7
for file in ../rep7/*.json; do cmp "$file" "docs/S07/${file##*/}" || exit 1; done
```

[Pomiar](../../run_s07.py) · [Składanie](../../assemble_s07.py) · [Kontrole](../../control_s07.py) · [Przeniesienie](../../transfer_s07.py) · [Eksport](../../export_s07.py) · [Testy](../../test_s07.py)

Wszystkie 64 testy przeszły. Powtórzenie dało trzy identyczne raporty JSON. Publiczna część zawiera kod i wyniki, w kopii prywatnej są także mapa pochodzenia, obie rekonstrukcje i raporty.

## Kontrola zakresu

Zachowaliśmy S00–S06. Doszedł wariant dwustronny z weryfikowalnym przypisaniem obrazu do źródła. Cel i zakres pozostają bez zmian. W S07b sprawdzimy, czy odrzucanie najsłabszych sprzecznych styków poprawia kompletność na tych samych 10 parach bez zwiększania liczby fałszywych połączeń w zwracanych grupach. S08 pozostaje testem wymieszanych stron z brakami, S09 wymaga niezależnego materiału fizycznego. S07 nie potwierdza hipotezy o odcisku mechanicznym konkretnej niszczarki.
