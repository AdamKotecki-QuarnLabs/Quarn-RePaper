# S10as · generator 2D kontynuacji kresek i koloru
18.12.2026 · v0.10.73. P2/P3/P4 rozwojowe, P5 nie odczytano. W poprzednim S10ar P4 top200 fizycznych ID 2/44; wąskie gardło to pula kandydatów, nie tylko re-ranking.

## Metoda
Nie uczymy modelu. Dla każdej orientacji i brzegu, w pasie 2–12 px (efektywna skala skanu) wyznaczamy lokalny tensor struktury 2D z pochodnych Sobela, wygładzonych lokalnie. Tangens kierunku kreski wzdłuż osi x szacujemy jako -Jxy/(Jyy+60), ograniczony do ±1.6. Każdy punkt atramentu projektujemy na spodziewaną pozycję jego kreski na krawędzi (interpolacja liniowa, tłumienie z odległością exp(-d/6)). Sześć kanałów: ciemność atramentu, dodatni i ujemny kierunek, trzy kanały chromatyczne R/G/B (różnica składowych ważona ciemnością). Osobno dotychczasowe wygładzone odchylenie obrysu. Jest to uproszczona lokalna ekstrapolacja, nie pełne dopasowanie obrazu 2D.
Korelacja FFT po wszystkich dopuszczalnych przesunięciach, zgodność Dice z regularyzacją i karą za rozbieżność. Warianty zadeklarowane przed generacją: stroke (ciemność i kierunek), color (stroke + .65 suma 3 kanałów chromatycznych), fused (stroke + .35 suma barwy + .16 obrys), shape (sam obrys). Geometria z poprzednich sprintów: P2 efektywna półskala, min 77, separacja 15, margin 9, tolerancja oryginalna 28.6 px; P3 1:1, 54/11/6/10; P4 1:1, 37/7/4/7. 3 maksima na orientację nowego generatora; dotychczasowy 5 (3 mieszane, siatka i obrys).
Punkt odniesienia: zamrożone macierze S10am/S10an/S10ar, zarówno ranking wzajemnie normalizowany (baseline), jak i surowy (baseline_raw). Nowy ranking lokalny względem korzenia (bez normalizacji wzajemnej), porównanie raw kontroluje część tej różnicy. Unia: naprzemienne łączenie rankingu baseline i fused, pomijanie duplikatów fizycznych ID (jeden budżet 200), zachowanie 8 hipotez lag dla znanej orientacji (5+3). Nie definiujemy pojedynczego najlepszego laga dla unii. Korekta raportowania po obliczeniu polegała wyłącznie na ustawieniu tych dwóch niejednoznacznych metryk na null, bez zmiany rankingu ani pokrycia.
Oceniono wszystkie możliwe ID i obie orientacje dla 41/29/43 korzeni z częściowego klucza. Tylko ID korzeni wybierają zapytania; generator nie korzysta z klucza docelowego, wag nie strojono na tym wyniku. Nie przeliczono pełnej macierzy dla wszystkich korzeni; nie jest to gotowy generator produkcyjny. Wszystkie nieznane połączenia pozostają nieznane. 

## Pomiary
42/30/44 kierunków, pule 369/1105/2315 fizycznych ID (z korzeniem), czasy generatora ok. 10/17/43 s dla wskazanych korzeni na CPU, włącznie z ekstrakcją i bazowym rankingiem.

| Wariant | P2 Top200 ID | P3 Top200 ID | P4 Top200 ID | P2 Top200 aligned | P3 Top200 aligned | P4 Top200 aligned |
|---|---:|---:|---:|---:|---:|---:|
| baseline |38|27|2|32|27|2|
| baseline_raw |40|26|4|33|26|4|
| stroke |38|26|6|34|26|4|
| color |41|27|9|36|27|7|
| fused |39|28|8|35|28|6|
| shape |24|4|6|13|0|3|
| union |41|27|7|38|27|6|

Aligned = fizyczne ID w budżecie i poprawna orientacja oraz przynajmniej jedno dostępne przesunięcie w tolerancji, nie wybór pojedynczego rozwiązania. Łącznie color vs baseline 77/116 vs 67/116 ID; 70/116 vs 61/116 aligned. Na P4 color 9/44 ID vs 4/44 surowy baseline; strict top12 (wybrana orientacja i pierwszy lag) 1/44 vs 0/44. P2 strict top12 13 vs 8, P3 7 vs 6. 
Oracle znanej fizycznej pary i orientacji (lag obecny w puli, nie predykcja): baseline 34/30/26, color 36/30/28, fused 36/30/30, unia 38/30/34. Unia zwiększa liczbę dostępnych przesunięć (8 zamiast 5 lub 3), nie jest porównaniem równych budżetów lag. Fizyczne ID w P4 top500: baseline 12, stroke 16, color 14, fused 15; poszerzenie puli nie wystarcza.
Kontrolowana wielkość puli: 30 losowań per kierunek, zawsze znany sąsiad plus 367 losowych innych ID i nierankingowany korzeń = 369 regionów. Identyczne podzbiory dla wszystkich metod, zachowujemy pozycje z pełnej puli (baseline nie jest ponownie normalizowany), średnie Top50 ID: baseline 54.8/73.9/10.2%, color 69.0/88.3/25.0%, fused 69.0/88.7/30.4%. Wniosek: rozmiar puli nie wyjaśnia całej różnicy P4; rodzaj treści/cięcia i priory rankingu również mogą wpływać. To diagnostyka uwarunkowana obecnością prawdziwego sąsiada, nie niezależny pomiar kompletnej rekonstrukcji.
Przykłady P4: ID sąsiada P4-4-258 z pozycji 367 na 3, zgodna orientacja i lag 33 vs 35.9 px; inny przypadek 568→3 z błędną orientacją i położeniem. Oba pokazano na planszy; świadomy wybór przykładów po pomiarze, nie ślepa próba.
**Brak promocji**: wyniki rozwojowe, P4 color nadal tylko 7/44 dostępnych poprawnych połączeń w top200. Zachowujemy wariant color i fused jako konkurencyjne generatory. S10at: test lokalnych deskryptorów punktów przecięcia kreski z brzegiem oraz wyszukiwanie przez głosowanie przesunięcia; wykorzystać P2/P3/P4 do rozwoju, nie czytać P5. Zmierzyć Top200 i oracle lag przed rerankingiem. Bramka S10d bez zmian. Audyt dryfu: cel i zakres bez zmian, rozwijamy wyszukiwanie fizycznych sąsiadów.

## Reprodukcja
`python generator_s10as.py p2 ../al ../al ../am ../as/p2`; `python generator_s10as.py p3 ../am/p3 ../an ../an ../as/p3`; `python generator_s10as.py p4 ../aq/p4 ../ar/key ../ar/matrix ../as/p4`. Następnie `python evaluate_s10as.py <folder> <keydir> <out>`. Tablice surowych wyników tylko dla zapytań z klucza zapisane w osobnym pakiecie pomiarowym. 586/586 regresji (4 nowe).
