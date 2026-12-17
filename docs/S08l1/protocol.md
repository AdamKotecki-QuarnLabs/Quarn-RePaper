# Kontrola po zgłoszeniu D002/736

Audyt po obejrzeniu strony D002. Nie zmieniamy predykcji, nie uczymy sieci ponownie i nie podejmujemy decyzji o wyborze modelu. Najpierw porównujemy wszystkie pary wejście–wzorzec w wyeksportowanym HTML z plikami S08l. Sprawdzamy adres źródłowy, transformację i zgodność wycinka z pełną mozaiką. Osobno badamy lokalizację wzorca dla wszystkich wcześniej przyjętych okien w D2 i D3.

Zachowujemy globalną transformację S08i jako przybliżenie. Dla każdej strony styku niezależnie szukamy dopasowania w promieniu 96 px w obu osiach. Używamy nadruku z wnętrza paska nad i pod badanym fragmentem. Wyłączamy 40 wierszy wokół środka, w tym wszystkie 32 wiersze badanego okna. Wymagamy co najmniej 60 ciemnych pikseli na każdym pasku, podobieństwa co najmniej 0,80, przewagi 0,08 nad innymi położeniami odległymi o więcej niż 7 px w którejkolwiek osi i maksimum poza brzegiem poszukiwania. Brak danych lub niejednoznaczność oznacza rezygnację z oceny.

Silny sygnał złego adresu to dwa wiarygodne wskazania zgodne ze sobą do 8 px w obu osiach, gdy oba są w tej samej osi o ponad 8 px od poprzedniego przesunięcia po tej samej stronie. To ostrzeżenie, a nie liczba udowodnionych pomyłek liter. Stary adres bliski obu wskazaniom do 3 px raportujemy osobno. Do dodatkowego porównania pikseli bierzemy tylko miejsca, gdzie oba wskazania różnią się o najwyżej 2 px, widoczny nadruk na obu połowach przy ich średnim przesunięciu ma zgodność co najmniej 0,65 oraz brak przesłanek błędu kolejności (zgodna numeracja i położenie styków w S08i). To kontrola wrażliwości już wytrenowanych modeli, a nie nowy test niezależny.

Odrzucenie okna nie jest dowodem pomyłki litery. Dane D3 wymagają niezależnej kontroli przed nowym treningiem. Wynik S08l zawieszony.
