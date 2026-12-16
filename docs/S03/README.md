# S03 • Długość styku i wybór sąsiada

16 grudnia 2026 · v0.4.0 · [Plan głównej próby](protocol.md) · [Dane](../S01c/README.md)

**Wniosek.** W próbie D3 przy ścinkach o nominalnej długości 28 mm sam obrys wskazywał właściwy prawy kontakt w 62,5% prób dla równych cięć i w 38,3% dla przesuniętych o pół długości. W drugim układzie każdy z dwóch sąsiadów ma ze ścinkiem tylko około 14 mm wspólnego brzegu. Uwzględnienie nadruku zwiększyło tam trafność pojedynczego styku do 43,0%. Obu sąsiadów na raz wskazano poprawnie dla 508 z 2192 ścinków (23,2%).

Badanie łączy fizyczne cięcia wzdłużne z symulacją poprzecznego podziału. Nie wykazaliśmy takiej skuteczności na rzeczywistej niszczarce krzyżowej. Nie odtworzyliśmy całych stron.

## Wynik główny na 100 stronach D3

Każde pole procentowe mierzy udział właściwych pierwszych wskazań dla pojedynczego styku. Dla każdej długości oceniliśmy 2192 styki w regularnym układzie i 4384 w przesuniętym. Jedna próbka obrysu odpowiada 4 pikselom przy deklarowanych 300 dpi. Wartości długości w tabeli są nominalne. Dokładne zaokrąglenia zawiera pole geometry w plikach wynikowych.

| Długość ścinka | Kandydaci, mediana | Obrys, równe | Obrys, przesunięte | Obrys i nadruk, równe | Obrys i nadruk, przesunięte |
|---:|---:|---:|---:|---:|---:|
| 4 mm | 804 | 1,09% | 0,14% | 3,01% | 0,82% |
| 6 mm | 528 | 4,29% | 0,78% | 8,30% | 1,96% |
| 8 mm | 390 | 9,49% | 1,76% | 15,01% | 4,22% |
| 12 mm | 252 | 23,59% | 6,98% | 28,15% | 11,22% |
| 16 mm | 183 | 36,77% | 14,01% | 40,97% | 19,39% |
| 20 mm | 137 | 47,72% | 23,54% | 49,50% | 28,67% |
| 24 mm | 114 | 53,88% | 28,99% | 56,25% | 34,69% |
| 28 mm | 91 | 62,50% | 38,28% | 62,00% | 42,95% |
| 32 mm | 91 | 65,33% | 43,48% | 66,06% | 47,83% |
| 40 mm | 68 | 69,34% | 52,40% | 70,30% | 56,32% |

Pierwsze z badanych długości, dla których sam obrys przekracza 50%, to 24 mm przy równych cięciach (53,88%, przedział 95% 51,66–56,14%) oraz 40 mm przy przesuniętych (52,40%, 50,52–54,27%). W drugiej próbie wspólna krawędź ma tylko 20 mm. To progi opisowe w tej symulacji. Różnią się również rozmiary puli. Nie ma podstaw do ogólnej reguły o minimalnym rozmiarze fizycznego ścinka.

## Co kontrolowaliśmy

- **Liczbę kandydatów.** W wariancie fixed porównujemy tylko trzy środkowe rzędy na każdej stronie. Dla D3 nawet w tej stałej puli trafność samych obrysów przy równych cięciach spadła z 69,34% dla 40 mm do 6,80% dla 4 mm. Krótki styk jest osobnym problemem. Pełna pula (full) obejmuje wszystkie pełnowymiarowe ścinki z badanego wycinka jednej strony. Pytany ścinek jest wykluczony.
- **Przesunięcie pionowe.** Przed podziałem przybliżyliśmy wysokość pasków, korzystając ze znanej oryginalnej kolejności w osobnym fragmencie kalibracyjnym. Na 28 mm bez tej korekty (unaligned) trafność D3 wyniosła 63,73% i 36,79% wobec 62,50% i 38,28% po korekcie. Nie znamy dokładnego wyrównania pasków w skanie. Wirtualna siatka wyznacza klucz, a odkształcenia papieru i niedokładność wyrównania mogą zaniżać zgodność.
- **Wybór kandydatów.** Profile są przetasowane. Ocena nie widzi strony, nazw, wierszy ani numeru kolumny. Zna orientację i geometrię podziału. Dla górnego i dolnego styku wykonuje dwa niezależne wyszukania po odpowiednich połówkach. Błędne wskazania mogą się powtarzać. Nie stosujemy globalnego warunku unikalności. Nie ma tu brakujących elementów ani odmowy dopasowania.
- **Powtarzalność.** Próba techniczna D2 objęła 20 stron i 507 pasków. Przy 28 mm dla obrysów dała 59,55% i 36,45%. W D3 użyliśmy wszystkich 2292 pasków. Drugie uruchomienie głównego pomiaru na obu zbiorach dało identyczne pliki. 95% przedziały z 5000 losowań stron ze zwracaniem dotyczą zmienności stron w danym zbiorze. D2 i D3 wykorzystywano wcześniej. Nie są niezależnymi testami na nowych maszynach. Długości i warianty na tych samych stronach nie są niezależnymi zbiorami.

## Dodatkowy pomiar z nadrukiem

Po poznaniu wyniku głównego sprawdziliśmy sygnał druku z tego samego pasa 3–10 pikseli przy brzegu co w S02. Oceniamy średnią zgodności obrysu i ciemności przy wspólnym przesunięciu pionowym. To metoda bez OCR. Kanał druku korzysta z maski do lokalizacji. Porównanie jest sparowane po stronach. Dodatkowy skrypt weryfikuje powtórzenie wyników samego obrysu.

Dla 28 mm i przesuniętych cięć odnotowano wzrost o 4,68 punktu procentowego (przedział 95% 2,64–6,70). Dla równych cięć zmiana wyniosła −0,50 punktu (−2,77 do +1,96). Nadruk nie pomaga jednakowo. W przesuniętym układzie właściwy sąsiad trafił do pierwszej piątki w 65,01% prób. Aby utrzymać 95% styków w całym zbiorze, trzeba zachować do 63 kandydatów na styk. Przy medianie 91 kandydatów to wciąż duży koszt dla późniejszego składania. Pole k95_pool mierzy próg łącznie dla całej próby. S01 liczył K95 osobno dla stron.

## Fizyczne ścinki DARPA

[Kontrola S01c](darpa.json) potwierdziła zgodność kanałów RGB 219 wycinków z oryginalnym skanem 400 dpi, liczby pikseli i brak nakładania masek. Dla 213 obszarów po wyłączeniu sześciu wcześniej oznaczonych do sprawdzenia zmierzyliśmy rozpiętość wzdłuż głównej osi maski. Mediana to 27,42 mm, a 10. i 90. percentyl to 11,25 i 29,25 mm. Długość obszaru nie wyznacza długości kontaktu. Nie jest to ręcznie potwierdzony podział na pojedyncze ścinki. Brak klucza położeń. Nie użyliśmy tych danych do oceny trafności. Ponowne wydzielenie z pełnego PNG dało identyczny raport.

## Odtworzenie

[Obrysy D2](D2.json) · [Obrysy D3](D3.json) · [Nadruk D2](ink_D2.json) · [Nadruk D3](ink_D3.json) · [Skrypt główny](../../run_s03.py) · [Porównanie](../../ink_s03.py) · [Kontrola skanu](../../darpa_s03.py) · [Testy](../../test_s03.py)

Z katalogu głównego po pobraniu plików według S01c. Użyto Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 i Pillow 13.0.0. Skrypty druku porównują wyniki z zatwierdzonymi plikami obrysów.

```sh
python -m pip install -r requirements.txt
python -m unittest discover
export OPENBLAS_NUM_THREADS=1
python run_s03.py datasets.zip D2
python run_s03.py datasets.zip D3
python ink_s03.py datasets.zip D2
python ink_s03.py datasets.zip D3
python darpa_s03.py darpa.png
```

## Zmiany i kontrola zakresu

Dodano odtwarzalny pomiar krótkich styków i testy zgodności ich geometrii. Kod S00–S02b pozostaje zachowany. Cel, zakres i architektura pozostają zgodne z planem. Wpływ nadruku sprawdzono wcześniej jako dodatkową metodę odniesienia do S04. OCR pozostaje w S06. Próba fizyczna S01b i ocena końcowa S09 pozostają otwarte. W S04 porównamy model uczony z obiema metodami prostymi na tych samych odłożonych stronach. Podział na strony musi poprzedzać utworzenie okien treningowych.
