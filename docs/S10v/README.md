# S10v — rozstrzygnięcie cyfrowej ścieżki
18.12.2026 · v0.10.50. [Protokół zamrożony przed pomiarem](protocol.md). Dwa świeże kosze 64+64, V1 podobne teksty, V2 różne tematy oraz typografia. W V1 95, V2 99 prawdziwych styków. Cztery przebiegi A0/A2 (po 720000 prób), po dwa seedy na kosz. A2: kontekst pasów i marginesy; A0: geometria + homologiczny bonus. Nie jest to identyczny budżet do S10t. OCR tylko C, symulowane ścinki prostokątne, bez fizycznych skanów.
## Globalna rekonstrukcja
| kosz/seed | A0 rank1 styki/poz./strony | A2 rank1 | A0 oracle top3 | A2 oracle top3 |
|---|---:|---:|---:|---:|
| V1/61921 |29/11/36|28/2/40|29/11/36|31/3/40|
| V1/61922 |36/0/36|26/3/40|36/0/40|27/3/40|
| V2/61921 |37/1/46|47/14/62|42/1/46|47/14/62|
| V2/61922 |43/0/48|56/16/64|43/1/50|56/16/64|
| suma (powtórzenia) |145/12/166|157/35/206|150/13/172|161/36/206|
388 możliwych styków i 256 ścinków licząc powtórzenia. Seed nie jest niezależnym dokumentem. A2 poprawia 2/4 przebiegów, suma pozycji rośnie; kryterium ≥3/4 niezaliczone. V1 pozycje i styki pogarszają się łącznie, przypisania rosną; V2 poprawa obu seedów, jeden osiąga 64/64 przypisań, lecz tylko 16/64 pozycji.
## Kontrola retencji i rankingu semantycznego (seed 61921)
| stan | V1 styki/poz./strony | V2 | suma |
|---|---:|---:|---:|
| start A2 |28/2/40|47/14/62|75/16/102|
| R1 kontrola |29/2/40|47/14/62|76/16/102|
| R1 agent |29/2/40|48/15/62|77/17/102|
| R2 kontrola |29/0/40|47/14/62|76/14/102|
| R2 pula agenta + A2 |29/0/40|47/14/62|76/14/102|
| R2 agent |30/2/40|47/14/62|77/16/102|
R2 oracle top3 kontrola 30/2/40, 48/15/62; agent 31/2/40, 48/15/62. Pula agenta z rankingiem A2 daje dokładnie wynik kontroli rank1 na obu koszach; mała przewaga wynika z końcowego wyboru w V1, nie ma dowodu przewagi retencji rank1. Kryterium poprawy nad startem i kontrolą obu koszy niezaliczone. V1 agent N>Q>J, M>J>N: R2 top1 zamiana +1 prawdziwy/-0; V2 J>N>R, Q>R>N: R2 top1 pas +0/-0. Wszystkie cztery oceny niska pewność, żadna pełna rekonstrukcja. Dodatkowe matematyczne R2 seed 61922 V1 28/3/40, V2 43/17/62 vs start 26/3/40, 56/16/64; oracle 29/3/42 i 61/18/64. Sędziowie nie zostali powtórzeni na drugim seedzie; model nie jest konkretnym Terra. Izolacja proceduralna, a nie systemowa. Nie stosowano twardych blokad, brak ręcznej akceptacji połączeń. Testy 475/475.
## Decyzja (drift audit)
Zamknąć serię optymalizacji cyfrowych S10b–v, bez promocji. Nie wygenerowano dowodu powtarzalnej poprawy na nowych podobnych stronach. Zachować A2 jako challenger (szczególnie różna typografia), S10u jako wariant eksperymentalny. S09i pozostaje punktem odniesienia DARPA, nie dowodem gotowości produktowej. Nie porównywać bezpośrednio wartości DARPA z syntetycznym C. Cel, zakres i architektura bez rozszerzenia: odzyskanie dokumentu na podstawie fizycznych dowodów, abstencja przy niepewności. Następna bramka S10d: fizyczne ścinki z niezależnym kluczem, patrz S10a; harmonogram w GATE.md. Prace algorytmiczne wstrzymane do uzyskania danych. 
