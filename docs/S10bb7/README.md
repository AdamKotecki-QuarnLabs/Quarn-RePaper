# S10bb7 — zależność skuteczności nadruku od długości styku
19.12.2026 · v0.10.88 · brak promocji; transfer na fizyczne krótkie ścinki niepotwierdzony.

## Dane i protokół
Ponownie przeszukano źródła: [Saboia i Goldenstein, CCSD](https://www.ic.unicamp.br/~siome/papers/Saboia-CIARP-2014.pdf) opisują 12 fizycznie pociętych dokumentów z kluczem, lecz nie odzyskano działającego archiwum danych; [DocDataset](https://www.ece.lsu.edu/xinli/DocReassembly/index.html) jest paskowy; RePAIR dotyczy fresków, a nie papieru. Brak nowego rozłącznego materiału z kluczem cięcia krzyżowego. Nie wliczamy żadnych niepobranych danych. Protokół zapisany przed obliczeniami: [protocol.json](protocol.json).

A. DocDataset S10bb6: 122 fizyczne paski, trzy dokumenty, 119 kierunkowych styków. Obserwacja profilów w 3 oknach na długość 64/128/256/512 natywnych pikseli, te same pozycje w obrębie strony, po 357 zależnych prób na długość; kontrola całego profilu 119 prób. Brak sztucznego generowania nadruku. Krótsze okno to ograniczenie obserwacji istniejącej fizycznej krawędzi, a nie nowe fizyczne cięcie. Wszystkie inne ID z tej samej strony, orientacja i przybliżony rząd znane, identyczny zakres przesunięć ±24 px dla wszystkich metod; S02 obrys/nadruk odjęcie trendu przed ograniczeniem okna, S10bb6 stroke bez zmiany profilu. Wynik combined to średnia maksimów obrysu i starego nadruku, przesunięcia mogą być różne. Pozycja XY nieznana w tej próbie. Predykcje na anonimowych danych, hash przed oceną, osobny klucz, powtórzenie bajtowo identyczne.

B. DARPA P2–4: 15 archiwalnych potwierdzonych wizualnie par i dokładnie te same 360 podstawień niewłaściwych ID co S10bb5 (9 par rozwojowych P2/P3, 6 P4 odłożonych tylko w tym doświadczeniu; nie jest świeży transfer). 25 ID na korzeń, każda z dwóch orientacji, siatka 5×5 przesunięć ±12 px wokół średniej dwóch referencji, 18 750 hipotez. Pozycja środkowa znana z referencji, nie jest to swobodne wyszukiwanie w koszu. Geometry = exp(-loss) z S10bb5 bez kary za odległość od referencji; stroke = ciągłość ciemności 2–8 px wewnątrz brzegu względnie do 85. percentyla jasności, filtr 12 px, kosinus w rzeczywistym wspólnym zakresie z karą za brak pokrycia. Minimum 12 ważnych kolumn i 50% pokrycia, brak sygnału = 0. Mixed = .5/.5. Każde ID wybiera jedną najlepszą hipotezę; stroke nie mierzy przesunięcia normalnego, remisy rozstrzyga obrys, następnie kolejność siatki. ID+XY wymaga właściwego zwrotu i obu współrzędnych w ±6 px od zaokrąglonego środka dwóch przybliżonych referencji. Jest to diagnostyka lokalizacji względem niedokładnego klucza. Same-puzzle podstawienia oznaczają błędne ID w zadanej pozycji, a nie dowód, że nigdy nie są sąsiadami. Nie mierzymy precyzji automatycznej akceptacji. W stosunku do S10bb5 zmieniono zakres siatki i orientację pozytywów, nie porównujemy wyników między sprintami jako równoważnych metod.

## Wyniki A: Top3 na DocDataset
| Długość obserwacji | n | Obrys | Stary nadruk | S02 łączony | Nowy nadruk |
|---|---:|---:|---:|---:|---:|
| 64 px |357|15|54|41|48|
| 128 px |357|25|56|50|59|
| 256 px |357|27|58|51|88|
| 512 px |357|23|66|58|106|
| całość |119|10|36|29|52|

MRR starego vs nowego nadruku: 64 px .1623→.1560; 128 .1672→.1771; 256 .1821→.2393; 512 .2063→.2895; całość .2516→.4159. Przy 64 px nowy nadruk nie jest lepszy w Top3 i MRR niż stary (Top12 159→170). Na długich oknach poprawa wyraźna, ale tylko trzy dokumenty, zależne obserwacje, bez nowej replikacji. Znana pozycja skanowania upraszcza zadanie. Pełny profil kontrolny ma identyczną tolerancję przesunięcia jak okna, inną niż S10bb6, dlatego wyniki nie są bitowym replay S10bb6.

## Wyniki B: fizyczne ścinki
| Podział | Metoda | Top1 ID | Top3 ID | MRR | Top3 ID+XY | Poprawny zwrot+XY przy znanym ID |
|---|---|---:|---:|---:|---:|---:|
| P2/P3 (9) | geometry |0|4|.2611|2|4|
| P2/P3 (9) | stroke |0|1|.1370|1|6|
| P2/P3 (9) | mixed |2|5|.4313|4|7|
| P4 (6) | geometry |1|1|.2542|0|0|
| P4 (6) | stroke |0|0|.0673|0|4|
| P4 (6) | mixed |0|0|.1046|0|4|

Nowy sygnał sam nie przenosi przewagi na krótkie krawędzie DARPA; mieszanka poprawia diagnostykę P2/P3, ale pogarsza MRR P4. Znany ID z właściwym położeniem poprawia się w P4 z 0 do 4/6, jednak bez właściwego wyboru ID w Top3 to nie pomaga w rekonstrukcji. W prostokątnym bezwzorcowym przypadku geometria ma kilka jednakowo dobrych przesunięć stycznych (test odnotował jawny remis), zatem decyzja o pojedynczej pozycji nie jest dowodem pewności. Nie przesądzamy o minimalnej długości styku, nie zmieniamy progu P5 ani wag.

## Regresja i dryf
8 nowych testów; pierwszy test prostokątnego obrysu zakładał błędnie unikalne dx=0, zmieniono wyłącznie oczekiwanie testu na deterministyczny pierwszy remis, kod pomiaru bez zmian. Pełna regresja 682/682; oba przebiegi pomiaru bitowo identyczne. SHA zamrożonego modelu, runnera i protokołu P5 zgodne. P5 nie odczytano do pomiarów. Brak zmiany architektury, zakresu i celu. S10bb8: zamiast kolejnej iteracji wag na archiwalnej małej próbie, pozyskać nowe skany krzyżowe z pełnym niezależnym kluczem; przygotować test odtworzenia pozycji i błędnych połączeń przed rankingiem. Jeśli brakuje nowych danych, jawnie oznaczyć blok głównej walidacji. Rozważane CCSD i ręcznie podarte dokumenty z Augsburg — brak odzyskanego klucza/pliku. Nie zmieniamy bramki P5 i nie promujemy.

## Reprodukcja
```bash
PYTHONPATH=/tmp/repaper-deps OPENBLAS_NUM_THREADS=1 python current/short_edge_s10bb7.py strips_predict bb6/input bb7/strip_predictions.json
sha256sum bb7/strip_predictions.json
PYTHONPATH=/tmp/repaper-deps python current/short_edge_s10bb7.py strips_assess bb6/DocDataset.zip bb6/mapping.json bb7/strip_predictions.json bb7/strip_results.json
PYTHONPATH=/tmp/repaper-deps OPENBLAS_NUM_THREADS=1 python current/short_edge_s10bb7.py physical_run . bb5/control_input.json bb5/rows.json bb7/physical.json
```
Surowe macierze i wyniki pozycji w paczce pomiarowej S10bb7, bez redystrybucji obrazów źródłowych.
