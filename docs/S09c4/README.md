# S09c.4 • Pięciu kandydatów bez oryginału

17 grudnia 2026. Sprawdziliśmy wyszukiwanie na 4312 już wyodrębnionych ścinkach z [próby E](../S09c3/README.md). To 10 stron publicznego dokumentu pociętych wirtualnie według jednego wzoru. Algorytm widział piksele i przezroczystość ścinków. Dłuższa oś była pionowa, a zwrot każdego obrazu nieznany. Dopasowanie oznacza numer, bok źródła i poprawny obrót względny. Brak podziału na strony. Bez OCR, modelu językowego i uczenia.

[Zasady](protocol.md) · [Dodatkowy wariant](extra.md) · [Wynik wyjściowy](results.json) · [Wynik po uwzględnieniu obu kierunków](reciprocal.json) · [Odtworzenie](replay.md)

## Co faktycznie udało się odnaleźć

Podstawową listą jest pięć różnych numerów na cały ścinek. Wśród 4312 ścinków 4309 ma przynajmniej jednego sąsiada obecnego w koszu. Wysyłamy zapytanie z każdego końca pary, więc 11 159 kontaktów daje 22 318 prób. Pozycja numer jeden dotyczy najwyższej oceny. Osobno liczymy trafienia bez pomocy rozstrzygnięcia remisu przecinającego piąte miejsce.

| Wejście i metoda | Trafione ścinki | Bez pomocy remisu | Odzyskane kierunki | Z drukiem | Przy słabym druku |
|---|---:|---:|---:|---:|---:|
| Plansze 57% · pierwsza wersja | 3111 | 2050 | 6332 | 3699 | 2633 |
| Plansze 57% · ocena wzajemna | 3600 | 3177 | 12 916 | 9105 | 3811 |
| Pełne piksele · pierwsza wersja | 3417 | 2701 | 10 794 | 7729 | 3065 |
| Pełne piksele · ocena wzajemna | 3657 | 3176 | 13 681 | 9776 | 3905 |
| Mianownik | 4309 | 4309 | 22 318 | 10 232 | 12 086 |

Wariant wzajemny jest analizą po pierwszej ocenie na tym samym materiale. Przy 57% 2981 ścinków ma trafienie na pierwszym miejscu. Co najmniej w jedną stronę znaleziono 7318 z 11 159 styków (65,6%). W obu kierunkach 5598. Wszystkie trafione pary miały przesunięcie w granicach dwóch pikseli na oś, mierzone między prostokątami wycinków. Spośród 674 par, które wzajemnie wskazały się na pierwszym miejscu, 658 jest poprawnych. Udział 97,6% dotyczy ściśle tej selekcji i obejmuje zaledwie 5,9% wszystkich prawidłowych styków. Nie wolno uznać wzajemności za dowód. Ścinki 1183 i 1617 wskazują się wzajemnie mimo pochodzenia ze stron 8 i 1.

Dla pięciu kandydatów **na każdy bok** budżet rośnie do 20 propozycji. W wariancie wzajemnym z plansz otrzymaliśmy 17 721/22 318 (79,4%) lub 15 441 bez pomocy remisów. Z drukiem 10 057/10 232, przy słabym sygnale 7664/12 086. Na 40 wybranych wcześniej drukowanych stykach F wynik z plansz wynosi 32/40 dla jednej piątki i 37/40 dla osobnych boków. W pełnej rozdzielczości 38/40 i 40/40. To wyszukiwanie z całego kosza, bez ponownego użycia agentów. Nie można pomnożyć tych wyników przez trafność modeli z F, gdzie kandydaci i wyrównanie pochodziły z klucza.

## Jak działa wyszukiwanie

1. Oddzielamy tło od obrazu w znanych komórkach planszy, pomijając identyfikator. Alternatywny wariant odtwarza źródłowe obrazy ścinków bez pomniejszania. Nie przekazujemy programu symulującego niszczarkę do procesu wyszukiwania.
2. Grupujemy kopie sylwetki z uwzględnieniem obrotu. Powstały 453 grupy po 7–10 ścinków. To istotne ułatwienie wynikające z symulacji całego stosu. Porównujemy obrysy grup przy różnych przesunięciach. Długi bok może mieć więcej niż jeden kontakt, a wspólna krawędź trzeciego obiektu pomaga wyznaczyć krótki bok.
3. Dla par zgodnych kształtem porównujemy ilość druku po obu stronach styku. Korzystamy z dowodu przez wspólnego sąsiada. W dodatkowym wariancie normalizujemy oceny również w odwrotnym kierunku. Wagi nie są skalibrowanymi prawdopodobieństwami.
4. Sortujemy i utrwalamy listy z sumą SHA-256. Dopiero ewaluator wczytuje pozycje i identyfikatory źródłowe. Ten sam operator opracowywał oba etapy. Jest to rozdzielenie programów, bez odrębnej kontroli dostępu. Warunek druku dotyczy dopiero oceny. Wymaga pięciu pikseli poniżej 150 na skali 0–255 po lewej lub górnej stronie oryginalnego styku. Liczymy ten sam warunek dla obu kierunków.
5. [Kontrola](scramble.json) zmienia wszystkie identyfikatory i obraca dodatkowo 2126 obrazów. Po odwróceniu tych transformacji w ewaluatorze trafienie w piątce miało 3615 ścinków, z wykluczeniem remisów granicznych 3175. Wrażliwość wynika m.in. z remisów i wyboru reprezentanta sylwetki.

## Fizyczne ścinki krzyżowe

[Próba DARPA](../S08l2/README.md) to jeden skan, 189 obiektów, 64 przybliżone lokalizacje i 66 styków z ilustracji wtórnej. Nie znamy wszystkich pozycji. Nie oceniamy na tej podstawie precyzji wszystkich proponowanych par. Oba bezpośrednio przeniesione warianty [nie zaproponowały żadnych kontaktów](physical.json). Progi dla zgodności obrysu okazały się zbyt restrykcyjne. Wystąpiło 189 różnych kształtów.

Kontrola metodą S08l.2 korzysta z bardziej tolerancyjnych cech obrysu, linii papieru i pisma. [Pierwszy przebieg](paper_invalid.json) błędnie włączał sygnał nieważnej pary −10 do normalizacji. [Po wyłączeniu nieważnych par](paper.json) osobne listy na boki odzyskały 21 ze 132 kierunków znanych styków, a wspólna piątka nie odzyskała żadnego. [Dodatkowa reguła](balanced.json) najpierw daje miejsce najlepszemu kandydatowi każdego boku i uzupełnia listę do pięciu. Odzyskała 3 ze 132 kierunków. Tu nie wymagano potwierdzenia przesunięcia, wyłącznie numeru, boku i zwrotu. Warianty dodatkowe są diagnostyczne.

## Decyzja

Nie wdrażamy bezpośrednio metody symulacyjnej do zdjęć. W S09d trzeba osobno sprawdzić wyszukiwanie przesunięć na rzeczywistych krawędziach bez korzystania z pozycji. W torze krzyżowym istotne jest tolerowanie błędów segmentacji, zmian obrysu i niewielkich obrotów. Zachować wspólną pulę ścinków. Zmierzyć utratę prawdziwych par przed oceną przez model oraz fałszywe akceptacje przy braku sąsiada.
