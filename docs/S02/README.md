# S02 • Czy sam obrys wystarcza do ułożenia pasków?

**16 grudnia 2026 · v0.3.0**. Na 100 odłożonych stronach D3 sama geometria pozwoliła poprawnie ustalić 2143 z 2192 skierowanych sąsiedztw. Dla 69 stron kolejność była całkowicie poprawna. Po dodaniu informacji o nadruku liczba takich stron wzrosła do 85.

## Warunki i wyniki

Każdą stronę układamy osobno. Paski są pionowe, znana jest ich orientacja. Wszystkie paski, także puste, trafiają do oceny. Nie miesza się stron. Algorytm zawsze zwraca jedną kolejność i nie może odmówić połączenia. Poprawne połączenie oznacza, że bezpośrednio po pasku i umieszczono i+1. Idealna strona ma poprawną kolejność wszystkich pasków. Nie sprawdzaliśmy dokładności wyrównania w pionie, czytelności tekstu ani rekonstrukcji braków.

| Metoda | D2 · połączenia | D2 · pełne strony | D3 · połączenia | D3 · pełne strony |
|---|---:|---:|---:|---:|
| Losowanie, wartość oczekiwana | 3,94% | — | 4,36% | — |
| Nadruk przy brzegu | 219/487 · 44,97% | 1/20 | 1143/2192 · 52,14% | 2/100 |
| Sam obrys | 463/487 · 95,07% | 8/20 | 2143/2192 · 97,76% | 69/100 |
| Obrys i nadruk | 478/487 · 98,15% | 19/20 | 2166/2192 · 98,81% | 85/100 |

[Plan próby](protocol.md) · [D2](D2.json) · [D3](D3.json) · [Kod pomiaru](../../run_s02.py). Najpierw wykonano próbę techniczną na D2, następnie ten sam kod bez dostrajania na D3. Czasy jednego przebiegu obejmują wczytanie pasków i wszystkie trzy metody po sprawdzeniu skrótu archiwum. D2 zajęło 3,92 s, D3 12,69 s. Nie obejmują skanowania ani wycinania pasków.

Numery plików pozwalają ustalić kolejność referencyjną. Po przetasowaniu funkcje obliczające zgodność i kolejność otrzymują wyłącznie cechy i macierze ocen. Obrys opisuje położenie brzegu w kolejnych rzędach. Informację o druku przybliża ciemność w pasie 3–10 pikseli od brzegu wyznaczonego maską. To prosty punkt odniesienia bez rozpoznawania liter. Kanał nadruku korzysta z maski do lokalizacji. Oba kanały mają osobne oceny. Wariant łączony przyjmuje ich średnią. Kolejne połączenia wybieramy od najwyżej ocenionych, pomijając cykle i rozwidlenia.

Na D3 przewaga samego obrysu nad losowaniem to 93,40 punktu procentowego. Przedział 95% z 10 000 losowań stron ze zwracaniem wynosi 92,63–94,11. Mierzy zmienność między tymi stronami. Nie obejmuje zmienności urządzeń. Dodanie informacji o druku poprawiło wynik na 25 stronach, pogorszyło na 8 i nie zmieniło na 67. Na D2/D001 liczba poprawnych połączeń spadła z 20 do 16. Nie należy automatycznie ufać każdemu połączeniu.

## Dodatkowe kontrole po pierwszym pomiarze

1. [Powtórzenie bez JPEG](controls.json) używa wyłącznie macierzy masek i innego ziarna losowania. Uzyskano ponownie 463 i 2143 trafienia. Po niezależnym przesunięciu cyklicznym pary profili każdego paska D3 wynik spadł do 241/2192 (10,99%). Po zestawieniu prawych brzegów z prawymi uzyskano 202/2192 (9,22%). Obie kontrole zachowują część informacji, więc nie zastępują losowej kolejności.
2. [Ponowne wydzielenie z 40 skanów D2](raw.json) dało 519 obiektów. Uporządkowano je na podstawie samych nowych obrysów. Dopiero po ustaleniu kolejności użyto ciemności nadruku w kolejnych wierszach do rozpoznania obiektów wśród 507 pasków referencyjnych. Wymagano wzajemnego najlepszego dopasowania, korelacji powyżej 0,65 i przewagi nad drugim wynikiem powyżej 0,10. Identyfikację uzyskało 468 obiektów. To automatyczna kontrola pośrednia z możliwością pomyłki.
3. Na 435 parach, dla których rozpoznano oba paski, było 419 trafień, czyli 96,32%. Względem wszystkich 487 par udział potwierdzonych trafień to **86,04%**. Stwierdzono 16 błędów i 52 połączenia bez rozstrzygnięcia. Wyboru łatwiejszych do rozpoznania pasków nie można wykluczyć. Skany D2 są tymi samymi dokumentami co w próbie technicznej.

## Znaczenie dla hipotezy

Dane wspierają dopasowanie dwóch stron wspólnego cięcia. Nie rozstrzygają, czy źródłem sygnału są ostrza, wspólne odkształcenia papieru, układ na skanerze lub obróbka obrazu. D2 i D3 mają podobną procedurę pozyskania. Nie wykazaliśmy identyfikacji egzemplarza niszczarki, pozycji noża ani skuteczności na dużej liczbie pustych pasków. D2 ma dwa paski uznane za puste, D3 żadnego. Wyniki nie dotyczą cięcia krzyżowego.

**Następny test S02b.** Przed S03 porównać dopasowanie do fizycznego sąsiada z dopasowaniem do paska o takim samym numerze na innej stronie. Uwzględnić przesunięcia przy podawaniu papieru i sprawdzić, czy wynik przewyższa podobieństwo odległych pozycji. To test powtarzalności między arkuszami. Identyfikacja maszyny pozostaje osobną próbą.

## Sprawdzenie danych wskazanych przez Adama

- **DeepRec-PR20.** W [archiwum S01c](../S01c/README.md) jest 4274 pasków. [Odtworzenie filtra](../../count_s02.py) według [kodu autorów](https://github.com/thiagopx/deeprec-pr20/blob/master/docrec/strips/strip.py) wyklucza 105 z D1, 2 z D2 i 0 z D3. [Po filtrze](counts.json) zostaje 1370 + 505 + 2292 = 4167. Archiwum zawiera też 20 wzorców D2 i wszystkie 100 plików wskazanych przez doc2image.json w D3. D1 nie ma gotowych masek.
- **[ShredBench, Findings ACL 2026](https://aclanthology.org/2026.findings-acl.1135/).** Autorzy opisują 756 dokumentów. W pobranej [wersji 41bca03](https://github.com/ythere-y/ShredBench/tree/41bca037b03a710c8117e2106003832d50c959b9) znaleziono 11 JPG w data_8 i 10 tekstów w my_dataset. Wspólne identyfikatory to news_008, news_031 i news_041. Katalog zawiera też kod generatora. Nie znaleziono pełnych wariantów 12 i 16. Symulacje przydadzą się do oceny odtworzonej treści. Nie stanowią dowodu o mechanice niszczarki.
- **[dchaplinsky/unshred](https://github.com/dchaplinsky/unshred)** zawiera wycinek pierwszego zadania DARPA. S01c ma pełny skan. Nie zliczamy wycinka jako nowego dokumentu.
- **[nikola-rahman/unshredder](https://github.com/nikola-rahman/unshredder)** opisuje symulację z PDF i składanie pionowych pasków z korektą operatora. To kandydat do oddzielnego porównania. Nie uruchamialiśmy jego modelu. Metryka liczby korekt człowieka nie jest porównywalna z liczbą automatycznie odtworzonych sąsiedztw.

## Odtworzenie wyników

Python z NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0 i OpenCV 5.1.0. Z katalogu głównego po pobraniu archiwum zgodnie z S01c wykonaj poniższe polecenia. Czasy mogą się różnić.

```sh
python -m pip install -r requirements.txt -r docs/S02/requirements.txt
python -m unittest discover
python count_s02.py datasets.zip
python run_s02.py datasets.zip D2
python run_s02.py datasets.zip D3
python control_s02.py datasets.zip
python raw_s02.py datasets.zip
```

**Kontrola zakresu.** Cel pozostaje bez zmian. Badamy możliwość odtworzenia kolejności na podstawie obserwowalnych śladów. Dodatkowe zbiory syntetyczne pozostają poza wynikiem S02.
