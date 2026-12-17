# S09a • Czy uczenie na symulacjach poprawia wynik na papierze?

17.12.2026 • v0.10.1. **Nie wdrażamy wag ani wstępnego uczenia na obecnym symulatorze.** Zachowujemy S09 jako narzędzie do sprawdzania geometrii i integralności. S08i pozostaje punktem odniesienia. Wynik uzupełniania liter S08l jest nadal wycofany. Nie uzupełnialiśmy tekstu.

## Najważniejszy wynik • prawdziwe paski D3

Na jednym odcinku długości 59 rzędów (ok. 5 mm) sprawdzamy, czy prawy brzeg wybierze sąsiada spośród lewych brzegów 14–27 innych pasków tej kartki. Używamy masek z [DeepRec](../S01c/README.md). Znana orientacja i pionowe wyrównanie z S08i są istotnym ułatwieniem. Z 2192 styków według numeracji analizujemy 1045 z 86 stron D3, po jednym oknie na zakwalifikowany styk. Numeracja i nadruk muszą się zgadzać, a pozycje obu stron styku względem oryginału muszą być wiarygodne i zgodne w pionie do 2 px. Źródłem jest [audyt S08l.1](../S08l1/README.md). Położenie wzorcowe służy wyłącznie do kwalifikacji. Jest to test lokalny po wyrównaniu i na wybranych stykach. Nie porównywać bezpośrednio z układaniem stron w S02 ani S08i.

| Pierwsza próba | Pierwsze miejsce | W piątce | Mediana miejsca |
|---|---:|---:|---:|
| Kształt bez uczenia | 239 / 1045 | 522 | 6 |
| Sieć z końców symulowanych ścinków | 177 / 1045 | 476 | 6 |
| Ta sama metoda z zakłóceniami | 234 / 1045 | 551 | 5 |
| Sieć z 2415 okien na 19 rzeczywistych stronach D2 | 290 / 1045 | 649 | 3 |

Zysk na D2 → D3 wynosi 4,88 p.p. względem kosztu kształtu (113 popraw i 62 pogorszenia). Przedział 95% przy losowaniu stron od +2,48 do +7,18 p.p. Wybór losowy daje średnio 4,56%. Wyłączono D002 z D2. Te dane były już badane w projekcie. [Plan](physical_plan.md) · [D2](d2_windows.csv) · [D3](d3_ranks.csv) · [Wyniki](d3_summary.csv).

### Dodatkowe porównanie treningu na tych samych typach krawędzi

Wstępna próba mieszała dwa zadania, końce ścinków oraz boki pasków. Po odczytaniu wyników dodaliśmy [osobny plan](warmup_plan.md). Tutaj symulujemy wyłącznie długie boki pasków D2, 300 dpi, bez strat i szumu skanera. 3519 okien z 12 układów. Każda epoka używa 2415 okien. Trzy inicjalizacje sieci i trzy porządki podawania przykładów. Faza końcowa D2 używa identycznej kolejności w ramach każdego powtórzenia. Wyniki pierwszej próby i kontroli dodatkowej różnią się losowaniem, dlatego nie łączymy tych liczb. Wagi dodatkowej próby można przeliczyć skryptem, publikujemy rankingi i ustawienia.

| Trening | Pierwsze miejsca w trzech przebiegach, każdy na 1045 stykach | Średnio |
|---|---|---:|
| Tylko symulacja | 214, 209, 213 | 20,29% |
| Symulacja → D2 | 248, 247, 251 | 23,80% |
| Tylko D2 | 308, 316, 292 | 29,22% |
| D2 → D2 | 303, 310, 304 | 29,25% |

Symulacja → D2 traci 5,42 p.p. względem D2 (przedział od −7,19 do −3,67) i 5,45 p.p. względem D2 → D2 (od −7,21 do −3,69). Przedziały obejmują zmienność stron, wszystkie trzy wyniki danej strony pozostają razem. Brak podstaw, by przekładać wynik na inne symulatory, zadania i urządzenia. [Zestawienie](warmup.csv) · [Każdy styk](warmup_ranks.csv) · [Różnice](warmup_gain.csv).

## Krótkie boki • odrębna próba 2D

[Plan](protocol.md) · [Korekty techniczne](amendment.md) · [Podział](splits.csv) · [Ranking](ranks.csv) · [Wyniki](transfer.csv). Trenowaliśmy na 1788 sąsiedztwach w 12 symulacjach. Obie orientacje pytania i po jednym losowym konkurencie na kierunek, 7152 przykłady w epoce, 12 epok. Sieć ma 2113 parametrów. Po dopasowaniu przesunięcia od −4 do 4 px otrzymuje pięć kanałów z dwóch profili, różnicy, jej modułu i pochodnej. Trzy warstwy konwolucyjne, uśrednianie i ocena pary, symetryzacja kierunków. Druga wersja dodaje zakłócenia tylko podczas uczenia. [Przebieg](learning.csv) · [Wagi podstawowe](plain.npz) · [Zakłócenia](jitter.npz) · [D2](d2.npz).

| Metoda | 135 par symulowanych w obu kierunkach, pierwsze miejsce | 27 par pomocniczych DARPA w obu kierunkach, pierwsze miejsce | DARPA w dziesiątce |
|---|---:|---:|---:|
| Porównanie kształtu | 242 / 270 | 1 / 54 | 10 / 54 |
| Sieć podstawowa | 258 / 270 | 0 / 54 | 10 / 54 |
| Sieć z zakłóceniami | 250 / 270 | 1 / 54 | 9 / 54 |

Na każdym arkuszu 189 obiektów i 376 kandydatów na koniec. Obie strony tego samego styku są zależne. Mediana kosztu dopasowania kształtu z karą za przesunięcie wyniosła 0,504 px w symulacji i 3,334 px na parach wskazanych przez [ilustrację S08l.2](../S08l2/README.md). Na skanie nie mamy oryginału ani kompletnego klucza. Część par może być błędna. Ranking metody bez uczenia odtwarza wszystkie 54 pozycje S08l.2. Danych fizycznych nie przekazano bezpośrednio do uczenia tych dwóch sieci, ale parametry generatora były wcześniej dopasowane na części tego samego arkusza. Wyniku DARPA nie traktujemy jako niezależnej walidacji.

## Geometria i drobiny

[Wartości](features.csv) · [Rozbieżności](summary.csv) · [Drobiny](dust.csv). Kontrola w S09a wyrównuje wymiary każdego z 727 prostokątów do odpowiednika symulowanego. Z 43 dłuższymi obrysami DARPA porównano rozkłady ośmiu dodatkowych cech. W siedmiu symulator jest bliższy skanowi niż prostokąty. Zmiany kierunku są zbyt częste (mediany 18,82% i 8,89%). Korelacja odchyleń krawędzi lewego i prawego boku to −0,004 w symulacji i 0,313 na skanie. Pojedynczy obrys może przypominać fizyczny, mimo że dwa wspólne brzegi nadal dopasowują się zbyt łatwo. Nie rozstrzygamy, czy za różnicę odpowiadają noże, wygięcie, skaner, segmentacja, czy błędne pary.

Przy kącie 0,6° z 34 drobin DARPA 27 dotykało ramki, a 7 leżało wewnątrz. Przy 0° pozostało siedem wewnętrznych pikseli jako oddzielne obiekty. To wynik segmentacji siatki generatora. Nie tracimy ich ani nie nazywamy pomiarem fizycznej produkcji pyłu.

## Powtórzenie

W kopii repozytorium z materiałami przygotowanymi jak w [S09](../S09/README.md) i współrzędnymi okien ai8l z S08l. Dodatkowo PyTorch CPU (próba lokalna na 2.16.0). Zestawienie wyników i testy regresji nie wymagają surowych skanów. Pliki w katalogu roboczym zawierają klucze i cechy. Do samego rankingu wchodzą tylko tablice profili. Skrypty badawcze zapisują wyniki w docs/S09a. Dla kontroli skrótów oryginalnego wydania uruchomić testy przed przeliczeniem.

```sh
python -m unittest discover
python edges_s09a.py darpa
python prepare_s09a.py darpa work
python cnn_s09a.py fit work
python cnn_s09a.py rank work
python score_s09a.py work
python physical_s09a.py fit archive8i.zip ai8l
python physical_s09a.py evaluate archive8i.zip ai8l
python warmup_s09a.py archive8i.zip ai8l
mkdir -p output
python report_s09a.py work output
```

[Sumy kontrolne](locked.sha256) · [Skróty macierzy przed oceną](scores.sha256.json). S09b ma sprawdzić, czy osobne modelowanie obserwacji obu stron wspólnego cięcia i użycie informacji o nadruku poprawia trafność względem modelu uczonego na samych fizycznych przykładach. Potrzebny jest nowy niezależny zestaw prawdziwych par.
