# S09c.2 • Trzy próby z GPT-6.3 Astra

17 grudnia 2026. Trzy osobne konteksty GPT-6.3 Astra (xhigh) bez historii projektu. Instrukcja ograniczała narzędzia do pokazywania plansz PNG. Środowisko robocze było wspólne, bez technicznej izolacji plików. W każdym zadaniu dostarczono osobne, wycięte już obiekty o dłuższej osi pionowej. Kierunek losowy. Każdy numer wskazuje obiekt w ramach swojego zadania. Nie oceniano segmentacji zdjęcia, rozpoznawania rewersu, obrotu o dowolny kąt ani rzeczywistego stosu nakładających się ścinków.

[Plan przed odpowiedziami](protocol.md) · [Wyniki maszynowe](results.json) · [Sumy kontrolne](locked.sha256)

## C • mieszanka stron

Agent nie znał liczby stron. Prawidłowo wskazał trzy, opisał różnice w wyglądzie druku, przypisał 801 z 1231 kawałków. Wszystkie 62 wiersze mają oczekiwaną długość. Nazwy grup przypisano jeden do jednego tak, aby liczba poprawnych decyzji była najwyższa. W 5000 kontrolach losowo przetasowano prawdziwe etykiety dla rozstrzygniętych elementów i za każdym razem zoptymalizowano nazwy. Mediana to 285, środkowe 95% prób od 273 do 303. Agent trafił 787 razy. Skorygowany indeks Randa (zgodność podziałów niezależnie od nazw grup, po korekcie o przypadek) wyniósł 0,949 na rozstrzygniętych elementach.

| Źródło | Grupa A | Grupa B | Grupa C | Bez decyzji | Razem |
|---|---:|---:|---:|---:|---:|
| D001 • regulamin | 268 | 0 | 1 | 144 | 413 |
| D002 • biuletyn | 0 | 2 | 306 | 97 | 405 |
| D003 • list | 0 | 213 | 11 | 189 | 413 |

12 z 14 błędów trafiło do C. Prawidłowe przypisania to 98,25% rozstrzygniętych albo 63,93% wszystkich. Dla 893 ścinków z co najmniej 100 pikselami poniżej 150/255 poprawnie rozpoznano stronę 787 razy (88,13%). Agent pominął wszystkie 338 pozostałych. W pomocniczej analizie po próbie prawidłowe ścinki zawierały 1 817 201 z 1 858 506 dostępnych ciemnych pikseli (97,78%) lub 93,20% ciemnych pikseli sprzed cięcia. Przy progu 100 i 200 udział dostępnych wyniósł odpowiednio 98,81% i 97,24%. Miara obejmuje grafikę i zabrudzenia. Nie oznacza odczytu tekstu.

[Prompt sortowania](c_prompt.txt) · [Odpowiedź](c_response.txt) · [Przydziały](sorted.csv) · [Ciemne piksele](dark.csv) · [Porównanie](control.json)

W kontroli pomocniczej [metoda oparta na wyglądzie druku](control.md) znała liczbę grup z góry i przypisała 480 z 872 wybranych obiektów poprawnie. Na 796 obiektach, dla których obie metody wskazały grupy, Astra miała 783, a metoda porównawcza 458 trafień. To pojedyncza próba rozwojowa na wyraźnie różnych stronach. Dla kilku stron tego samego pisma albo formularza zadanie może być znacznie trudniejsze.

Do drugiej fazy bez korekt przeniesiono tylko własne przypisania agenta. Otrzymał ponownie swoje grupy, bez klucza ani informacji o skuteczności. W ten sposób z 3175 rzeczywistych styków w symulacji w obrębie grup pozostało 1961. Spośród nich 1953 miały oba ścinki we właściwej grupie. Oznacza to, że twardy podział ze wstępnym odrzuceniem nierozpoznanych elementów wykluczyłby od razu 1214 możliwych połączeń. W rozwiązaniu docelowym warto zachować wspólną pulę na później.

[Prompt łączenia](c_prompt2.txt) · [Propozycje](c_joins.txt) · [Ocena](c_pairs.csv)

Agent zaproponował 47 styków między 56 ścinkami. Zgadzało się 46, wliczając kierunek i obrót obu elementów. W grupie A trafił 19 z 19, w B 21 z 21, w C 6 z 7. Pomylił się przy 742 → 1111. W poziomie miał 44 trafienia na 45 wskazań, w pionie oba wskazania były trafne. Trafienia objęły 1,45% z 3175 styków między dostępnymi elementami lub 2,35% z 1961 styków wewnątrz grup. Złożył m.in. nagłówek „WEST OAKEY BAPTIST CHURCH”. Nie odtworzył żadnej całej strony. Prompt sugerował kilkanaście par na grupę i dopuszczał częściowy wynik. To pomiar jednej odpowiedzi, bez wnioskowania o maksymalnej liczbie możliwych trafień.

## B • ten sam D002, tym razem cięcie krzyżowe

[Prompt](b_prompt.txt) · [Odpowiedź](b_response.txt) · [Ocena par](b_pairs.csv) · [Weryfikacja luki](hole.json)

W S09c.1 agent odtworzył kolejność 28 fizycznych pasków z D002. Tym razem do próby wchodzi symulacja cięcia 4 × 38 mm wykonana na oryginalnym skanie D002. 405 elementów pozostało po usunięciu 27. Agent rozpoznał datę, rodzaj pisma, rysunek i część imion. Początek tytułu podał z zastrzeżeniem jako YFUR. Na oryginale jest YFU. Nie przytoczył dwóch pierwszych zdań ani pełnego zdania z dolnej połowy. Nie uzyskał pełnego układu.

Spośród 31 propozycji w poziomie 29 zgadza się z kluczem, spośród 4 pionowych zgadzają się 3. Wszystkie 33 użyte elementy mają poprawnie ustalony obrót. Łącznie 32/35 (91,43% precyzji), co daje 32/1028 (3,11% pokrycia styków między obecnymi ścinkami). To zakres jawnych propozycji po poleceniu dopuszczającym wynik częściowy. Nie szacujemy maksymalnych możliwości modelu. Największa spójna grupa poprawnych połączeń obejmuje 17 ścinków.

Analiza błędu po próbie. W trzech błędnych połączeniach (358→43, 43→213, 43 nad 353) występuje ścinek 43. W pełnym układzie tylko fragment o wewnętrznym identyfikatorze 58 spełnia wszystkie trzy warunki. Nie było go w wejściu. Fragment 43 wziął się z innego miejsca (wewnętrzny numer 106) i ma przy końcu część litery R. Na skanie odpowiada końcowi PRESENTER. Fałszywe położenie po YFU jest zgodne z błędem w odczycie, choć nie znamy wewnętrznego mechanizmu decyzji. Nie poprawiamy pierwotnego wyniku.

## A • fizyczne ścinki DARPA Puzzle 1

[Dane i wcześniejsze ograniczenia](../S08l2/README.md) · [Prompt](a_prompt.txt) · [Odpowiedź](a_response.txt) · [Ocena par](a_pairs.csv)

Ze skanu wybrano 189 obiektów według niezmienionej procedury S08l.2. Agent podał 21 par wykorzystujących 19 elementów. Jedna (170 → 136) występuje w zbiorze 66 wcześniej wskazanych styków. Tylko cztery propozycje obejmują dwa elementy z przybliżonymi pozycjami. Dwie z nich są wyraźnie rozbieżne z ilustracją, jedna ma nieco za mały wspólny odcinek. Dla 17 propozycji brakuje lokalizacji co najmniej jednego elementu. Nie da się wyliczyć precyzji. Dla 7 z 19 użytych fragmentów z pozycjami potwierdzono poprawne zwroty. Agent odczytał m.in. HUNT oraz zasugerował GOOD LUCK. Rozpoznał podobieństwo do konkursu DARPA. Treść zgadza się częściowo z wtórną ilustracją z publikacji, nie ma oryginału do oceny pełnego tekstu. Nie odtworzył pełnej strony.

W A, B i w drugiej fazie C po dłuższej pracy poproszono o zwrócenie dotychczasowego wyniku, także częściowego, bez nowej próby i bez podawania wskazówek. Nie stosowano wspólnego budżetu obliczeń. B i C są kontrolami cyfrowymi i nie zastępują walidacji na skanach rzeczywistych wielostronicowych ścinków. [Odtworzenie pomiarów](replay.md).
