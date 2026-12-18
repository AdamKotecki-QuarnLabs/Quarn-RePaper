# S10ao · szeroka pula i ocena kontekstu
18.12.2026 · v0.10.69. Dane rozwojowe P2 i P3, P4 pozostaje niewykorzystanym testem transferu.

## Metoda
Sprawdzono hashe zamrożonych macierzy S10am/S10an. Top200 fizycznych kandydatów według dotychczasowej oceny wzajemnej, obie orientacje i do pięciu wcześniej wyznaczonych przesunięć; deduplikacja (orientacja, lag). P2 skala 1/2, P3 1:1, minima wspólnych wierszy 77/54. Przed obliczeniami zamrożono kod, a każdą predykcję przed jej oceną; P2 oceniano podczas niezależnych obliczeń P3, bez jakiejkolwiek zmiany kodu. Nie uczono ani nie strojono wag. Okres linii wyznaczony z autokorelacji nieetykietowanych ścinków: P2 66 px w skali 1/2, P3 99 px. Oceniono kontynuację atramentu: ekstrapolacja z dwóch pasów wewnątrz brzegu, zgodność energii i gradientu z neutralnym wynikiem dla braku atramentu. Siatka: faza harmoniczna niebiesko-czerwonego kontrastu wewnątrz ścinka; niska pewność fazy zmniejsza wagę. Prior z rankingu znormalizowany względem top200 i karą .10 za alternatywny lag. Warianty: .4 prior + .6 atrament; .4 prior + .6 siatka; .35 prior + .45 atrament + .20 siatka. Po ocenie lokalnej zachowanie jednego najlepszego wariantu na fizycznego sąsiada. Dla każdej z 200 opcji rozpatrywano do 12 fizycznych kolejnych sąsiadów na prawo, bez ponownego użycia ID, z warunkiem wspólnego pokrycia trzech ścinków ≥ połowa minimalnego pokrycia styku. Ranking kontekstowy: .70 ocena pierwszego styku + .30 wsparcie (po połowie ocena drugiego styku i niezależna faza pierwszego z trzecim). Brak rozszerzenia neutralny. Top3 różni się pierwszym fizycznym sąsiadem. To trzyczęściowy łańcuch boczny, nie pełna geometria 2D ani model semantyczny.

## Wyniki
| Metoda | P2 top1 | P2 top3 | P2 top12 | P3 top1 | P3 top3 | P3 top12 |
|---|---:|---:|---:|---:|---:|---:|
| bazowa |2|4|8|0|4|6|
| atrament |1|5|8|2|4|6|
| siatka |2|4|8|0|1|7|
| łącznie |1|5|8|1|4|8|
| kontekst |1|5|—|1|3|—|

ID + orientacja + lag, tolerancja P2 28.6 px / 42 kierunki, P3 10 px / 30 kierunków. Top200 z wariantami 32/42 (ID i orientacja 38/42) oraz 27/30 (ID i orientacja 27/30). 1 277 205 oraz 4 008 903 deduplikowanych hipotez. Korzenie z propozycjami 688/738 i 2156/2210. Czasy 25.40 i 78.51 s (współbieżne obliczenia, do serializacji). P2 kontekst odzyskuje 2 wcześniejsze pominięcia, ale traci 1 potwierdzony styk, P3 traci 1 bez odzysku. Łącznie 2064 i 6464 trzyczęściowe layouty, odpowiednio 12 i 4 mają przynajmniej jeden potwierdzony styk; zero dwóch znanych styków w jednym układzie (niepełne klucze, brak podstaw by uznać resztę za błędne). Wariant łączny top12 P3 8 vs 6, lecz top3 bez poprawy; brak promocji. Nie deklarujemy trafności całych stron. Wyniki na małych rozwojowych zbiorach nie dowodzą generalizacji.

## Następny krok
Zamrożono 12 anonimowych plansz (6 P2, 6 P3), po 3 naturalne układy, wybór korzeni z atramentem w środkowej części i rozbieżnością top3 rankingu lokalnego i kontekstowego; losowa kolejność, bez klucza. Render z zachowaniem wspólnej skali na planszy, pozycje pionowe z algorytmu, x z szerokości obwiedni (bez dopasowania krawędzi). Brak dokonanej oceny przez świeżego agenta i brak gwarancji znanego rozwiązania w naturalnej trójce. S10ap: świeży agent oceni anonimowe układy, osobno diagnostyka wzbogacona potwierdzonymi alternatywami; z zachowaniem odmowy i nieznanych jako nieznanych. Następnie uczony dyskryminator na sztucznych przecięciach rzeczywistych ścinków (pozytywy z jednej maski, trudne negatywy o podobnym atramencie i siatce, podział po fizycznym ścinku), zamiast dalszego ręcznego strojenia heurystyk; P4 test odłożony. Bramka S10d bez zmian. 571/571 regresji, 6 nowych.

Reprodukcja: `python rerank_s10ao.py ../al ../am ../ao/p2 .5 66 77`; `python rerank_s10ao.py ../am/p3 ../an ../ao/p3 1 99 54`; `python evaluate_s10ao.py ../al ../al ../ao/p2 28.6`; `python evaluate_s10ao.py ../am/p3 ../an ../ao/p3 10`; `python blind_s10ao.py ../al ../ao/p2 ../ao/blind_p2 191`; `python blind_s10ao.py ../am/p3 ../ao/p3 ../ao/blind_p3 193`.
