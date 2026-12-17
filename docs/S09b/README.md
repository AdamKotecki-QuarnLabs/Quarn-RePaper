# S09b • Krawędzie pasków i zdjęcia z obu stron

## Który pasek był obok?

Wykorzystaliśmy [te same okna S09a](../S09a/README.md) z fizycznych pasków DeepRec. Uczenie od zera wyłącznie na D2, 2415 przykładów z 19 stron bez D002. Na D3 oceniliśmy 1045 styków z 86 stron po wstępnym wyrównaniu. Dla każdego okna o wysokości 59 px sieć wskazywała jednego z 14–27 kandydatów z tej samej strony. Wzorzec posłużył do wcześniejszej kontroli wiarygodności lokalizacji. Każdy pasek przetwarzamy osobno. Do sieci nie trafia oryginał. Wyniki to średnie z trzech inicjalizacji sieci o tej samej architekturze. W wariancie z samym nadrukiem maska papieru nadal wyznacza miejsce pobierania próbek.

| Dane dla sieci | Poprawny pierwszy wybór | Poprawny w piątce |
|---|---:|---:|
| Obrys | 28,64% | 62,71% |
| Nadruk przy brzegu | 37,19% | 79,46% |
| Obrys i nadruk | 55,92% | 88,84% |

Dodanie nadruku do obrysu poprawiło średni wynik o 27,27 punktu procentowego. Przedział 95% z 5000 losowań całych stron wynosi od +23,58 do +30,88. Na 75 stronach wynik wzrósł, na 4 spadł, na 7 się nie zmienił. D3 używaliśmy wcześniej. Ocena dotyczy zakwalifikowanych styków po wyrównaniu. Nie określa skuteczności składania kartki ani dopasowania ścinków krzyżowych. Wagi pozostają eksperymentalne.

W dodatkowej kontroli zmieniliśmy jedynie dane wejściowe przy ocenie. Po wspólnej sztucznej deformacji obu profili pierwszy wybór był trafny w 49,86% przypadków. Po niezależnych deformacjach wynik spadł do 27,97%, poniżej 31,04% dla samego nadruku. Po przetasowaniu nadruku między kandydatami uzyskaliśmy 16,87% dla połączonych cech. To uzasadnia osobną kontrolę jakości wyrównania. Wielkość rzeczywistych zniekształceń optycznych pozostaje do zmierzenia.

[Plan przed oceną](protocol.md) · [Wyniki](metrics.csv) · [Różnice](gains.csv) · [Pozycje wszystkich odpowiedzi](ranks.csv) · [Trening](learning.csv) · [Sumy kontrolne](locked.sha256)

## Czy to ten sam ścinek po drugiej stronie szyb?

[Instrukcja stanowiska](Stanowisko.md). D2 i D3 nie dostarczają sparowanych zdjęć obu powierzchni. Osobny prototyp dopasowuje widoki A i B do znaczników ramki, a następnie porównuje pozycje i obrysy. A2 służy do ponownej kontroli. Każdy ścinek zachowuje dwa obrazy do odczytu. W przeciwieństwie do próby kalibracyjnej S01b na papierze nie potrzeba kodu.

Kontrola cyfrowa objęła 48 obrysów z DARPA Puzzle 1, symulowane puste rewersy i projekcje ramek. W układzie stałym wszystkie 48 par zgadzało się z kluczem. W trzech osobnych próbach z przesunięciem sześciu elementów o 2 mm, usunięciem sześciu lub przesunięciem sześciu na A2 każdorazowo pozostały 42 poprawne pary. Po pierwszym błędzie przy zamianie dwóch podobnych kształtów zaostrzyliśmy progi. W dodatkowej próbie z 46 celowymi podmianami system pozostawił dwie poprawne pary i jedną błędną, a dla 45 ścinków nie zaproponował pary. Pozycja może pozostać taka sama mimo zmiany obiektu. Nie akceptujemy par automatycznie.

[Próba pierwotna](tray_initial.json) · [Zmiana progu i nowa kontrola](tray_plan.md) · [Wynik cyfrowy](tray.json)

## Odtworzenie

Pracować w kopii repozytorium. Najpierw sprawdzić sumy i testy. Do przeliczenia wykorzystać archiwum DeepRec oraz katalog ai8l jak w S09a. Do testu geometrii potrzebny jest również katalog DARPA jak w S08l.2. Biblioteki z poprzednich etapów uzupełnić o PyTorch CPU, OpenCV z ArUco, ReportLab i program pdftoppm. Skrypty zapisują wyniki do docs/S09b. Do użycia opublikowanych wag pominąć polecenie fit.

```sh
sha256sum -c docs/S09b/locked.sha256
python -m unittest discover
mkdir work09b strict09b output09b
python extract_s09b.py archive8i.zip ai8l work09b
python model_s09b.py fit work09b
python model_s09b.py rank work09b
python score_s09b.py work09b
python frame_s09b.py output09b/RePaper_S09b_ramka_A4.pdf
python check_tray_s09b.py strict09b darpa
python report_s09b.py strict09b output09b
```

## S09c

Przed zdjęciami ustalić klucz do ręcznej weryfikacji na podstawie obu skanów sprzed zniszczenia. Zachować osobną kategorię ścinków niemożliwych do identyfikacji. Zmierzyć utratę elementów, błędne pary i udział odmów przy nieruchomym układzie oraz po obrocie. Sprawdzić, czy na paskach można odrzucać ryzykowne połączenia przy niedokładnym wyrównaniu. Pozostają otwarte S08l.3 z fizycznymi cięciami 2D i niezależna ocena S10.
