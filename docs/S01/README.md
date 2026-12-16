# S01 • Generator i kontrola pomiaru

**16.12.2026 • v0.2.0**. Przygotowano cyfrowy materiał odniesienia do testów rekonstrukcji. Etap obliczeniowy zakończony. Fizyczny pomiar pozostaje otwarty.

## Odtworzenie wyniku

Python 3.10+ i Pillow. W katalogu głównym repozytorium wykonaj kolejno poniższe polecenia. Każde uruchomienie generatora wymaga nowego katalogu wyjściowego, żeby nie nadpisać wyników.

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python check_s01.py
python repaper.py proba --mode staggered --columns 50 --rows 24 --seed 713
python repaper.py dokumenty strona1.png strona2.png --mode grid --seed 414
```

Ostatni przykład wymaga dwóch własnych obrazów. Bez plików wejściowych generator tworzy białą kartkę 1050 × 1485 pikseli. Skrypt kontrolny używa 1050 × 1488 pikseli, aby wyeliminować różnice wynikające z zaokrąglania. Parametry opisują liczby kolumn i rzędów. W trybie strips cięcia poziome są pomijane. Tryb grid tnie regularnie, a staggered przesuwa cięcia w co drugiej kolumnie o połowę wysokości fragmentu. Zachowujemy także krótsze fragmenty brzegowe.

## Wynik kontrolny

| Wariant | Ścinki | Różne zawartości PNG | Połączenia w prawo | Połączenia w dół | K95 w prawo ze znanymi odpowiedziami |
|---|---:|---:|---:|---:|---:|
| Paski | 50 | 1 | 49 | 0 | 1 |
| Regularne cięcia | 1200 | 1 | 1176 | 1150 | 1 |
| Przesunięte cięcia | 1225 | 2 | 2352 | 1175 | 2 |

[Wyniki w JSON](results.json) • [Skrypt pomiaru](../../check_s01.py) • [Testy](../../test_repaper.py)

W każdym wariancie po ponownym ułożeniu **według zapisanych współrzędnych** uzyskano pełną zgodność pikseli RGB ze źródłem. Dodatkowy test na obrazach z niejednorodną treścią sprawdza zamianę fragmentów. To sprawdzian poprawności generatora. Nie mierzono jeszcze skuteczności samodzielnego składania.

## Jak odczytać wyniki

K95 to minimalna liczba kandydatów na jeden ścinek wystarczająca do zachowania 95% rzeczywistych połączeń w danym kierunku, obliczona osobno dla każdej strony. Przy przesuniętych cięciach lista ograniczona do jednego sąsiada z prawej strony pozwala wskazać najwyżej 1200 z 2352 połączeń (51,0%). Nawet idealny algorytm potrzebuje tu dwóch miejsc. Dla tej geometrii należy więc porównywać metody na tych samych ścinkach. Brak kontaktu w danym kierunku wyklucza stronę z pomiaru. Jeśli ranking traci za wiele połączeń, funkcja k95 zwraca None.

Algorytm badany otrzymuje wyłącznie zawartość input/ w losowej kolejności. Generator zapisuje w truth.json rozmiary stron, sumy SHA-256 pikseli, prostokąty w konwencji [x0, y0, x1, y1) oraz połączenia w formacie [źródło, sąsiad, kierunek, długość wspólnej granicy w pikselach]. Stykanie się narożnikami nie tworzy połączenia. Wiele stron trafia do jednej puli. Funkcja k95 przyjmuje słownik przypisujący identyfikatorowi źródła uporządkowaną listę identyfikatorów kandydatów, bez rozszerzeń plików.

## Ograniczenia i próba fizyczna

- Test zerowy na regularnej pustej kartce potwierdza identyczność rastrów i metadanych. Wariant przesunięty ujawnia dwie długości. Trzeba osobno raportować wyniki dla środka i krawędzi arkusza.
- Identyfikatory są permutacją odtwarzalną z ziarna. W próbie ślepej użyć prywatnego, nowego ziarna i przed przekazaniem ścinków ponownie losowo zmienić nazwy z zachowaniem mapy u oceniającego. Nie udostępniać pliku odpowiedzi, nazwy strony ani kolejności podania. Przykładowe ziarna służą wyłącznie do odtwarzania testu.
- Symulacja zakłada znaną orientację, idealne prostokąty i brak strat papieru. Nie symuluje mikrowgnieceń, włókien, deformacji ani błędów skanera. Dowolny zysk na takim materiale nie potwierdza hipotezy o odcisku mechanicznym.
- [DocDataset autorstwa Liang i Li](https://people.tamu.edu/~xinli/DocReassembly/index.html) zawiera według opisu trzy zestawy rzeczywistych pasków. Opis nie potwierdza etykiet mechanizmu. Nie włączono tych danych do wyników S01.
- Próba S01b ma zweryfikować jakość etykiet na rzeczywistym materiale. Rejestrujemy orientację wejściową, rozmiar, sesję, rodzaj papieru i anonimowy identyfikator urządzenia. Zachowujemy powtórne skany po obrocie. Kartka i wszystkie jej skany należą do jednego podzbioru. Na model nie może trafiać strona z oznaczeniami kontrolnymi. Szczegółowy protokół pozostaje w dokumentacji wewnętrznej.

Kontrola zakresu potwierdza zgodność z celem odtwarzania fizycznych dokumentów. S01 wprowadza narzędzie pomiarowe bez zmian w wynikach S00.
