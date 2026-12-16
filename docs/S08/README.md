# S08 • Wymieszane kartki i brakujące fragmenty

16 grudnia 2026 · v0.9.0 · [Plan główny](protocol.md) · [Dodatkowe kontrole](transfer_plan.md) · [Archiwum i jego pochodzenie](../S01c/README.md)

**Decyzja.** Przyjmujemy próg korelacji 0,50 jako punkt odniesienia dla pasków i wymagamy drugiej drogi między ścinkami przy ostrożnym eksporcie grup dwustronnych. Obie metody spełniły kryteria główne. Na binarnych skanach D3 druga metoda zwraca za mało połączeń, by przejść do końcowej walidacji. S08b sprawdzi, czy obraz z szerszego otoczenia brzegu pozwoli połączyć więcej takich grup bez dodatkowych pomyłek.

## Jak czytać wyniki

Usuwamy całe elementy po wyznaczeniu klucza. Dla każdej strony losujemy jeden porządek usuwania. Porównujemy te same elementy z osobna i w mieszance. Wartość 10% oznacza zaokrąglenie na poziomie kartki. Algorytm dostaje anonimowe fragmenty w pionie. Klucz oceny, numery stron i liczby braków pozostają poza obliczaniem dopasowań. Wstępnie obliczone koszty każdej pary zależą tylko od tych dwóch elementów. Wybór sąsiadów zawsze odbywa się po usunięciu niedostępnych kandydatów.

- Pokrycie to liczba poprawnych połączeń podzielona przez liczbę prawdziwych styków między zachowanymi fragmentami. Precyzję liczymy wśród zwróconych styków.
- Przy luce badamy krawędź zachowanego fragmentu, którego sąsiada usunięto. Jeśli nic do niej nie dołączono, liczymy poprawną odmowę. Pomijamy zewnętrzne brzegi i styki dwóch usuniętych elementów. Samo wstrzymanie połączenia nie dowodzi rozpoznania przyczyny. Wartości dla wszystkich prób sumujemy po stykach.
- Każdy styk w gotowej grupie podlega ocenie, nawet jeśli wynika wyłącznie z geometrii. Zmiana strony całej grupy jest dopuszczalna. Zdjęcia obu stron tego samego fragmentu pozostają powiązane. Liczba czystych fragmentów w CSV (clean4) uwzględnia wyłącznie grupy co najmniej czteroelementowe bez żadnego błędu.

## Prawdziwe paski z niszczarki

D3 to 100 kartek, D2 to 20. W każdej puli mieszamy paski z 10 kartek. Wykorzystujemy wyłącznie maski, po 600 próbek obrysu ze środka każdego paska według S02b. Dwa brzegi muszą jednoznacznie wskazać siebie nawzajem. Odrzucamy połączenie zamykające cykl w liniowym łańcuchu. Wariant ostrożny wymaga dodatkowo korelacji co najmniej 0,50.

| Zbiór i warunek | Poprawne / dostępne | Obca kartka | Błąd na własnej kartce | Odmowy przy ubytku |
|---|---:|---:|---:|---:|
| D3 bez usuwania, próg | 1637 / 2192 | 0 | 2 | — |
| D3 10%, bez progu | 1671 / 1808 | 6 | 2 | 363 / 371 |
| **D3 10%, próg** | **1357 / 1808** | **0** | **1** | **370 / 371** |
| D3 20%, próg | 1025 / 1382 | 0 | 1 | 745 / 746 |
| D2 10%, bez progu | 339 / 392 | 2 | 0 | 93 / 93 |
| D2 10%, próg | 290 / 392 | 2 | 0 | 93 / 93 |

W głównej próbie D3 usunięto 208 z 2292 pasków (9,08%). Pokrycie wyniosło 75,06%, precyzja 99,93%, poprawne odmowy 99,73%. Odrzuciliśmy 314 prawidłowych styków i 7 pomyłek. Bez mieszania próg dał taki sam bilans na D3. Bez ubytków w mieszankach D3 uzyskaliśmy jeden kompletny łańcuch przy progu i 15 bez progu. To cena za ostrożność na poziomie całego dokumentu.

W D2 z progiem oba błędy wychodzą z ostatniego paska. D019/24 wskazał D002/1, a D003/28 wskazał D014/16. Miara odmowy przy luce nie obejmuje ani jednego z tych zewnętrznych brzegów.

**Dodatkowo po wynikach.** Zamiana stałego progu na przewagę ponad 0,10 nad drugim wyborem po obu stronach dała 1554 / 1808 poprawnych styków D3 (85,95%) przy jednym błędzie i 310 / 392 D2 przy jednym błędzie. W jednej puli wszystkich 100 stron D3 przy tych samych brakach reguła przewagi dała 1469 trafień i jeden błąd. Stały próg dał 1357 trafień i jeden błąd. Są to powtórzenia na tych samych stronach. Reguła przewagi pozostaje wariantem badawczym.

[Wszystkie pule](strips.csv) · [Sumy](strips.json) · [Większe pule](stress.json) · [Błędy przy progu](gate_errors.csv)

### D049 • możliwa zamiana numerów 20 i 21

W D3 jedyny błąd z progiem przy 10% ubytków to 21 → 20. Usunięto paski 13 i 22. Zgodnie z numeracją pozycja za 21 powinna być pusta. Po wyniku sprawdziliśmy wnętrza pasków 18–22 względem obrazu z doc2image.json. W każdym z czterech przedziałów wysokości dopasowaliśmy sam nadruk, bez krawędzi, przez znormalizowaną korelację w zakresie skali 90–106%, a następnie 90–114%, ponieważ najlepsze dopasowanie często wypadało na granicy. W szerszym zakresie środki wycinków paska 21 wypadają 101, 88 i 93 piksele na lewo od paska 20 w pierwszych trzech częściach. Czwarta dała słabe dopasowania. Trzy górne części wskazują kolejność 18, 19, 21, 20, 22. Pozostawiliśmy numerację źródłową we wszystkich wynikach. [Pomiary](D049.csv) · [Kod kontroli](../../audit_s08.py)

## Cyfrowe ścinki dwustronne

Każda czwórka skanów tworzy dwie sztuczne kartki. Z każdej usuwamy 21 z 209 pól. D2 obejmuje 5 mieszanin, D3 kolejne 25. D3 to binarne pliki z katalogu cdip przeskalowane do wspólnego rozmiaru 1710 × 2200 metodą najbliższego sąsiada. W S07b używaliśmy do tego zadania tylko D2. Różnice w treści i skalowaniu nie pozwalają przypisać spadku jednej przyczynie.

| Wariant przy 10% braków | Poprawne / dostępne | Obce | Własne błędne | Odmowy przy ubytku | Ścinki w czystych grupach ≥4 |
|---|---:|---:|---:|---:|---:|
| D2 grupy S07b | 2722 / 3142 | 3 | 37 | 671 / 703 | 857 / 1880 |
| D2 z kontrolą | 1967 / 3142 | 0 | 2 | 701 / 703 | 1271 / 1880 |
| D3 grupy S07b | 7348 / 15 712 | 45 | 144 | 3367 / 3485 | 3636 / 9400 |
| D3 z kontrolą | 3004 / 15 712 | 0 | 0 | 3485 / 3485 | 2279 / 9400 |

Usuwamy styki, bez których nie ma drugiej drogi łączącej oba fragmenty przez pozostałe przyjęte połączenia. Wyznaczamy grupy ponownie. W D2 odsetek odzyskanych połączeń spada z 86,63% do 62,60%, lecz więcej ścinków trafia do całkowicie bezbłędnych grup. W D3 pozostaje tylko 19,12% styków. Bez mieszania przy tym samym poziomie braków uzyskujemy 2127 poprawnych styków w D2 i 3266 w D3 po kontroli. Nawet przy pełnych pojedynczych kartkach D3 właściwy algorytm S07b odmówił 50 razy na 50 z powodu przekroczenia limitu 12 grup. Do końcowej kontroli stabilności nie dotarła żadna strona.

[D2](duplex.csv) · [Sumy D2](duplex.json) · [D3](binary.csv) · [Sumy D3](binary.json) · [Pełne D3](full.csv) · [Kontrola obrazów](exports.json)

## Uruchomienie bez klucza

```bash
python link_s08.py /path/masks /path/new_result.json
python duplex_s08.py /path/paired.npy /path/new_folder
```

- Paski wymagają katalogu co najmniej dwóch pionowych masek NPY z binarnym obrysem, po jednej na pasek. Po odcięciu końców potrzebne jest co najmniej 2400 wierszy. JSON zawiera nazwy i skróty plików, indeksy łańcuchów od zera oraz korelacje. Wynik może zawierać wiele oddzielnych grup tej samej kartki.
- Ścinki wymagają tablicy uint8 (n, 2, wysokość, szerokość) w skali szarości. Obrazy w pionie. Wymiary kartki ograniczono do 11 × 19 pól. Plik audit.json zawiera wszystkie grupy, współrzędne względne, połączenia i skróty SHA-256. Numer obrazu to 2 × indeks fragmentu + indeks strony, od zera. Każda grupa rozmiaru ≥4 otrzymuje dwa pliki PNG. Przezroczyste pola mogą należeć do innej grupy lub do brakującego fragmentu. Nie przypisujemy im treści.

Na pięciu mieszaninach D2 po usunięciu 21 pól z kartki sprawdziliśmy 80 obrazów. Wszystkie 2550 widocznych stron ścinków zgadzają się z wejściem piksel po pikselu. 1072 niewypełnione pola w obu widokach pozostały przezroczyste. Test sprawdza pochodzenie pikseli nawet w błędnie ustawionej grupie.

## Odtworzenie eksperymentów

Archiwum z [S01c](../S01c/README.md) pod nazwą ../datasets.zip. Uruchomić w katalogu repozytorium z zależnościami requirements.txt. Katalog eksportu musi być nowy.

```bash
export OPENBLAS_NUM_THREADS=1
python -m unittest discover
mkdir -p ../rep8
for stage in run strips transfer stress audit; do
  python ${stage}_s08.py ../datasets.zip ../rep8 || exit 1
done
python verify_s08.py ../datasets.zip ../out8 > ../rep8/exports.json
for file in ../rep8/*; do cmp "$file" "docs/S08/${file##*/}" || exit 1; done
```

87 testów przeszło. Powtórzenie dało identyczne CSV, JSON oraz obrazy. Dzienniki przypisania fragmentów i przykład dwustronny pozostają w prywatnej kopii.

## Kontrola zakresu

Zachowaliśmy S00–S07b i możliwość powiązania widocznego obrazu ze źródłem. Sprawdziliśmy częściowe grupowanie przy brakach i wstrzymanie błędnych połączeń. Nie umiemy jeszcze niezawodnie przypisać wszystkich grup do kartek ani odróżnić braku od niepewności. Fizyczne paski świadczą o dopasowaniu brzegów wspólnego cięcia. Test nie rozpoznaje egzemplarza niszczarki. S09 nadal wymaga niezależnego materiału z rzeczywistego cięcia poprzecznego.
