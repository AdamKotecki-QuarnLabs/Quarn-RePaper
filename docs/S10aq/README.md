# S10aq · trudne negatywy i przygotowanie P4
18.12.2026 · v0.10.71. P2/P3 rozwojowe, P4 wyłącznie segmentacja bez odczytu referencji.

## Uczenie rankingowe
S10ap uczony klasyfikator miał AUC .9795 na syntetyce, lecz za dużo bardzo wysoko ocenianych alternatyw w realnej puli. Zamrożono kod S10aq przed treningiem i model przed realnym rerankingiem. Podział źródłowych fizycznych ID taki jak S10ap, 61 ID znanych prawdziwych styków wykluczonych ze wszystkich zbiorów, zerowe przecięcie partycji. Jeden sztuczny przekrój na fizyczny ścinek, niezależne płytkie ubytki 0–3 px wzdłuż krawędzi i zakłócenia kontrastu, przerwa 0–3 px. Grupa 200 hipotez: poprawny styk z niewielkim szumem położenia ±2 px; błędne przesunięcie tej samej pary (12–39 px, okres siatki); 197 hipotez innych ścinków, część o najbliższej gęstości atramentu i część losowa, przy małej partycji powtarzanie ID z różnymi lagami. Usuwanie duplikatów i niewystarczającego pokrycia. Nie są to 200 odrębnych fizycznych ID w każdej grupie. Poprzedni model wybiera 31 najwyżej ocenionych znanych negatywów z każdej grupy train, uczymy MLP 14→32→16→1 od nowa przez listwise cross entropy (właściwa hipoteza ma wygrać ze wszystkimi 31). AdamW, seed 926, 35 epok, najlepsza 34 wg MRR val (średnia odwrotność pozycji prawidłowej odpowiedzi). Brak użycia klucza realnego poza wykluczeniem ID. Test z wszystkimi dostępnymi decoyami, średnio ok. 198 ważnych hipotez. Poprzedni model porównany na identycznych zakłóconych grupach, bez strojenia. Zmiany sposobu próbkowania, perturbacji i straty są łączne; nie izolowano ich indywidualnych efektów.

| Partycja | Grupy | Stary top1/top3/top12 | Nowy top1/top3/top12 |
|---|---:|---|---|
| train |828|371/576/756|429/634/763|
| val |162|86/118/154|104/131/153|
| test |192|107/149/182|116/157/184|

Test MRR .68788→.72286. Top1 55.73→60.42%, top3 77.60→81.77%, top12 94.79→95.83%. 828×31 = 25 668 trudnych negatywów wykorzystanych raz na grupę w zbiorze treningowym (wiele epok; nie liczymy ponownie jako nowych przykładów). Test syntetyczny, nie pełna rekonstrukcja.

## Realne styki (zamrożone macierze top200)
Te same 1 277 205 oraz 4 008 903 deduplikowane hipotezy co S10ap, tolerancje 28.6/10 px. Modele samodzielne według logitu; mieszanka .35 prior + .65 sigmoid(logit); wariant względny: .35 prior + .65 sigmoid((logit-mediana)/max(IQR/1.349,.1)) w puli danego korzenia, by uniknąć saturacji. Bez strojenia na kluczu. Ramię old_blend odtworzyło dla wszystkich korzeni identyczne ID i lagi top12 S10ap P2/P3.

| Wariant | P2 top1 | P2 top3 | P2 top12 | P3 top1 | P3 top3 | P3 top12 |
|---|---:|---:|---:|---:|---:|---:|
| bazowy |2|4|8|0|4|6|
| S10ap blend |3|6|11|1|4|10|
| S10ap względny |2|5|10|1|4|7|
| S10aq sam model |5|5|10|0|0|0|
| S10aq blend |2|7|10|2|4|8|
| S10aq względny |4|6|10|1|4|8|

ID + orientacja + lag / 42 i 30 kierunków. Względem S10ap blend nowy blend top3 10→11/72 (1 odzysk, 0 utrat), top12 21→18/72 (0 odzysków, 3 utraty). Nowy model sam poprawia P2 top12 6→10 względem poprzedniego samodzielnego, lecz nadal P3 0/30. Względna normalizacja nie daje konsekwentnej poprawy. W szczególności nie traktujemy niepotwierdzonych hipotez jako błędów. Czas przebiegu realnego 28.43 s P2, 72.95 s P3 (CPU współbieżne). Nie promujemy. S10ap blend pozostaje lepszym kandydatem do szerokiej selekcji; S10aq blend może być konkurencyjną oceną kolejności bez usuwania puli. To wciąż mała próba rozwojowa.

## Przygotowanie niezależnego Puzzle 4
Zastosowano ten sam pełnorozdzielczy segmenter i prostowanie co P3, z własnymi ID P4. Z 7 skanów uzyskano 2317 regionów (284, 305, 392, 418, 445, 368, 105), 2 flagi review, mediana 60×156 px. Regiony nie są jeszcze zweryfikowanymi fizycznymi ścinkami. Poprawiono raport liczby regionów per arkusz (pierwotnie kopiowany zakres P3 obejmował tylko pierwsze 3 arkusze); bez zmiany zapisanych ścinków ani CSV. Nie odczytano referencji, nie wykonano rankingu P4, brak wyników transferu. Zapisano hash CSV i każdego fragmentu. S10ar: odrębny test P4 dla dwóch zamrożonych modeli i bazowego rankingu, bez dostrajania. Pełna skala, wstępnie przeliczenie z P3 wg median wysokości 156/230: minima przecięcia 37, separacja 7, margin 4, tolerancja 7 px; bez etykiet. Próg szerokości >25 zachowany (mediana szerokości 60 px); procedura pełnego wyszukiwania kosztowna, można optymalizować wykonanie z testem bitowej/numerycznej równoważności. Klucz referencyjny niezależnie od predykcji. Nie zmieniono bramki S10d.

Reprodukcja: `python learn_s10aq.py train ../al ../am/p3 ../ap/model ../aq/model`; `python learn_s10aq.py rerank ../al ../am ../ap/model ../aq/model ../aq/p2 .5 77`; odpowiednio P3 `../am/p3 ../an ../ap/model ../aq/model ../aq/p3 1 54`; ocena `python evaluate_s10ap.py ../al ../al ../aq/p2 ../aq/model 28.6`; odpowiednio P3 10. `python compare_s10aq.py ../al ../al ../aq/p2 ../ap/p2 28.6`; odpowiednio P3. `python prepare_p4_s10aq.py ../sources_ak/puzzle4.zip ../aq/p4`. 580/580 regresji (4 nowe).
