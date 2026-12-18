# S10av · rozdział budżetu orientacji i przesunięć

18 grudnia 2026 · v0.10.76 · pilot rozwojowy, bez promocji.

## Protokół
Te same korzenie i fizyczne pule S10as/S10at. 200 ID × maks. 3 unikatowe (orientacja, lag) = maks. 600 hipotez. Trzy stałe udziały vote: 0/50/100%; dla każdego ID jedna z dwóch gałęzi, wybrana przez przeplatanie S10au. W każdej gałęzi: single (3 przesunięcia zwycięskiej orientacji), two_orient (pierwsze z obu orientacji, trzecie najwyżej punktowane z pozostałych), score3 (3 najwyżej punktowane ze wszystkich 6). Nie używamy etykiet w generatorze. Brak sztucznego dopełniania nieistniejących propozycji.

Weryfikacja fizyczna: maska poprawnych wierszy, surowe krawędzie po odjęciu mediany różnicy poziomej, exp(-MAE/3) w pikselach roboczych; interpolacja atramentu z pierwszych 3 i kolejnych 5 kolumn wewnątrz brzegu, Dice oraz znormalizowane gradienty. Brak sygnału atramentu przesuwa wynik do neutralnego 0.5. Seam = .50 obrys + .35 atrament + .15 gradient. Anchored = .35 znormalizowany wynik generatora w ramach ID + .65 seam. Global: wybór anchored i ponowne uszeregowanie ID przez .60/(1+rank/30)+.40 anchored. Parametry ustalone przed odczytem oceny. Nie jest to dowód, że dany styk jest poprawny; to kandydaci.

## Wyniki
P2/P3/P4: 42/30/44 referencyjnych kierunków, 41/29/43 korzeni. Liczba hipotez wygenerowanych we wszystkich dziewięciu wariantach 219911/156102/229237 (6.0/5.1/8.4 s). Dla danego wariantu maks. 600 na korzeń. 

| Udział vote / metoda | Top200 poprawny wariant w puli P2/P3/P4 | Top200 wybrany anchored | Top12 global razem | Top3 global razem | Top1 global razem |
|---|---|---|---|---|---|
| 0 single | 30/24/5 | 27/20/3 | 22 | 13 | 6 |
| 0 two_orient | 33/26/5 | 27/22/3 | 23 | 14 | 6 |
| 0 score3 | 33/26/4 | 27/22/3 | 23 | 14 | 6 |
| .5 single | 25/19/5 | 22/15/3 | 18 | 11 | 7 |
| .5 two_orient | 25/22/7 | 22/17/3 | 19 | 11 | 7 |
| .5 score3 | 26/22/7 | 22/17/3 | 19 | 11 | 7 |
| 1 single | 15/8/6 | 12/4/4 | 10 | 8 | 7 |
| 1 two_orient | 14/8/12 | 12/4/4 | 10 | 8 | 7 |
| 1 score3 | 14/7/10 | 12/4/4 | 10 | 8 | 7 |

Kontrola dokładnego kosztu: średnia rzeczywista liczba hipotez dla vote P4 574.5→589.7 (wspólny limit 600, ale single ma mniej poprawnych technicznie lagów). Po retrospektywnym obcięciu two_orient do rzeczywistej liczby baseline w każdym korzeniu nadal 6→12/44, 6 nowych i zero utraconych; color P2 30→33, 4 nowe i 1 utracone, P3 24→26, 3 nowe i 1 utracone. Pełne wyniki w budget_control.json. 
P4 vote two_orient seam 5/44 rzeczywiście wybranych spośród 12 dostępnych; anchored 4/44. P4 top12 pula 0→2, nadal zero prawidłowych decyzji przy vote. Color two_orient + global na całym zbiorze: top200 wybór 49→52/116, top12 21→23, top3 12→14, top1 8→6 względem color single first. W porównaniu z color single global top3 13→14 i top12 22→23 bez dalszej straty top1. To wynik rozwojowy i niewielka poprawa, nie promocja. P5 nie odczytano.

Wniosek: konkurencyjne orientacje liczą się, ale wybór pojedynczego styku nie wystarcza. Kolejny S10aw: zachować trzy hipotezy geometrii do oceny kontekstu wieloelementowego i weryfikować zgodność XY, powtarzalność orientacji, wykluczenie kolizji; kontrola z tym samym budżetem i wynik top3/top1. P5 po bramce. Audyt dryfu: zakres zgodny, rekonstrukcja fizycznych styków z kontrolą pochodzenia.

## Reprodukcja
```bash
python geometry_s10av.py p2 ../al ../as/p2 ../at/p2 ../av/p2
python geometry_s10av.py p3 ../am/p3 ../as/p3 ../at/p3 ../av/p3
python geometry_s10av.py p4 ../aq/p4 ../as/p4 ../at/p4 ../av/p4
python evaluate_s10av.py ../al ../al ../av/p2
python evaluate_s10av.py ../am/p3 ../an ../av/p3
python evaluate_s10av.py ../aq/p4 ../ar/key ../av/p4
python budget_s10av.py ../av
python -m unittest discover
```
601/601 testów (5 nowych). Pełne macierze, cechy i oceny w paczce pomiarowej; skróty w tym katalogu.
