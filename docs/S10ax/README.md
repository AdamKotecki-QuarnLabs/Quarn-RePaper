# S10ax · pionowe styki, v0.10.78
19 grudnia 2026. Pilot diagnostyczny, bez promocji.

## Klucz i protokół

Z odzyskanych rejestracji względem dwóch referencji (P2 90, P3 77, P4 166 zgodnych fragmentów) wyodrębniono 6/6/7 potencjalnych styków góra–dół. Kryteria: zgodność orientacji, wspólna grupa P3/P4, odstęp prostokątów ±20 px, pokrycie poziome >=60% w obu rejestracjach, różnica dx <=12 px. Zaostrzony klucz: w obu rejestracjach mediana odstępu masek ±10 px, q10 >=−14, q90 <=30. Próg ustalono po inspekcji geometrycznej, przed wyliczeniem rankingu. Otrzymano 1/5/3 par (2/10/6 kierunków, obrót całej pary o 180°). Nie stanowi to finalnego, niezależnego klucza: P2 nie odzyskano obrazów referencyjnych, P3 obejrzano oba, P4 jeden; przegląd przez tego samego agenta. Niewybrane kontakty nie są automatycznie negatywami. Raportuje się obie grupy.

Zamrożono key.json przed oceną. Model otrzymuje fragmenty (369/1105/2315 ID), a nie rejestrację. Oceniono dokładny kod funkcji S10aw/S10av (wydzielony przez AST bez importowania zależności treningowych). P2 skala .5, PIL BOX zamiast cv2 INTER_AREA ze względu na niedostępność OpenCV; wyniki P2 nie stanowią bitowej reprodukcji S10aw. P3/P4 skala 1. Baseline: 32 orientacje, wybór 4 unikatowych ID. Wide: 200 orientacji, 50 ID i cięcia top4/12/50. Poprawne położenie: ID + orientacja + |dx−dx_ref| <=10 i |dy−dy_ref| <=15 natywnych px. Średnia dwóch rejestracji; wynik wrażliwy na ich niepewność. Nie używano P5.

## Pomiar
Liczby ID / ID+orientacja / ID+orientacja+XY.

| Zbiór | N | Baseline top4 | Wide top12 | Wide top50 |
|---|---:|---|---|---|
| P2 wszystkie | 12 | 1/0/0 | 2/1/0 | 4/3/0 |
| P3 wszystkie | 12 | 0/0/0 | 0/0/0 | 1/1/1 |
| P4 wszystkie | 14 | 0/0/0 | 0/0/0 | 2/1/1 |
| Wszystkie | 38 | 1/0/0 | 2/1/0 | 7/5/2 |
| P2 ostrzej | 2 | 1/0/0 | 1/0/0 | 1/0/0 |
| P3 ostrzej | 10 | 0/0/0 | 0/0/0 | 1/1/1 |
| P4 ostrzej | 6 | 0/0/0 | 0/0/0 | 2/1/1 |
| Ostrzej | 18 | 1/0/0 | 1/0/0 | 4/2/2 |

W ostrzejszym kluczu prawidłowa orientacja jest w deskryptorowym top32 0/18, top200 3/18. W całym zbiorze 2/38 i 9/38. Wide top4 0/38. Wąskie gardło to pula i orientacja, nie tylko końcowy ranking. To częściowy klucz, nie pomiar precyzji ani wydajności pełnej rekonstrukcji. Kierunki zależne, bez wnioskowania statystycznego.

## Następny krok
S10ay: nowy generator krótkich krawędzi (znormalizowane komplementarne obrysy, głosowanie przesunięcia, cechy koloru/papieru; porównać przy identycznym budżecie orientacji). Zamrozić warianty, zmierzyć pokrycie przed rankingiem, włączyć kontrolę trafień orientacji i X/Y. Uzupełnić brakujące referencje P2/P4 i niezależną kontrolę klucza; P5 pozostawić jako nietknięty transfer. Bez promocji; pełna bramka fizyczna S10d pozostaje niezmieniona.
Audyt dryfu: zakres rekonstrukcja i weryfikowalność, bez generowania brakującego tekstu. Nie rozszerzono celu.

## Reprodukcja
```bash
python key_s10ax.py p2 ../al ../al ../ax/p2
python key_s10ax.py p3 ../am/p3 ../an ../ax/p3
python key_s10ax.py p4 ../aq/p4 ../ar/key ../ax/p4
python -c "from evaluate_s10ax import seal; from pathlib import Path; seal(Path('../ax'))"
python evaluate_s10ax.py ../ax ../al ../am/p3 ../aq/p4
python -m unittest test_s10ax -v
```
5/5 nowych testów. Pełna próba regresji: 369 pozycji, 50 błędów importu (42 cv2, 8 torch); 319 wykonanych bez błędu. Nie można potwierdzić pełnej regresji 611 testów. Poprzedni raport 606/606 pozostaje historyczny.
