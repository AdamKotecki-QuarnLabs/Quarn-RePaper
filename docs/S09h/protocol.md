# S09h • plan przed rozliczeniem styków • 17 grudnia 2026

Próba rozwojowa na fizycznej kartce DARPA Puzzle 1. Układ odniesienia z S08l.2 jest niepełny i przybliżony. Używamy wszystkich 39 znanych długich styków w obu kierunkach, 189 obiektów S09e, bez dostrajania modelu. Najpierw odtwarzamy listy z macierzy S09d i rezerwacji S09e, następnie otwieramy klucz. Ocena krawędzi korzysta z pikseli i masek ścinków, bez pozycji ze wzorca. Zachowujemy osobno pierwsze trzy hipotezy wysokości oddalone od siebie o co najmniej 45 px. Nie powiększają listy pięciu numerów.

Pierwsza niespełniona bramka, w kolejności:
1. Brak wyniku dla numeru, boku i zwrotu albo żadna dopuszczona wysokość w tolerancji odniesienia (zakres od −340 do 340 px, co najmniej 155 wspólnych poprawnych rzędów).
2. Para może się zmieścić, ale najwyższa ocena wskazuje złą wysokość. Kryterium jak w S09d, do 6 px ilustracji przy skali 0,21, około 29 px skanu. Kontrola czułości 3 i 9 px ilustracji. Porównanie pomyłek z wielokrotnościami odstępu 123 px z S09e, tolerancja jak dla poprawnego dopasowania.
3. Po poprawnym wyrównaniu właściwy zwrot przegrywa z przeciwnym lub numer wypada poza pierwszych pięć różnych numerów dla boku.
4. Kandydat jest w piątce dla boku, ale nie dostaje miejsca w pięciu na cały ścinek.
5. Trafienie z poprawną wysokością.

Rozliczamy kierunki i odrębne pary. Dwa kierunki tego samego styku są zależne. Przypisanie do pierwszej bramki nie oznacza, że jej naprawienie wystarczy. Liczymy także surowe rangi i inne możliwe przesunięcia.

Podział diagnostyczny według pisma wyłącznie w ocenie. Na odcinku wspólnym według ilustracji, po pominięciu nieważnych wierszy S09d, badamy pierwsze 5 pikseli w głąb od krawędzi. Wiersz zawiera ślad, jeśli przynajmniej dwa piksele papieru mają jednocześnie R<135 i G<125. Bok aktywny od 5 takich wierszy. Grupy to ślad z dwóch stron, z jednej, z żadnej. Kontrolnie progi 3 i 10 wierszy. Ślad nie jest dowodem ciągłości litery. Liniatura pozostaje na papierze. Nie używamy etykiet śladu w wyszukiwaniu.

Dodatkowo rozliczamy, gdzie występuje różnica względem sieci S09g przy niezmienionych położeniach. Nie przenosimy wyniku na inne kartki ani wiele stron w jednej partii. Brak automatycznej akceptacji.
