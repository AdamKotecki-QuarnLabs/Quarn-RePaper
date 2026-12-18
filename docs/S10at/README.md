# S10at — lokalne zdarzenia kreski

18 grudnia 2026 · v0.10.74 · pilot rozwojowy, bez promocji.

Hipoteza: pojedyncze przecięcia atramentu z brzegiem mogą być bardziej rozróżniające niż korelacja ciągłego profilu, zwłaszcza dla nieregularnego pisma. Testujemy na tych samych fizycznych zbiorach P2, P3, P4; P5 pozostaje niezależny i nieodczytany. Klucz ustala korzenie i jest używany do oceny, lecz etykiety partnerów nie wchodzą do generatora. Nie jest to rekonstrukcja całych stron.

## Metoda
Maksimum profilu ciemności i 0,7 maksimum kanałów koloru; piki o wysokości >=0,075, prominence >=0,035, odstęp >=3 px; maks. 64 zdarzenia. Deskryptor 11 składowych: kierunek i relacje koloru, log szerokości, siła i cztery próbki kształtu sąsiedztwa. Waga pierwiastkowa prominence × siła (szczegóły w kodzie), gaussowska zgodność deskryptorów z progiem 0,08. Głos na różnicę położeń z jądrem [.35,.75,1,.75,.35]. Maski nakładania przez FFT i dotychczasowe ograniczenia geometrii. Trzy rozdzielone przesunięcia; trzy tryby głosowania: surowy, normalizowany i ważony odrębnością. Porównanie zamrożone przed oceną: interleaving/RRF koloru i odrębności, budżet 200 fizycznych partnerów (maks. 6 przesunięć zamiast 3). 

## Wyniki
Kierunki P2/P3/P4: 42/30/44; korzenie 41/29/43; pule fizyczne 369/1105/2315. W każdej komórce P2/P3/P4.

| Metoda | Top200 ID | Top200 ID+lag | Oracle lag znanej pary |
|---|---|---|---|
| Baseline | 38/27/2 | 32/27/2 | 34/30/26 |
| Baseline raw | 40/26/4 | 33/26/4 | 34/30/26 |
| S10as color | 41/27/9 | 36/27/7 | 36/30/28 |
| S10as fused | 39/28/8 | 35/28/6 | 36/30/30 |
| Vote | 35/23/17 | 22/12/13 | 28/14/24 |
| Normalized | 35/12/14 | 21/6/10 | 28/14/24 |
| Distinct | 36/20/14 | 22/11/11 | 28/18/22 |
| Color + distinct union | 40/26/12 | 34/26/11 | 36/30/34 |
| Color + distinct RRF | 40/26/12 | 34/26/11 | 36/30/34 |

Ścisły top12: color 13/7/1, vote 9/0/0. Przy porównywalnej puli 369 partnerów i top50 P4 color 25%, vote 49%; P2 69→52,4%, P3 88,3→73,9%. Mediana liczby zdarzeń korzenia 8/6/7; lewej krawędzi 6/2/8. Czas CPU 6,34/11,26/26,48 s.

Diagnostyka po ocenie (eksploracyjna): na P4 z 9 trafień color i 17 vote wspólne 6, dodatkowe vote 11, tylko color 3, łącznie 20 przy maks. 400 pozycjach; poprawne przesunięcie w odpowiedniej gałęzi 16, oracle 34. Przy wspólnym limicie 200 raw union 13 ID / 11 aligned, RRF 12/10. Top400 odpowiednio color 12/9, vote 25/16, raw union 21/18, raw RRF 21/18. Fuzja nie jest bezwarunkowo korzystna; 6 lagów vs 3 to dodatkowy koszt. Przykładowe obrazy pokazują pary o znanym ID/orientacji, nie niezależne rekonstrukcje.

Wniosek: przydatny uzupełniający generator na P4, nie zastępuje S10as na P2/P3 i nie rozwiązuje top3. P2–P4 są rozwojowe, bez wnioskowania o całej populacji dokumentów. Champion bez zmian. S10au: warunkowa alokacja kandydatów według cech obserwowalnych (gęstość, okresowość, zgodność lokalna), bez zakodowanego ID zbioru; porównać równe budżety, P5 dopiero po zamrożeniu. Zakres bez dryfu: odtwarzanie fizycznych połączeń z kontrolą pochodzenia.

## Reprodukcja
W katalogu repo, z artefaktami poprzednich sprintów w katalogach sąsiednich:
```bash
python generator_s10at.py p2 ../al ../as/p2 ../at/p2
python generator_s10at.py p3 ../am/p3 ../as/p3 ../at/p3
python generator_s10at.py p4 ../aq/p4 ../as/p4 ../at/p4
python evaluate_s10at.py ../al ../al ../as/p2 ../at/p2
python evaluate_s10at.py ../am/p3 ../an ../as/p3 ../at/p3
python evaluate_s10at.py ../aq/p4 ../ar/key ../as/p4 ../at/p4
python diagnose_s10at.py ../al ../al ../as/p2 ../at/p2
python diagnose_s10at.py ../am/p3 ../an ../as/p3 ../at/p3
python diagnose_s10at.py ../aq/p4 ../ar/key ../as/p4 ../at/p4
python -m unittest discover
```
590/590 testów, 4 nowe. Skróty zamrożonego generatora i evaluator(a), dane zbiorcze oraz logi w tym katalogu. Pełne macierze głosów, szczegółowe oceny i skróty w RePaper_S10at_pomiary.zip.
