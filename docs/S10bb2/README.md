# S10bb2 · dwustopniowa rejestracja i próba klucza P5 · v0.10.83
19 grudnia 2026. Przygotowanie walidacji, brak promocji i brak predykcji P5.

## Metoda
Niezmienione hashe modelu, runnera i protokołu S10ba. Zmieniono wyłącznie referencyjny kalibrator. W porównaniu z S10bb zamiast pełnej mapy maskowanego NCC przy 0.6 zastosowano dwustopniowy NCC: kandydaci na 0.5 i siatce .240–.440, następnie lokalna optymalizacja pozycji w oryginalnym rastrze, skala ±.0125 wokół każdej propozycji. Kosinusowe NCC z dwóch niemaskowanych korelacji (licznik i energia referencji w masce) zweryfikowano numerycznie wobec OpenCV TM_CCORR_NORMED z maską. Osobne wyszukiwanie dla obu widoków i obu orientacji; zachowane 6 najlepszych odrębnych położeń na stronę oraz po 1 z każdej kombinacji 2 orientacji i 3 pasm skali. To przybliżony shortlist, nie pełne przeszukiwanie w pełnej rozdzielczości; pozostały szerokoskalowe alternatywy. Weryfikacja pokrycia papierem >=82%, progi NCC >=.62, margines >=.035, odległość <=12 px bez zmian. Po dopasowaniu obu widoków zastosowano kontrolę obszaru grupy SIFT z zapasem 55 px, analogicznie do wcześniejszego S10an. Wszelkie położenia odniesiono do oryginału, drugi widok przekształcony zamrożoną macierzą S10ba.

Najpierw powtórzono wszystkie 80 z S10bb oraz 160 nowych regionów o energii pisma >=500 (seed 51083). Następnie 1000 dalszych z tej samej permutacji, bez duplikatów po wykluczeniu poprzednich prób. Razem 1240 różnych regionów, w tym 1160 nowych. Próbę wzbogacono o pismo, nie reprezentuje wszystkich ścinków. Wszystkie użyte PNG sprawdzono SHA256 wobec CSV w workerach. Protokół, model i runner nie uczestniczyły w obliczaniu lokalizacji. Nie generowano predykcji.

## Wynik
| Próba | N | Zgodne oba widoki | Po kontroli grupy |
|---|---:|---:|---:|
| Powtórzenie |80|4|4|
| Nowa próba (wzbogacona w pismo) |1160|51|50|
| Łącznie|1240|55|54|

Zachowano wszystkie 3 wcześniejsze lokalizacje; jedna dodatkowa na powtórce. 80 powtórek trwało 7.8 s z 6 procesami wobec 115.1 s w S10bb (1 proces i raster .6), ~14.8x krótszy czas ścienny, nie izolowany benchmark algorytmu. 240: 23.2 s, 1000: 81.9 s (8 procesów); czasy bez wstępnego doboru próby. Nie mierzono utraty prawdziwych lokalizacji niezależnie od poprzedniego pilotażu.
 
| Strona | Lokalizacje | Mediana skali oryginał / rekonstrukcja | Zakres oryginał |
|---|---:|---:|---:|
|1|34|.3275 / .3275|.3025–.3400|
|2|5|.3275 / .3275|.3025–.3275|
|3|15|.3275 / .3275|.2400–.4400|

Mediany sugerują wspólną fizyczną skalę około 0.3275 (obraz oryginału / skan ścinka). Strona 2 ma niewiele danych, strona 3 wyraźne skrajne dopasowania; nie zatwierdzono każdej lokalizacji ani skali jako prawdy. Brak ręcznej i niezależnej kontroli całej listy. Zgodność dwóch widoków nie jest niezależnością dokumentów. Wskaźniki nie są recall, precyzją ani skutecznością rekonstrukcji.
 
## Klucz par
Sprawdzono wszystkie uporządkowane pary 54 roboczych lokalizacji, tylko wspólna grupa; oba widoki, pozytywny dy, abs gap <=20, overlap >=.60, różnica dx <=12, następnie maska S10ax. Wynik: 0 par spełniło kryteria, 0 strict i 0 potwierdzonych. Zachowano wyłącznie zapieczętowany PUSTY klucz jako dowód negatywnego wyniku tej próby (nie klucz do wykonania transferu). Brak plansz par do recenzji. 
Nie zmieniamy progu 20 par/2 grup i nie uruchamiamy predykcji. Nie twierdzimy, że P5 nie zawiera prawidłowych styków: próba nie objęła całej puli, ścinki są rozproszone w przestrzeni, a dobór wg pisma faworyzuje wnętrza wierszy tekstu.

## Decyzja i następny krok
S10bb3: poszukiwanie ukierunkowane referencyjnie wokół każdego z 54 roboczych położeń, na obu krótkich krawędziach. Utworzyć lokalne okna sąsiedztwa z zakresu skali i niepewności, przeszukać całą pulę także o małej energii pisma, niezależnie od modelu par. Następnie najlepsze propozycje zweryfikować pełnym globalnym dopasowaniem obu widoków i geometrią; odrzucać niejednoznaczne, zwłaszcza bez pisma. Utrzymać kryteria S10ax i oddzielić przegląd. Zatwierdzenie skali wymaga sprawdzenia skrajnych dopasowań. Bramka S10ba bez zmian; audyt dryfu: zakres udokumentowanej rekonstrukcji, bez wypełniania brakującej treści, model bez zmian.

## Regresja
647/647 (6 nowych testów; 15.609 s), PyTorch 2.6.0+cpu, OpenCV 5.1.0.95. Ostrzeżenia nie są błędami. Pełne surowe wyniki i źródłowe hashe w osobnej paczce pomiarowej; tutaj podsumowanie i wszystkie 55 zgodnych wyników przed kontrolą grupy.
 
## Reprodukcja
```bash
PYTHONPATH=/tmp/repaper-deps python current/register_s10bb2.py ba/p5 ba/ref ba/reference_calibration.json bb/pilot.json bb2 --n 160 --workers 6
PYTHONPATH=/tmp/repaper-deps python current/register_s10bb2.py ba/p5 ba/ref ba/reference_calibration.json bb/pilot.json bb2/expanded --n 1000 --workers 8 --exclude bb2/registration.json
PYTHONPATH=/tmp/repaper-deps python current/key_s10bb2.py ba/p5 ba/ref bb ba/reference_calibration.json bb2/key bb2/registration.json bb2/expanded/registration.json
PYTHONPATH=/tmp/repaper-deps python current/report_s10bb2.py ba/reference_calibration.json bb2/key ba/ref bb2/summary.json output/RePaper_S10bb2_rejestracja.png bb2/registration.json bb2/expanded/registration.json
```
