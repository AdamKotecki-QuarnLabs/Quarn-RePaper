# S04 • Uczenie wyboru sąsiada

16.12.2026 · v0.5.0 · [Plan przed treningiem](protocol.md) · [Podział stron](split.json) · [Wyniki](results.json) · [Liczniki stron](pages.csv)

**Decyzja.** Do S05 przechodzi pełny model S04. Dla przesuniętych cięć 28 mm wybrał poprawne połączenie w 2656 z 4384 prób na D3 (60,58%). Najlepsza prosta reguła miała 1883 trafienia (42,95%). Różnica wyniosła 17,63 punktu procentowego, a 95% przedział dla przyrostu nad najsilniejszą regułą to 16,10–19,20. Model wyprzedził regułę S03 na każdej ze 100 stron.

## Co dokładnie mierzymy

Wykorzystaliśmy [symulację S03](../S03/README.md). Podłużne krawędzie pochodzą ze skanów pasków, poprzeczne cięcia są wirtualne. Każdy z dwóch prawych sąsiadów ma około 14 mm styku ze ścinkiem. Znamy stronę, orientację, geometrię i istnienie sąsiada. Pytamy osobno o górną i dolną połówkę boku. Pozycję fragmentu w siatce wykorzystuje generator. Funkcja oceny dostaje wyłącznie dwa zbiory anonimowych profili brzegowych. Nie rozstrzygamy konfliktów między wyborami różnych ścinków.

Zachowaliśmy pytania, kolejność kandydatów i obsługę remisów z S03. Reguła z nadrukiem odtworzyła 1883 trafienia i 508 podwójnych trafień. Przygotowanie okien używa znanej kolejności pasków na osobnym odcinku kalibracyjnym. Na zbiorze bez korekty wysokości zmienia się też wycinek kartki. Tego wariantu nie przedstawiamy jako porównania identycznych pikseli.

## D3 • 100 stron, 2192 ścinki i 4384 oceniane styki

| Metoda | Właściwy pierwszy | W pierwszej piątce | Oba trafienia na ścinek | K95 |
|---|---:|---:|---:|---:|
| Obrys S03 | 38,28% | 58,46% | 420 · 19,16% | 68 |
| Obrys z nadrukiem S03 | 42,95% | 65,01% | 508 · 23,18% | 63 |
| Gęsty obrys | 21,92% | 41,24% | 141 · 6,43% | 75 |
| Gęsty obrys z nadrukiem | 20,19% | 40,60% | 113 · 5,16% | 70 |
| Model, tylko profile S03 | 59,79% | 79,40% | 938 · 42,79% | 33 |
| **Pełny model** | **60,58%** | **80,61%** | **956 · 43,61%** | **30** |

K95 oznacza najmniejszą długość listy zatrzymującą co najmniej 95% prawdziwych styków w całej próbie. Po pozostawieniu pięciu kandydatów nadal brakuje 850 właściwych połączeń. Dla S05 warto porównać listy długości 5 i 30. Nawet przy poprawnym pierwszym wyborze z jednej strony drugi może być błędny.

Dane rozdzieliliśmy przed tworzeniem próbek. W każdej z pięciu części testowych było 20 stron wyłączonych z uczenia danego modelu. Żaden z 120 oryginalnych plików D2 i D3 nie powtórzył się bajt w bajt. Nie porównywaliśmy podobieństwa treści dokumentów. Wyniki metod S03 były wcześniej znane. To walidacja na poziomie stron, a nie niezależna weryfikacja nowego urządzenia.

| Część D3 | Liczba styków | Trafienia S03 z nadrukiem | Trafienia modelu S04 |
|---|---:|---:|---:|
| 0 | 898 | 375 | 527 |
| 1 | 862 | 380 | 526 |
| 2 | 872 | 375 | 534 |
| 3 | 872 | 378 | 541 |
| 4 | 880 | 375 | 528 |

## Metoda

Klasyfikator składa się ze 100 drzew budowanych kolejno w celu zmniejszenia błędów poprzednich drzew. Uczy się odróżniać pasujące krawędzie od pozostałych kandydatów. Wynik służy wyłącznie do porządkowania. Ze względu na wagę 10 dla prawidłowych połączeń nie interpretujemy go jako prawdopodobieństwa. W zbiorze wszystkich 100 stron D3 było 401 824 pary kandydatów, w tym 4384 poprawne. Każdy model testowany na D3 widział tylko pary z 80 stron treningowych.

Pierwszy wariant wykorzystuje 19 cech z dotychczasowych profili. Są to między innymi korelacje obrysu i ciemności nadruku przy różnych przesunięciach, zgodność przesunięcia dla obu kanałów i zmienność krawędzi. Pełny model ma 43 cechy. Dodajemy obserwacje co piksel, odejmujemy lokalną średnią obrysu z 33 pikseli i mierzymy zmiany nachylenia. W wąskim pasie nadruku korzystamy z pikseli od 1 do 4 od krawędzi. Model nie korzysta z OCR, identyfikatorów stron ani numerów pasków.

Większość zysku widać już na cechach z profili S03. Różnica między modelami wynosi +0,80 punktu procentowego, przedział 95% od −0,02 do +1,66. Nie wykazaliśmy jednoznacznej korzyści z gęstszego pomiaru. Pełny model spełnił ustalone kryterium wobec prostych reguł i pozostaje wariantem głównym. Zachowujemy tańszy wariant do dalszych porównań.

## Kontrole

- **Przeniesienie na D2.** Model uczony na wszystkich 100 stronach D3 uzyskał 582/974 (59,75%) na 20 innych stronach. Najlepszą regułą D2 był sam obrys, 355/974 (36,45%). Przewaga to 23,31 punktu, przedział 20,10–25,25. Oba styki poprawne dla 213 z 487 ścinków. D2 i D3 mają zbliżoną procedurę pozyskania.
- **Bez korekty wysokości w D3.** Te same modele bez ponownego uczenia uzyskały 2369/4384 (54,04%). Najlepsza prosta reguła osiągnęła 41,74%. Przewaga 12,29 punktu, przedział 10,46–14,23. W pliku wyników ten wariant ma nazwę raw. Wciąż używa masek autorów.
- **[Podmiana krawędzi](control.json).** Po głównym teście zamieniliśmy prawe profile między pytaniami z kolumn o tej samej parzystości na tej samej stronie. Zachowaliśmy poprzedni klucz. Pierwsze miejsce pozostało poprawne w 38/4384 prób (0,87%). Taki spadek jest zgodny z wykorzystaniem cech lokalnych.
- **Niepewność.** W 5000 powtórzeniach losowaliśmy ze zwracaniem całe strony. W każdym powtórzeniu porównywaliśmy z najlepszą z czterech reguł w tym powtórzeniu. Przedziały opisują zmienność stron przy ustalonych predykcjach. Nie obejmują efektu ponownego doboru zbioru uczącego i maszyn.
- **Powtarzalność.** Drugi trening na tych samych cechach dał 12 identycznych plików drzew i identyczne raporty. Ponownie wygenerowano i porównano cechy głównej próby D3 podczas kontroli podmiany. Przy eksporcie sprawdzono zgodność własnego odczytu drzew z biblioteką na pierwszej stronie testowej każdego modelu.

## Odtworzenie

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0 i scikit-learn 1.8.0. Uruchom z katalogu repozytorium po pobraniu [danych S01c](../S01c/README.md). Poniższe polecenia zapisują pochodne danych i modele poza repozytorium.

```sh
python -m pip install -r requirements.txt -r docs/S04/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 LOKY_MAX_CPU_COUNT=3
python -m unittest discover
python features_s04.py ../datasets.zip ../cache
python model_s04.py ../cache ../models
python run_s04.py ../cache ../models ../results
python control_s04.py ../datasets.zip ../cache ../models > ../results/control.json
diff docs/S04/results.json ../results/results.json
diff docs/S04/pages.csv ../results/pages.csv
diff docs/S04/weights.json ../results/weights.json
diff docs/S04/control.json ../results/control.json
```

[Próbki i cechy](../../features_s04.py) · [Trening oraz odczyt drzew](../../model_s04.py) · [Ocena](../../run_s04.py) · [Podmiana](../../control_s04.py) · [Testy](../../test_s04.py) · [Skróty wag](weights.json)

Drzewa są dostępne w prywatnej kopii projektu, w katalogu private/S04_models. Modele full_0 do full_4 odpowiadają pięciu częściom D3. Model full_external uczył się na całym D3. Nie używać go do raportowania trafności na D3. Do powtórnego pomiaru na tych stronach trzeba zastosować model wyłączający daną stronę z treningu.

## Zmiany i kontrola zakresu

Dodano klasyfikator, walidację po stronach i kontrole, zachowując kod i wyniki S00–S03. Cel rekonstrukcji z udokumentowanym źródłem, zakres danych i kolejność etapów pozostają bez zmian. Ranking par zastępuje prostą regułę w lokalnym wyborze kandydatów. S05 oceni konsekwencje uzgadniania wielu połączeń naraz. Nie przyjęliśmy skuteczności fizycznego cięcia krzyżowego ani odtwarzania całych stron na podstawie tych wyników.
