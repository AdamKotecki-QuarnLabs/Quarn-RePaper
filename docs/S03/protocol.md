# S03 • Plan przed oceną rankingu

Badamy prawy brzeg przy znanej stronie, orientacji i typie siatki. Używamy tylko rzeczywistych obrysów z D2 (próba techniczna) i D3 (próba główna). Drugie cięcie jest wirtualne. Nie symulujemy działania zęba na końcach. Nie mierzymy sąsiedztw góra–dół, bo skan pasków nie zawiera prawdziwych krawędzi poprzecznych.

## Przygotowanie

1. Obrys z S02, próbka co 4 piksele. Przy deklarowanych 300 dpi to ok. 0,339 mm. Rozważamy długości 4, 6, 8, 12, 16, 20, 24, 28, 32 i 40 mm zaokrąglone do najbliższej parzystej liczby próbek.
2. Skanowane paski zaczynają się na różnych wysokościach. Przed symulacją szacujemy ich względne przesunięcie na osobnym górnym odcinku 200 próbek przy znanej kolejności i zakresie ±40 próbek. Sumujemy przesunięcia wzdłuż strony. Ocena startuje poniżej tego odcinka. Kontrola dostępnego miejsca przed pomiarem wykazała co najmniej 432 wspólne próbki. Wykorzystamy środkowe 426 z pozostałej części. Niezależne dopasowanie na dolnym odcinku dawało różnicę do 2 próbek względem górnego dla średnio 83% styków na stronę D3. To diagnostyka geometrii, nie przyjmujemy idealnego wyrównania.
3. Wariant regularny ma pełne wiersze długości L. W przesuniętym co druga kolumna zaczyna się o pół L później. Oba warianty mają jednakową liczbę pełnych fragmentów w kolumnie, maksymalną dla siatki przesuniętej. Odrzucamy niepełne końce, identycznie ograniczamy zakres w obu wariantach.

## Próby i kryteria

- Bierzemy jeden środkowy fragment w każdej kolumnie oprócz ostatniej. W siatce regularnej mamy jedno pytanie o prawą stronę, w przesuniętej dwa pytania, osobne dla górnego i dolnego styku. Wynik główny to procent wszystkich tych kontaktów z właściwym sąsiadem na pierwszym miejscu. Przy przesunięciu oceniamy też, czy oba wskazania są jednocześnie poprawne.
- Dwie pule. W pełnej szukamy pośród wszystkich pełnych fragmentów wybranego obszaru strony, z wyjątkiem pytającego. W stałej ograniczamy wyszukiwanie do trzech środkowych wierszy każdej kolumny. Liczba możliwości w stałej puli jest taka sama dla wszystkich długości na danej stronie. Nie porównujemy wyłącznie kandydatów z właściwej kolumny.
- Ocena dostaje same profile w losowej kolejności. Porównujemy pełne boki lub odpowiednie połówki, usuwając trend liniowy. Maksymalizujemy iloczyn skalarny po normalizacji przy przesunięciu do jednej piątej styku, maksymalnie 6 próbek. Bez zawijania i bez dodatkowych pikseli spoza badanego odcinka. Remisy rozstrzyga niezależna permutacja kandydatów. Nie wykorzystujemy nagłówków plików, druku ani OCR.
- Raportujemy pierwsze miejsce, pierwszą piątkę, najmniejsze K zachowujące 95% kontaktów w zbiorze i przedział 95% z 5000 losowań całych stron. Próg opisowy użyteczności pierwszego wskazania to 50%. Nie ekstrapolujemy poza zbadane długości. Kontrola czułości powtarza ranking pełnej puli bez korekty początków pasków.
- Kontrola DARPA obejmuje sprawdzenie plików i orientacyjnych długości obiektów na fizycznym skanie. Brak niezależnego klucza położeń wyklucza liczenie trafności połączeń na tym skanie.
