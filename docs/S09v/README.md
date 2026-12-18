# S09v · Rozszerzenie generatora
18.12.2026 · v0.10.26 · [protokół](protocol.md) · [pomiar z prawidłowym prefiksem](oracle.csv) · [autonomiczna wiązka](beam.csv).
24 kosze z 8 nowo renderowanych tekstów ShredBench, 20 ścinków każdy, 12 pełnych i 12 z brakującym fragmentem. Nie są to skany fizycznych cięć. Dwa złożone wiersze na ścinek, znana orientacja i wyrównanie. Test z poprawnym prefiksem mierzy sam etap proponowania; 48 dostępnych styków (20/16/12 na krok). 
| Wariant | Top12 łącznie /48 | Top3 łącznie /48 | Autonomiczna końcowa top3 /12 | Top1 /12 |
|---|---:|---:|---:|---:|
| Kreska | 44 | 34 | 2 | 1 |
| Szersze okno | 45 | 32 | 2 | 1 |
| Okno i linie | 45 | 30 | 2 | 1 |
OCR: tylko start, top12 17/20 vs 19/20 bez OCR, top3 13/20 vs 14/20. Dwa utracone trafienia (korzenie 1 i 3), zero nowych. Szersze okno oraz okno z liniami odzyskały identyczny dodatkowy styk (18, krok 3), żadnych strat top12, ale gorsze top3. Wszystkie trzy pętle zachowały na końcu te same dwa kompletne korzenie (3,15), top1 tylko 15. Na 12 pełnych koszach top3 po krokach 1/2/3: kreska 9/4/2, okno 9/3/2, linie 9/4/2. Na kroku 2 zaoferowano poprawny prefiks tylko 5/12, 6/12, 6/12; na kroku 3 po 2/12. Warianty nie są niezależnymi próbami, strony grupują przypadki. Nie wyciągać wniosków o skuteczności fizycznej.
OCR-confidence to nie prawdopodobieństwo poprawności językowej. Pętla tutaj nie korzysta z Terra i nie wydaje decyzji akceptacji/odmowy. Nie porównywać bezpośrednio 1/12 z 4/6 S09u, ponieważ materiał i sędzia są inne. 
**Decyzja:** bez promocji. S09w: kontrolowana ślepa ocena Terra na nowych anonimowych panelach (96 pierwszych paneli już przygotowano, nie oceniono), zestawienie kreski i okna na tych samych korzeniach; dalsze kroki z osobnym pomiarem dostępności, propozycji i wyboru. Zbadać ochronę różnorodności gałęzi (np. jeden kandydat z przerwy między słowami i jeden z przeciętej kreski, o ile istnieją) i osobno odmowę na brakach. S10 fizyczna nadal priorytetem. 
Zakres zachowany: tylko oryginalne piksele renderów, żadnego uzupełniania treści. Trzy nowe testy OK, regresja 365 poprawnych i 3 błędy importu bez PyTorch.
## Reprodukcja
```sh
python propose_s09v.py generate tmp09v --pack /ścieżka/ShredBench_41bca03.zip
python propose_s09v.py run tmp09v --docs docs/S09v
python -m unittest test_s09v
```
Wejście: SHA256 1bbf2608b057a9621c98d709a1d71cfb553f1bc2d84d2a9404e298885b783ff7. Pełne pozycje rankingów, klucz, anonimowe panele i obrazy w pakiecie pomiarowym.

Reprodukcja: 613 artefaktów (obrazy, klucz, mapy, CSV) zgodnych bajtowo po ponownym wykonaniu.
