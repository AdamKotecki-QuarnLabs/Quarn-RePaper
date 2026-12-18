# S10an · niezależny transfer DARPA 3
18.12.2026 · v0.10.68.

## Protokół
P3: trzy oryginalne skany 400 DPI, 1105 regionów, 2210 orientacji. Wagi cech niezmienione względem S10am. Pełna skala P3 (mediana 42×230 px), P2 w połowie skali (mediana 39×328 px). Tylko przeliczenie geometrii proporcją median wysokości .7012: minimalne pokrycie 77→54, separacja maksimów 15→11, margines 9→6, tolerancja błędu przesunięcia 14.3→10 px w efektywnej skali. Próg szerokości >25 zachowany, względem porównywalnej mediany szerokości. Wagi sygnału, metody rankingu, progi koloru, liczba maksimów i warianty niezmienione. FFT osobno dla dwóch grup długości, bez aliasingu kołowego; przeszukanie pełnego zakresu lagów zgodnych z minimalnym pokryciem. Predykcja nie ma dostępu do plików referencji. Zapisano hash kodu przed obliczeniami oraz hash macierzy i predykcji przed oceną. Nie wykonywano strojenia po wynikach.

## Referencja
Dwa obrazy z PDF zwycięzców (strona 4, SHA256 w S10am/references.json). Oryginał 788×1132; częściowa rekonstrukcja 1024×908. Są to dwa widoki tego samego dokumentu, nie dwa niezależne dokumenty. Skale rejestracji z okresu siatki (33.4 px oryginał, 99 px skan) i lokalnych transformacji SIFT (około .75–.79 względem oryginału). Oddzielne dopasowanie atramentu szablonem w obu orientacjach i trzech skalach do każdego obrazu. 630 regionów wystarczająco bogatych w atrament; 77 zgodnych rejestracji (wynik ≥.62, margines nad innym miejscem ≥.035 na obu obrazach, zgodna orientacja i odległość od lokalnej transformacji ≤12 px). Obliczenia referencyjne rozpoczęto równolegle z przeszukiwaniem już zamrożonego kodu; bez odczytu predykcji. Kandydat styku: szczelina ≤3 px w oryginale i ≤4 px w rekonstrukcji, pokrycie ≥54 px w skali skanu, rozbieżność lagów ≤20 px. Ręczny przegląd plansz niezależnie od rankingu, brak automatycznego traktowania nieznanych jako błędów.

16 kandydatów na styk, 15 zachowanych po oględzinach. Odrzucono jeden obszar P3-2-150 wyglądający na dwa połączone fragmenty (nie wykryty przez wcześniejszą prostą flagę segmentacji). Klucz częściowy obejmuje 30 kierunków, 29 korzeni. Macierz zamrożono przed wygenerowaniem par, predykcje zamrożono przed zatwierdzeniem klucza. Ostateczny klucz utrwalono przed oceną. Tylko przybliżony klucz położenia dla bogatych w atrament fragmentów, nie pełna prawda ani reprezentatywna próba losowa.

## Wyniki
| Pula | Jeden lag i orientacja | 3 lagi, ta sama orientacja | Obie orientacje, do 5 lagów |
|---|---:|---:|---:|
| top1 |0|0|0|
| top3 |4|4|4|
| top12 |6|6|6|
| top30 |10|10|10|
| top50 |10|10|10|

ID + orientacja + lag w tolerancji 10 px / 30 kierunków. Top50 odnajduje 5/15 par w obu kierunkach. Pula mieszana 10/30, sam ranking liniatury 2/30, obrysu 2/30. Znana para (oracle, nie predykcja): pierwsze maksimum poprawne 26/30, trzy maksima 30/30, pięć 30/30. Czułość top50 na tolerancję 5/10/15/20 px: 4/10/10/10. 107800 fizycznych kandydatów w top50 (2156 korzeni z propozycjami, 54 puste); czas macierzy 365,95 s CPU na tej sesji (nie obejmuje serializacji rankingu). Top50 zwiększa pokrycie z 20% do 33,3% względem top12, ale alternatywy nie powiększyły pokrycia przy tej samej puli. P2 20/42 z alternatywami; P3 10/30, inny rozmiar i rodzaj dokumentu, klucze częściowe, brak podstaw do ogólnego porównania dokładności dokumentów.

Diagnostyka po zamrożonym teście: pełny ranking fizycznych ID (bez wymogu orientacji i lagów) zawiera prawidłowe ID w top100 17/30, top200 27/30, top500 30/30. Mediana pozycji 85, maksimum 414, 0 nierankingowanych. Wynik pokazuje, że główne wąskie gardło w tej próbie leży w wyborze fizycznego sąsiada, a nie estymacji przesunięcia znanej pary. **Nie promujemy** wariantu. Następny S10ao: 200 kandydatów na korzeń i niezależna ocena spójności kreski/siatki i wielostykowego kontekstu, porównanie z dotychczasowym rankingiem na rozwojowych P2/P3; P4 pozostawić niezależnym testem. Nie obiecujemy skuteczności semantyki bez ślepego pomiaru. Bramka S10d bez zmian. Pominięto test agenta dla tego sprintu — cel to transfer samego generatora.

## Reprodukcja
`python search_s10an.py ../am/p3 ../an`; `python reference_s10an.py ../am/p3 ../am/ref ../an`; `python key_s10an.py ../am/p3 ../am/ref ../an`; zatwierdzenie par wg key_review.json i zapis key.sha256; `python evaluate_s10an.py ../am/p3 ../an`; `python diagnose_s10an.py ../am/p3 ../an`. 565/565 testów, 6 nowych. Dane i wizualizacje pomiaru poza repo.
