# S09h • Gdzie gubi się właściwy sąsiad?

17 grudnia 2026 · v0.10.12 · [Plan główny](protocol.md) · [Dodatkowa kontrola](extra.md)

**W 33 z 39 znanych par program wybrał akceptowalne przesunięcie dla właściwego boku i obrotu. Tylko 9 par weszło do piątki w co najmniej jednym kierunku.** To diagnoza dotychczasowego S09e. Nie zmieniliśmy metody w użyciu.

## Jaki był test?

Jedna fizycznie pocięta kartka DARPA Puzzle 1, papier w linie, odręczne pismo. [Skan](../S09f/sources.md) i [ograniczenia klucza](../S08l2/README.md). Użyliśmy 189 wyodrębnionych obiektów. Oś długa jest już wyprostowana. Pozycja, numer w układzie strony oraz zwrot 0° lub 180° są nieznane. Fotografia stosu pod dowolnymi kątami i rozdzielanie wielu stron pozostają otwarte. Nie uzupełniamy obrazu.

Odtworzyliśmy na CPU 124 608 dopuszczonych hipotez skierowanych z uwzględnieniem obrotów. Macierz ocen, przesunięcia i listy S09e zgadzają się z zapisanymi wynikami. [Sumy przed oceną](pre.sha256) i [wynik wyszukiwania](blind.sha256). Po zapisie list odczytaliśmy przybliżone pozycje 64 ścinków ze wtórnej ilustracji złożenia. To znany wcześniej zbiór rozwojowy, silniej reprezentujący czytelne fragmenty. Brak skanu całej kartki sprzed zniszczenia. Nieznanych styków nie klasyfikujemy jako błędów.

Pięć różnych numerów na każdy ścinek, łącznie dla wszystkich boków. Rezerwacje krótkich boków S09d i S09e zachowano. W tym pomiarze oceniono wyłącznie 39 długich styków w obie strony. Wynik w kierunku oznacza znalezienie konkretnego sąsiada na liście ścinka wyjściowego. Dwa kierunki tej samej pary są zależne. Licząc pary, zachowujemy lepszy wynik.

## Gdzie zatrzymaliśmy się po raz pierwszy?

| Pierwsza niespełniona przesłanka lub sukces | Kierunki | Pary |
|---|---:|---:|
| Brak kandydata lub dopuszczalnej wysokości | 0 | 0 |
| Zły pion przy poprawnym obrocie | 12 | 6 |
| Wygrał drugi obrót | 13 | 1 |
| Prawidłowy obrót, poza piątką boku | 32 | 21 |
| W piątce boku, poza piątką ścinka | 4 | 2 |
| Trafienie | 17 | 9 |

[Każda para](pairs.csv), [każdy kierunek](directions.csv), [podział na etapy](stages.csv), [numery i boki](identity.csv). Sam numer wystąpił w 23/78 próbach, obejmując 12 par. W sześciu przypadkach z trzech par wypadł po złej stronie. Pełne trafienie w obie strony wystąpiło w ośmiu parach, w jedną w jednej. We wszystkich 13 porażkach na etapie obrotu prawidłowy wariant wyprzedziło też co najmniej 26 innych numerów. Samo odrzucenie przeciwnego obrotu tego numeru nie wystarczy. Pięć na każdy bok dałoby 21/78 i 11/39, przy większej liczbie propozycji.

Wśród sześciu złych przesunięć cztery miały akceptowalny drugi wariant, żadne nie wymagało trzeciego, dwie pary pozostały poza tolerancją. Dwa błędy są zgodne z wielokrotnością odstępu 123 px. Przy tolerancji 3, 6 i 9 px ilustracji pion spełnia warunek odpowiednio w 56, 66 i 70 kierunkach, a pełne trafienia to 13, 17 i 17. Tolerancja główna odpowiada około 29 px skanu. Nie potwierdza zgodności pojedynczych liter. [Czułość i porównanie z siecią S09g](sensitivity.csv). Przy progu głównym sieć uzyskała 2 trafienia, połączenie ocen 7.

## Co niesie informację?

Ślad pisma mierzyliśmy w wąskim pasie przy styku według przesunięcia z ilustracji, wyłącznie podczas oceny. Przy progu pięciu wierszy ze śladem na obu bokach trafiliśmy 6/33 par. Poniżej progu na obu bokach trafiliśmy 3/6. Przy tym progu brak par jednostronnych. Przy progu dziesięciu wierszy podział zmienia się na 3/22 obustronnych, 3/10 jednostronnych i 3/7 poniżej progu. Mała próba nie rozstrzyga, czy brak pisma pomaga.

[Dodatkowa kontrola składników](signals.csv) i [zmiany dla poszczególnych prób](changes.csv). Po wybraniu pionu przez pełną metodę samo podobieństwo pociemnień przy krawędzi dało 0/78, sam obrys 12/78, sama liniatura 7/78. Usunięcie liniatury pozostawiło 1/78. Bez pisma bilans to 17/78, sześć zyskanych i sześć utraconych, 10 różnych par. Ocena zawartości ciemnych pasów nie sprawdza jeszcze kierunku każdej przeciętej kreski. To dodatkowe porównanie po obejrzeniu wyników, bez niezależnej walidacji. W changes.csv −1 oznacza brak w piątce boku, 0 obecność tylko w piątce boku, 1–5 miejsce końcowe.

**S09i.** Przy stałych przesunięciach sprawdzić, czy zgodność kierunków kresek przy styku i lokalnego obrysu poprawia kolejność. Porównać odzyskane i utracone trafienia względem 17/78 i 9/39, utrzymać pięć różnych numerów. Osobno kontrolować wpływ liniatury. W S10 wciąż potrzebna jest niezależna próba fizyczna z oryginałami, także z kilkoma stronami i zdjęciami A–B–A.

## Powtórzenie

W roboczej kopii repozytorium z katalogiem workL2 według S08l.2 (regions.csv i regions/), macierzą S09e i środowiskiem S09e. Brak potrzeby uruchamiania sieci. Dołączony oddzielnie pakiet pomiarów zawiera też peaks.npz (y to przesunięcia, 999 oznacza brak, s to oceny, x to macierz po normalizacji) i repeat.csv. Skróty binarne mogą zależeć od wersji bibliotek. Same testy regresji nie wymagają zewnętrznych skanów.

```bash
mkdir -p tmp09h out09h
sha256sum -c docs/S09h/pre.sha256
python replay_s09h.py workL2 tmp09e/matrix.npz tmp09h
(cd tmp09h && sha256sum -c ../docs/S09h/blind.sha256)
python audit_s09h.py workL2 tmp09h
python signals_s09h.py workL2 tmp09h
sha256sum -c docs/S09h/results.sha256
python evidence_s09h.py workL2 out09h
python report_s09h.py tmp09h out09h
python -m unittest discover
```
