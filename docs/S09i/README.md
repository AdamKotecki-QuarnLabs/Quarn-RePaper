# S09i • Kierunek kresek i obrys papieru

17 grudnia 2026 · v0.10.13 · [Plan główny](protocol.md) · [Dodatkowe kontrole](control.md) · [Listy nowego wariantu](joint.csv)

**Odnaleźliśmy 13 z 39 znanych długich styków wobec 9 wcześniej.** Wzrost pochodzi głównie z większego udziału obrysu w ocenie. Wariant z dodanym obrysem bez dodatkowej oceny kierunku kreski uzyskał te same 23 trafienia. S09i stanowi nowy punkt odniesienia do badań na DARPA. S09e pozostaje kontrolą. Nie wprowadzamy automatycznego łączenia.

## Materiał i rozdzielenie etapów

[Źródło skanu](../S09f/sources.md), [opis przybliżonego klucza](../S08l2/README.md), [zapisane przesunięcia](../S09h/README.md). DARPA Puzzle 1 to jedna fizycznie zniszczona, odręcznie zapisana kartka w linie. Ze skanu wyodrębniono 189 obiektów użytych w tym teście. To zbiór rozwojowy, już znany z poprzednich badań. Brakuje oryginału sprzed zniszczenia. Ilustracja złożenia daje 64 przybliżone pozycje, głównie dla czytelnych ścinków. Nie wiemy, ile dodatkowych połączeń spoza klucza jest poprawnych.

Wyrównujemy długą oś, pozostawiając nieznany zwrot. Program dostaje po dwa obroty każdego ścinka, bez położenia na stronie. Dla każdej z 124 608 dopuszczonych hipotez zachowujemy przesunięcie S09e ze szczytu krzywej S09h. Pozostawiamy miejsca krótkich boków i limit pięciu różnych numerów na cały ścinek. Program wybierający sąsiadów nie wczytuje klucza. [Warunki wejściowe](pre.sha256) i [listy zapisane przed oceną](frozen.sha256). Odtworzono listę bazową identycznie co do bajtu.

Nowy składnik kierunku mierzy zaciemnienie wzdłuż dziewięciu nachyleń w pasie szerokim na 13 px. Po odjęciu średniej odpowiedzi w każdym wierszu porównujemy pozostałe profile po obu stronach. Nowy obrys powstaje po odrzuceniu czerwonego tła i filtracji medianowej. Odejmujemy profile wygładzone w skalach 1,6 i 6 oraz 6 i 21 px. Porównujemy zmiany położenia krawędzi w obu skalach z wagami 0,65 i 0,35 na wspólnych poprawnych wierszach. Do oceny bazowej dodajemy 0,30 zgodności kierunków oraz 0,42 zgodności obrysu, następnie normalizujemy jak w S09d z obu stron. Wagi ustalono przed pomiarem. Kod zawiera pełne równania.

## Wynik przy pięciu numerach w sumie

| Ocena | Kierunki / 78 | Pary / 39 | W obie strony | Zyski / straty kierunków |
|---|---:|---:|---:|---:|
| S09e | 17 | 9 | 8 | 0 / 0 |
| S09e + kierunek | 18 | 9 | 9 | 1 / 0 |
| S09e + obrys | 23 | 13 | 10 | 7 / 1 |
| S09i, oba dodatki | 23 | 13 | 10 | 7 / 1 |
| Przeciwny kierunek po jednej stronie | 19 | 11 | 8 | 3 / 1 |
| Odwrócony znak nowego obrysu | 5 | 3 | 2 | 0 / 12 |
| S09e bez oceny liniatury | 1 | 1 | 0 | 0 / 16 |
| S09i bez oceny liniatury | 10 | 5 | 5 | 3 / 10 |
| S09i bez bazowej oceny pisma | 14 | 9 | 5 | 5 / 8 |

[Wyniki](metrics.csv) · [39 par](pairs.csv) · [78 prób](directions.csv) · [pozycje i składniki ocen](ranks.csv). Jeden kierunek oznacza wyszukanie B przez A. Pary liczymy raz przy co najmniej jednym trafieniu. Wymagamy właściwego numeru, boku, zwrotu i pionu do 6 px ilustracji, około 29 px skanu. Dwa kierunki są zależne, podobnie jak pary ze wspólnym ścinkiem. W directions.csv wartość 0 oznacza brak tak ustawionej propozycji na liście końcowej, 1–5 miejsce. W ranks.csv kolumny rank dotyczą pozycji na danym boku wśród różnych numerów, pick końcowej piątki. W pairs.csv wartości 0, 1 i 2 to liczba trafionych kierunków.

- Dodatkowe pary to 7–157, 25–48, 59–49 oraz 160–119. Wskazanie 25 → 153 wypadło z listy, 153 → 25 pozostało. Para 90–172 poprawiła pozycje na odpowiednich bokach z 69 i 70 do 28 i 35.
- Sam numer właściwego ścinka wystąpił w 29/78 kierunków i 17/39 par wobec 23/78 i 12/39. Przy ostrzejszym wymaganiu zgodności ustawienia i tolerancji 3 px ilustracji pełny wynik to 19 wobec 13 kierunków. Przy 9 px pozostaje 23 wobec 17.
- Według definicji S09h, w grupie ze śladem na obu krawędziach liczba trafień wzrosła z 11 do 17 na 66. Dla obu krawędzi poniżej progu pozostało 6/12. W obydwu grupach pomiar dotyczy wąskiego pasa przy styku.
- [Wszystkie boki](coverage.csv) i [wynik dla każdego ścinka](pieces.csv). Zachowano wszystkie listy krótkich boków z 11 trafieniami na 54. Razem uzyskano 34/132 kierunki oraz 20/66 różnych styków. Wśród 61 ścinków z co najmniej jednym znanym sąsiadem udało się wskazać choć jednego z właściwym ustawieniem dla 27 zamiast 25. Zyskały 2, 7 i 160, stracił 25. Sam numer wystąpił dla 33/61.
- [Kontrola numeracji](shuffle.csv). Dziesięć zmian numeracji i odwróceń losowych ścinków na poziomie macierzy przed normalizacją. Po przywróceniu numeracji i uwzględnieniu stałych miejsc krótkich boków zachowano wszystkie 3660 pozycji i 945 końcowych propozycji w każdym przebiegu. To kontrola implementacji, bez kolejnego skanowania.

## Dlaczego wynik się zmienił?

[Dodatkowe próby po ocenie](controls.csv) i [zmiany dla par](controls_pairs.csv). Zwiększenie wagi dawnego obrysu z 0,16 do 0,58 dało 22/78 oraz te same 13 par. Nowy obrys z wagą 0,58 w miejsce dawnego dał 23/78. Przy połowie i półtorakrotności wagi dodatkowego obrysu uzyskano 19 i 24 trafienia. Nie wybieramy nowej wagi według tego wyniku. Przesunięcie wyłącznie dodatkowego profilu o ±10 pikseli obniżyło wynik z 23 do 14 w obu próbach. Przy −40 i +40 pozostało 9 i 8. Profil jest czuły na położenie, choć kontrola zmienia również liczbę porównywanych wierszy.

**S09j.** Ponownie wybrać pion przy użyciu obrysu i pisma, bez jawnego pomiaru liniatury w wyborze pionu i rankingu długich boków. W S09i wszystkie warianty zachowały przesunięcia korzystające z liniatury. Nie mamy jeszcze wyniku na gładkim papierze. S10 pozostaje niezależną próbą fizyczną z oryginałami, także z kilkoma wymieszanymi stronami i zdjęciami A–B–A.

## Powtórzenie

Na kopii repozytorium z katalogiem workL2 według S08l.2 oraz peaks.npz i repeat.csv w tmp09h z pakietu pomiarów S09h lub S09i. Wykorzystano CPU, NumPy 2.3.5, SciPy 1.17.0, OpenCV 5.1.0, Pillow, ReportLab i Inter. Pełne wcześniejsze testy wymagają też PyTorch. Pliki z wynikami są nadpisywane przez powtórzenie. Wersje bibliotek mogą zmienić skróty. W pakiecie pomiarów S09i wyniki surowe są w tmp09i, odniesienie w tmp09h. Plik features.npz zawiera macierze dodatkowych ocen i bazowych składników pisma oraz liniatury.

```bash
mkdir -p tmp09i out09i
sha256sum -c docs/S09i/pre.sha256
(cd tmp09h && sha256sum -c ../docs/S09h/blind.sha256)
python rank_s09i.py workL2 tmp09h tmp09i
python eval_s09i.py tmp09i
python control_s09i.py workL2 tmp09h tmp09i
python diagnose_s09i.py tmp09h tmp09i
python shuffle_s09i.py tmp09h tmp09i
python coverage_s09i.py tmp09i
cmp docs/S09i/joint.csv tmp09i/joint.csv
sha256sum -c docs/S09i/results.sha256
python evidence_s09i.py workL2 out09i
python report_s09i.py tmp09i out09i
python -m unittest discover
```
