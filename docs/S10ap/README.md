# S10ap · ślepy wybór i uczony dyskryminator
18.12.2026 · v0.10.70. P2/P3 rozwojowe, P4 odłożony niezależny test.

## Ślepa ocena
Dwa świeże agenty bez kontekstu widziały odpowiednio 12 naturalnych plansz S10ao i 12 nowych wzbogaconych, po trzy opcje, bez klucza, mapowania, wyników rankingu. Ocena obu styków z priorytetem pierwszego. Wzbogacenie: 10 przypadków odzysku spoza bazowego top3, 2 przypadki zachowania prawidłowego lidera (oba P2, P3 nie ma lidera potwierdzonego); dołączenie jednej dostępnej poprawnej hipotezy na podstawie klucza to tylko test selekcji, nie predykcja. Wykluczono korzenie naturalnej próby. Warianty losowo przestawione, geometria pionowa z algorytmu, x z szerokości obwiedni, jednakowa skala w obrębie planszy. Zamrożono mapy i odpowiedzi, oceniono względem częściowych kluczy. Odmowa zachowuje lidera, nieznane nie są błędami.

| Próba | Dostępne potwierdzenie | Baza | Agent | Odmowy | Odzysk / utrata |
|---|---:|---:|---:|---:|---:|
| naturalna |0/12|0|0|2|0/0|
| wzbogacona P2 |6/6|2|3|0|2/1|
| wzbogacona P3 |6/6|0|4|1|4/0|
| wzbogacona łącznie |12/12|2|7|1|6/1|

Próba naturalna nie informuje o trafności agenta (brak potwierdzenia w dostępnych trójkach, nie dowód braku właściwych układów). Wzbogacona: 6/10 odzysków, zachowanie 1/2 liderów; nie promować uniwersalnej podmiany. Zero układów z dwoma potwierdzonymi stykami po wyborze; ograniczony klucz. Nie twierdzimy, że AI rekonstruuje całe strony. Nie wykonywano bramki obrysu w tej próbie.

## Uczony dyskryminator
Wyłącznie etykiety z syntetycznych przecięć fizycznych ścinków, bez uczenia na znanych parach. Wykluczono 61 fizycznych ID występujących w kluczu P2/P3, z wszystkich zbiorów (weryfikacja zerowego przecięcia). Pozostałe źródłowe ścinki dzielone deterministycznie po ID (train 70%, val 15%, test 15% nominalnie), zarówno pozytywy, jak i negatywy z innego ścinka w tej samej partycji. Po dwa losowe cięcia wewnętrzne, obroty 180°, przerwa 0–2 px, dodatnia tolerancja ±2 px. Negatywy: błędne przesunięcie tej samej pary 12–39 px, o okres siatki, oraz inne ścinki o podobnej gęstości atramentu z małym lub losowym przesunięciem. Proste syntetyczne krawędzie nie odwzorowują dokładnie zniszczonego papieru; brak uczenia na semantyce całego dokumentu. 14 cech (zgodność atramentu w pasach, ekstrapolacja, gradient, kolor liniatury, miary gęstości i różnic). MLP 14→32→16→1, ReLU, AdamW, 25 epok, wagi klas z train, najlepsza epoka według AUC val (25), seed 817, PyTorch CPU. Zamrożono kod przed treningiem i model przed rerankingiem. Podział bez przecieku ID, lecz P2/P3 jako dokumenty nie są niezależnymi testami generalizacji; inne ścinki w rankingu realnym mogły wystąpić w treningu.

| Syntetyczne | Przykłady | Fizyczne ID | AUC | Trafność zrównoważona |
|---|---:|---:|---:|---:|
| train |7872|851|.9817|93.19%|
| val |1575|171|.9813|93.18%|
| test |1952|213|.9795|92.52%|

Test syntetyczny: pozytywy 93.37%, negatywy o okres siatki 78.39%, pozostałe negatywy 94.13–98.21%. AUC nie jest trafnością wyboru z puli 200. Wagi modelu zapisane w JSON (można inferować NumPy), zależności eksperymentalne requirements-s10ap.txt.

## Realny reranking
Ta sama zamrożona pula top200, obie orientacje/do 5 wcześniej zamrożonych lagów; 1 277 205 oraz 4 008 903 hipotez. Bez dostrajania na kluczu. Wariant model: wynik sigmoidy; blend: .35 znormalizowany dotychczasowy prior + .65 model. Deduplikacja fizycznych ID przed top12. Wyniki ID + orientacja + lag, tolerancje 28.6/10 px.

| Wariant | P2 top1 | P2 top3 | P2 top12 | P3 top1 | P3 top3 | P3 top12 |
|---|---:|---:|---:|---:|---:|---:|
| bazowy |2|4|8|0|4|6|
| model sam |0|3|6|0|0|0|
| blend |3|6|11|1|4|10|

Blend: P2 top3 2 odzyski, 0 utrat potwierdzonych top3; P3 0/0. Łącznie top12 14→21/72 kierunków, top3 8→10/72. Model sam P3 0/30 w top12 — syntetyczne AUC nie przekłada się na ranking z licznymi trudnymi negatywami. Diagnostyka po teście: w dostępnych poprawnych hipotezach mediany maksymalnego wyniku modelu .986 P2 / .904 P3, mediany najwyższych propozycji modelu .99990/.99991; nieznane propozycje nie są fałszywymi trafieniami, lecz model jest skrajnie pewny całych pul. Wzrost top12 blend zachęca, ale bez promocji. Czasy 23.38 s i 61.30 s, wspólne środowisko CPU.

## Następny etap
S10aq: wydobycie trudnych negatywów z syntetycznych top200 (potwierdzona niezgodność przez znane cięcie, nie traktować nieznanych realnych par jako negatywów), perturbowanie krawędzi i atramentu, funkcja straty rankingowej, porównanie wyniku niesyconego (logity) z mieszaniną; P2/P3 rozwojowo, P4 niezależnie po zamrożeniu. Nie zmieniono algorytmu referencyjnego, bramka S10d bez zmian. Regresja 576/576 (5 nowych).

Reprodukcja: `python blind_s10ap.py ../al ../ao/p2 ../al ../ao/blind_p2 ../ap/enriched_p2 28.6 303`; analogicznie P3 z `../am/p3 ../ao/p3 ../an ../ao/blind_p3 ../ap/enriched_p3 10 305`; po zapisaniu choices i hash `python assess_s10ap.py .. ../ap`. `python learn_s10ap.py train ../al ../al ../am/p3 ../an ../ap/model`; `python learn_s10ap.py rerank ../al ../am ../ap/model ../ap/p2 .5 77`; odpowiednio P3 `../am/p3 ../an ../ap/model ../ap/p3 1 54`; `python evaluate_s10ap.py ../al ../al ../ap/p2 ../ap/model 28.6`; odpowiednio P3 z tolerancją 10. Szczegóły w danych pomiarowych i model.json.
