# S10ar · niezależny transfer DARPA 4
18.12.2026 · P4 nieobecny w zbiorze treningowym, walidacyjnym i testowym modeli S10ap/S10aq (sprawdzono ID z sześciu plików NPZ). Bez strojenia modelu i wag na P4. Zmiana wyłącznie geometrii predeklarowanej w S10aq (37 px wspólnych wierszy, 7 px separacji maksimów, 4 px marginesu, 7 px tolerancji, szerokość ważnego wiersza >25 px). 2317 regionów, 2 wyłączone flagą segmentacji, 4630 orientacji. 21 427 640 uporządkowanych par orientacji różnych regionów (przed filtrowaniem ważności i pokrycia).

## Wykonanie macierzy
S10an: niezmienione profile, wagi, korelacja FFT, grupowanie długości, typy i kolejność operacji. Serialny przebieg zatrzymano na rzecz równoległego wykonania z checkpointem (wiersze S i D zapisywane przed flagą done). Kontrola na 29 regionach P4 (deterministyczna próbka rozłożona po długościach, plus 4 najdłuższe, po deduplikacji): tablice ids/S/D bitowo identyczne w wykonaniu serialnym i równoległym. Regresja dodatkowo porównuje sztuczną próbkę obu grup długości i sprawdza wznowienie. Wykonawca korzysta z procesów fork i współdzielonych niezmiennych spektrów; checkpoint jest bezpieczny przy zwykłym przerwaniu procesu, nie deklaruje odporności na fizyczną utratę dysku. Zmiana liczby procesów 4→6 z zachowaniem checkpointu 1721/4630. Model S10aq/S10ap i ranking są identyczne jak w S10aq. P4 model nie ma dostępu do plików referencji.

## Referencja
PDF zwycięzców, hash dokumentu w S10am/references.json, strona 5, dwa obrazy 1080×1397 i 877×1400. Oryginał i częściowa rekonstrukcja tego samego dokumentu (nie dwie niezależne prawdy). W odręcznej notatce brak regularnej siatki. Do klucza: obrócono oryginał o 3.3° zgodnie z transformacją SIFT; 6 lokalnych transformacji z 13–88 inlierami, skale .6925–.7003. Skale rejestracji względnej określone z 8 pilotażowych ścinków bogatych w atrament (wyłącznie budowa referencji, bez predykcji): oryginał .29/.305/.32, rekonstrukcja .202/.212/.223. Ich dokładność nie jest znana. Oddzielne dopasowanie szablonów do dwóch widoków w obu orientacjach (progi S10an: min .62, margines .035, projekcja ≤12 px); 2297 regionów z energią atramentu ≥100, 166 zgodnych rejestracji. Kandydat styku: szczeliny ≤2.5/2 referencyjne px, pokrycie ≥37 w skali skanu, rozbieżność lagów ≤12 px, lag klucza średnią obu widoków. 22 kandydatów; wszystkie zachowane po przeglądzie plansz bez predykcji. 43 różne regiony, 44 kierunki. Trzy pary różnią się barwą adnotacji między dwoma widokami dokumentu, ale skala i kształt napisów są zgodne. Klucz przybliżony, częściowy, preferuje ścinki bogate w atrament. Nieznane pary NIE są negatywami.

## Odtworzenie
Z katalogu repozytorium: `python matrix_s10ar.py ../aq/p4 ../ar/matrix --workers 6`; `python learn_s10aq.py rerank ../aq/p4 ../ar/matrix ../ap/model ../aq/model ../ar/rank 1 37`. Niezależnie: `pdfimages -f 5 -l 5 -j ../am/winning.pdf ../ar/ref/p4`, `python reference_s10ar.py ../aq/p4 ../ar/ref ../ar/key --workers 4`, `python audit_s10ar.py ../aq/p4 ../ar/ref ../ar/key`; zatwierdzenie klucza po przeglądzie plansz i zapis sumy SHA256. Po zamrożeniu predykcji i klucza: `python evaluate_s10ar.py ../aq/p4 ../ar/key ../ar/rank ../ap/model ../aq/model`; `python diagnose_s10ar.py ../aq/p4 ../ar/matrix ../ar/key ../ar/rank`. Pełna macierz i predykcje poza repo; pliki JSON wyników i sumy kontrolne w repo. 582/582 testów regresji (2 nowe). Bramka fizyczna S10d bez zmian.

## Wynik niezależnego testu
8 816 315 deduplikowanych hipotez, 44 kierunki w 43 korzeniach. 128.18 s rerank (do serializacji). Macierz ukończona z checkpointu, SHA256 7046d077c8230112df46ae20d346fc8af90a7f15435fadfaa131c700cb0919ce. Odczyt obu zamrożonych modeli i plików podziałów potwierdził zero wspólnych ID z P4.

| Metoda | Top1 | Top3 | Top12 |
|---|---:|---:|---:|
| bazowa |0|0|0|
| S10ap blend |0|0|1|
| S10ap względny |0|0|1|
| S10aq sam model |0|0|0|
| S10aq blend |0|0|1|
| S10aq względny |0|0|1|

ID + orientacja + lag w tolerancji 7 px / 44; tolerancje 3.5, 14 i 21 px dają dokładnie te same liczby. Żadna para nie jest odnaleziona w obu kierunkach. Pula bazowa fizycznych ID (bez wymogu orientacji i lag): top12 0/44, top30 1/44, top50 2/44, top100 2/44, top200 2/44, top500 12/44, pełna 44/44. Oracle (znane ID i orientacja, nie predykcja) przy 1 maksimum 18/44, 3 maksimach 26/44, 5 maksimach 26/44. Realnie dostępne poprawne ID, orientacja i lag w top200 z alternatywami: 2/44. Wniosek: dotychczasowe generowanie kandydatów nie generalizuje na P4; nawet idealny reranker z ograniczeniem do top200 nie poprawi wyniku powyżej 2/44 w tej próbie. Istotna pozostaje także estymacja przesunięcia znanej pary (26/44, nie 44/44). P4 różni się treścią, geometrią i wielkością puli; ten test nie izoluje przyczyn. Nie promujemy. Nie deklarujemy kompletnej rekonstrukcji ani ogólnej dokładności na dokumentach.

S10as: nowy generator kandydatów oparty o cechy 2D kontynuacji kresek i kolor atramentu, z zachowaniem morfologii krawędzi. Rozwój na P2/P3/P4 (P4 po tym teście nie jest już niezależnym holdoutem); P5 zachowany jako nowy niezależny test. Porównanie pokrycia top200 i oracle lag przed dalszą oceną semantyczną; osobny test puli z porównywalnymi rozmiarami dla rozdzielenia efektu skali. Bramka S10d bez zmian. Audyt dryfu: cel, zakres i architektura projektu bez zmian; poprawiamy etap wyszukiwania zamiast mnożyć modele rerankingu.
