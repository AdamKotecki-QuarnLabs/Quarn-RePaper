# S09 • Wirtualna niszczarka • v0.10.0

17.12.2026. Generator dostarcza znane położenie każdego piksela, obroty i prawidłowe styki. Służy do prób inżynierskich i przygotowania danych treningowych. Wszystkie wytworzone przykłady mają oznaczenie synthetic. Do oceny końcowej pozostają wymagane rzeczywiste ścinki z odpowiadającymi im oryginałami. S08i pozostaje punktem odniesienia, wynik AI z S08l jest wycofany.

## Użycie na własnej stronie

Potrzebne są Python 3.11 lub 3.12 oraz NumPy, Pillow, SciPy i OpenCV. Polecenia z katalogu głównego repozytorium lub pakietu samodzielnego. Wybierz obraz RGB, np. nieprzezroczysty PNG, JPEG lub pojedynczą stronę TIFF. Rozdzielczość dotyczy obrazu wejściowego. Wynik będzie w nowym katalogu. Ziarno powtarza geometrię w tym samym środowisku.

```sh
python -m pip install numpy scipy pillow opencv-python-headless
python shred_s09.py strona.png czyste --dpi 300 --profile darpa --angle 0.6 --seed 42
python shred_s09.py strona.png uszkodzone --dpi 300 --profile darpa --angle 0.6 --seed 42 --chip 0.15 --missing 0.04 --scan
```

- **input/** zawiera wymieszane ścinki w PNG z maską przezroczystości, obrócone o wielokrotność 90°. Tylko ten katalog przekazujemy algorytmowi. Zerujemy ukryte wartości RGB, nazwy są losowe i nie zawierają pozycji. Czas modyfikacji plików jest stały.
- **private/** pozostaje u oceniającego. source.png jest obrazem po uwzględnieniu orientacji i konwersji do RGB, owners.npy mapą właścicieli, key.json kluczem, a status.png mapą o wartościach 0 dla papieru widocznego, 1 dla ubytku i 2 dla utraconego ścinka. Stan utraty ma pierwszeństwo. Widoczny kolor może zostać zmieniony przez symulację skanowania.
- Współrzędne x, y dotyczą lewego górnego rogu wycinka przed obrotem. Numer właściciela to pozycja w tablicy parts od 1. Aby odwrócić obrót, wykonaj np.rot90(png, -ccw90). W contacts.csv są oddzielnie kontakty pierwotne i zachowane, z liczbą styków pikseli. Oś x oznacza sąsiedztwo z lewej do prawej, y z góry na dół. Nierówna krawędź może dać styki obu typów. Nie liczymy kontaktu samym rogiem.
- Każde uruchomienie odczytuje zapisane pliki i sprawdza pokrycie, zgodność z mapą i brak kolizji. Pełny test koloru dotyczy trybu bez skanowania. Parametr --chip określa prawdopodobieństwo utraty piksela w warstwie przy wewnętrznym cięciu, --missing utraty całego elementu. --scan dodaje rozmycie i szum do zachowanych pikseli. --straight wyłącza nierówności. Dla prostych prostokątów użyj kąta 0.
- Surowy materiał i klucz trzeba chronić tak samo jak dokument wejściowy. Przykład ze stałym ziarnem służy wyłącznie do demonstracji. Do uczenia losuj osobne ziarna, trzymaj je poza wejściem, rozdzielaj dane na poziomie dokumentów przed symulacją. Inaczej te same układy i nazwy mogą się powtarzać.

## Profile i ograniczenia

| Parametr | Podstawa | Co pozostaje założeniem |
|---|---|---|
| darpa | 112 dłuższych obiektów z Puzzle 1. Mediana szerokości 4,572 mm, wysokości obwiedni 27,813 mm | Model urządzenia nieznany. Kształt końców i zależności między nożami przybliżone. |
| d2 | Mediana 7,112 mm z 507 masek D2 na skanach 300 dpi | To szerokość obrazu maski, bez ustalenia rozstawu fizycznych ostrzy. |
| cross38 | 4 × 38 mm, wymiary zbliżone do Fellowes 99Ci | Przebieg cięć niezweryfikowany dla tego urządzenia. |
| micro12 | 2 × 12 mm, wymiary Fellowes LX201 | Brak kalibracji kształtu na realnym egzemplarzu. |

Wspólne linie pionowe tną stronę na pasy. Przesunięte między kolumnami cięcia poprzeczne są dzielone przez sąsiednie fragmenty. Każdy piksel otrzymuje jednego właściciela. Nieciągłe drobiny dostają osobne identyfikatory. Do profilu DARPA losujemy parametry z pięciu kwantyli każdej cechy. Rozstaw cięć poprzecznych uwzględnia dodatkową wysokość poszarpanych końców. Kąt podawania jest przybliżony. Nie symulujemy dynamiki przekładni, zagięć 3D, pyłu, rodzaju papieru ani wydruku. Obserwowane nierówności obejmują działanie noży, skanera oraz segmentacji.

## Wyniki

[Plan](protocol.md) · [Parametry](fit.json) · [Pomiary](shapes.csv) · [Porównanie](metrics.csv) · [Kontrola zapisu i odczytu](audit.csv) · [Sumy kontrolne](locked.sha256)

Próbę wykonano dla pięciu losowań w rozdzielczości 400 dpi. Użyto tej samej procedury prostowania i wyboru co w S08l.2. Dodatkowo pominięto obiekty o wysokości do 360 px. Wybrano 43 obrysy kontrolne DARPA, 727 symulowanych i 762 prostokąty. Spośród wewnętrznych obiektów symulacji odpadły 33. W pierwszym uruchomieniu próba prostowania pojedynczego piksela zakończyła się błędem przed oceną. Zachowano pierwotny skrypt assess_first.py.txt. Poprawka wlicza taki obiekt do pominiętych przed wyliczeniem osi. Parametry pozostały zamrożone.

| Odległość rozkładów od skanu w mm, mniej to lepiej | Prostokąty | Profil DARPA |
|---|---:|---:|
| Szerokość | 0,126 | 0,049 |
| Wysokość obwiedni | 1,554 | 0,462 |
| Odchylenie długiej krawędzi od prostej | 0,184 | 0,044 |
| Nierówność krótkiego końca | 1,117 | 0,119 |

Porównanie dotyczy cech użytych przy kalibracji, w obrębie jednego, wcześniej oglądanego skanu. Kontrola prostokątna ma ten sam rozstaw, przez co jej obwiednia jest niższa od obwiedni z nierównymi końcami. Wymaga uzupełnienia o kontrolę z wyrównanymi wymiarami. Nie mierzyliśmy zgodności sąsiednich obrysów w fizycznej parze ani zdolności rozpoznawania prawdziwych liter.

W każdej z czterech prób bez strat na wzorcu D2/D001 odtworzono według klucza dokładnie 8 316 000 pikseli RGB. Przy kącie 0,6° powstało 41, 446, 2595 i 570 fragmentów odpowiednio dla d2, cross38, micro12 i darpa. Z tego 9, 11, 13 i 34 miały mniej niż 1 mm². Nie jest to prognoza liczby ścinków fizycznej maszyny. Dla profilu DARPA z parametrami testowymi ubytków utracono 24 całe fragmenty (333 613 px) oraz 68 723 piksele przy krawędziach. Włączenie skanowania zachowało rozmieszczenie ubytków. Bez symulacji skanera zachowane barwy pozostały identyczne.

## Powtórzenie w pełnym repozytorium

Po przygotowaniu źródeł jak w [S08l.2](../S08l2/README.md), z katalogiem darpa zawierającym skan i regiony, wykonaj w kopii roboczej poniższe polecenia. Do raportu potrzebne są dodatkowo ReportLab i czcionki Inter wskazane w skrypcie. Pliki źródłowe dokumentów i gotowy podgląd zawierający D001 nie są publikowane w repozytorium.

```sh
python profile_s09.py darpa archive8i.zip
python assess_s09.py geometry darpa
python assess_s09.py page archive8i.zip batch
python viewer_s09.py batch RePaper_S09.html
mkdir -p output
python report_s09.py darpa batch output
python -m unittest discover
```

Podgląd HTML pokazuje zapisane cztery mapy dla ziarna 42. Po wczytaniu własnego obrazu przeglądarka dopasowuje go do tej samej powierzchni. Suwak dodaje odstępy jedynie w podglądzie. Nowe mapy i osobne PNG tworzy skrypt Python.

Źródła obejmują [DARPA i DeepRec](../S01c/README.md), [opis maszyn D1 i D2](https://arxiv.org/abs/2007.00779), [Fellowes 99Ci](https://apps.fellowes.com/promos/Resource-Center-Basics-Group/inner_links/shredders/materials/Sell%20Sheet-Powershred%2099Ci.pdf), [Fellowes LX201](https://assets.fellowes.com/manuals/LX201_LX30M_LX211_LX31M_LX221_411555_REVD_24L_101323_SinglePages.pdf). [DocShred](https://huggingface.co/datasets/kishor1123/DocShred) był punktem odniesienia koncepcyjnym. Nie importujemy kodu ani wygenerowanych przez niego danych.
