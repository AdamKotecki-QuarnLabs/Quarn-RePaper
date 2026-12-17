# Od pasków do cięcia krzyżowego

17 grudnia 2026. Celem są rzeczywiste pocięte strony i weryfikowalne pochodzenie treści. D2 i D3 pozostają kontrolą geometrii i błędów dopasowania. Cięcie krzyżowe wymaga badania na fizycznych ścinkach, bez cyfrowego docinania.

## Kolejność prac

1. **Dane.** Potrzebny jest skan kartki przed cięciem, skany fizycznych ścinków, informacja o brakach, skala i zweryfikowane przyporządkowanie do położenia. Rozdzielać trening i test według stron źródłowych, a docelowo także urządzeń. Ukryć skan oryginału, współrzędne oraz metadane po stronie algorytmu składania.
2. **Położenie.** Wykryć maski, skorygować orientację, oszacować ciągłość obrysu, linii i nadruku. Rozpatrywać sąsiedztwo z czterech stron. Na jednej długiej krawędzi może leżeć kilka krótszych boków. Nie zakładać równej siatki ani kompletu. Zachować wolne brzegi.
3. **Złożenie 2D.** Ścinek ma położenie x, y oraz obrót. Łączyć zgodne odcinki brzegów. Rozwiązywać wspólnie położenia, pilnować kolizji i sprawdzać, czy droga przez innych sąsiadów prowadzi w to samo miejsce. W dwóch wymiarach zamknięta pętla może potwierdzać układ. Reguła z S02 zakazująca cykli dotyczyła pasków.
4. **Sieć konwolucyjna.** Pierwszy test powinien oceniać prawdopodobieństwo sąsiedztwa i lokalne przesunięcie na parach realnych ścinków. Porównać obrys bez AI, dopasowanie nadruku i sieć. Trudne pary ujemne brać z rzeczywistych podobnych znaków, innych wierszy i krawędzi tabel.
5. **Znaki.** Na prawdziwych przeciętych literach z potwierdzonymi etykietami porównać rozpoznawanie z maską i bez maski, także po korekcie geometrii. Uczyć wskazania znaku lub odmowy. Gdy brakuje całego ścinka, kontekst może sugerować wiele odpowiedzi. Każdy domysł przechowywać osobno. Nie trenować na obecnych etykietach S08l.
6. **Ocena.** Mierzyć trafność sąsiedztwa, błąd położenia, przecinanie się masek, zgodność znaków i cyfr, odsetek abstencji oraz błędne dopisanie treści. Podać rozkład po stronach i kategoriach uszkodzenia. Zweryfikować adresy przed treningiem i przed oceną.

## Stan materiałów

- [S01c](../S01c/README.md) i [S03](../S03/README.md) dokumentują skan DARPA Puzzle 1. Brakuje zweryfikowanego odwzorowania z oryginałem. Dawne poprzeczne podziały D2 i D3 były symulacją.
- [S07](../S07/README.md) dokumentuje rozwiązanie planszy konkursowej CUMCM. Fizyczna metoda cięcia nie została potwierdzona.
- Saboia i Goldenstein opisują 12 fizycznie pociętych dokumentów ze skanami pierwotnymi i położeniami ([publikacja](https://www.ic.unicamp.br/~siome/papers/Saboia-CIARP-2014.pdf)). Pakietu danych nadal nie pozyskano. Sam opis nie zalicza zbioru do walidacji.
