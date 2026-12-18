# S10am · poszerzenie wyszukiwania i lokalne układy
18.12.2026 · v0.10.67. [Pomiary](evaluation.json) · [Układy](layout_evaluation.json) · [Ślepy test](blind_result.json) · [P3](p3_inventory.json).

## Protokół
Dane P2 z S10al, 369 regionów / 738 orientacji. Znany klucz częściowy 21 par / 42 kierunki, używany rozwojowo. Brak nowego strojenia wag sygnałów. Odtworzono dokładnie wszystkie identyfikatory, orientacje i lagi w top12 S10al. Dla każdej pary zachowano 3 maksima wyniku bazowego, separacja >15 pikseli w skali 1/2, plus po jednym maksimum osobnych sygnałów liniatury i obrysu (nie per se wykrywanie okresu liniatury). Top12/30/50 różnych fizycznych kandydatów według bazowego rankingu, wariant mieszany 30 bazowych + 10 liniatura + 10 obrys, oraz osobno rankingi tych dwóch cech. Zapisano obie orientacje w puli, do 5 lagów na orientację. Zamrożono macierz i predykcje przed oceną. Tolerancja 28,6 px. Bez uczenia.

| Pula | Jeden lag i orientacja | 3 lagi, ta sama orientacja | 5 lagów, ta sama orientacja | 5 lagów, obie orientacje |
|---|---:|---:|---:|---:|
| bazowa top12 | 8 | 9 | 9 | 10 |
| bazowa top30 | 13 | 16 | 16 | 17 |
| bazowa top50 | 15 | 18 | 18 | 20 |
| mieszana top50 | 13 | 16 | 16 | 18 |
| liniatura top50 | 3 | 5 | 5 | 9 |
| obrys top50 | 2 | 2 | 2 | 3 |

Wartości: potwierdzone ID + orientacja + lag / 42 kierunki; nie trafność pełnej strony. 20/42 odpowiada 12/21 fizycznym parom w co najmniej jednym kierunku (8 w obu). Na znanej parze bez ograniczenia rankingu: 28/42 przy pierwszym maksimum, 34/42 przy 3, 34/42 przy 5. Pozostałe 14/42 kierunków mają dostępny przybliżony lag w pełnej puli znanych par, lecz nie są w top50 z wariantami; 8/42 nie osiąga nawet tej granicy (możliwy błąd referencji, warunek pokrycia, krawędź/atrament, inny lag). Ten oracle używa klucza i nie jest predykcją. 34 400 fizycznych kandydatów w top50, 318 070 różnych hipotez położeń i orientacji; 688 korzeni z propozycjami, 50 pustych. Obliczenie macierzy 92,47 s CPU, pomiar jednej sesji. Pula 12/30/50 zwiększa koszt późniejszej oceny, a nie koszt całego przebiegu FFT, który policzono raz.

## Lokalne układy
Bez klucza rozwinięto każdą orientację do trzech układów po 4 fragmenty (łańcuch boczny, nie pełna geometria 2D). Brak powtórzenia ID fizycznego, różnorodność pierwszego sąsiada, suma lokalnych ocen. Dla każdego z 688 korzeni 3 układy, pozostałe 50 to stan bez rozszerzenia. Tylko 3 maksima porównywalnego wyniku bazowego dla każdej orientacji; nie jest to semantyczna ocena całej strony. Diagnostyka opóźnionego odrzucania została **dodana po** wyniku pierwszego wariantu; 12 układów w pętli, ostatnie top3.

| Rozwinięcie | Pierwszy top1 /42 | Pierwszy top3 /42 | Wszystkie unikalne potwierdzone kierunki w zachowanych układach | Odwiedziny |
|---|---:|---:|---:|---:|
| top12 / beam3 |2|4|4|346748|
| top50 / beam3 |2|4|4|1444707|
| top50 / beam12→3 |1|2|3|5159766|

Zero układów zawierających dwa potwierdzone połączenia w niepełnym kluczu. Szersze drzewo i opóźnienie redukcji nie pomagają przy tej samej sumie lokalnych ocen. Nie utożsamiamy pozostałych styków z błędami. Trzy alternatywy nie stanowią rekonstrukcji całego dokumentu. Następny etap: wybór z szerszej puli przy niezależnym dowodzie (np. wielostykowa spójność i agent), nie ponowne samo sumowanie lokalnych ocen.

## Ślepy test poszerzonego wyszukiwania
Wykluczono wszystkie fizyczne korzenie i nieskierowane pary opcji z blind S10al. 9 plansz: 6 celowo wzbogaconych przypadków dostępnego odzysku poza wcześniejszym top12 ID+lag, 3 nieznane, 0 zachowania (po wykluczeniach brak dostępnego kontrolnego przypadku zachowania). Znany kandydat z top50 obu orientacji i pięciu lagów, lider stary i trzeci odrębny fragment; losowa kolejność. Świeży agent oglądał tylko anonimowe obrazy. 9 wyborów. Baseline 0, agent 4, agent+obrys 3. 5 podmian agenta, bramka przepuściła 4, odrzuciła potwierdzony odzysk. Nie ma możliwości pomiaru ochrony prawidłowych wcześniejszych liderów; nieznane nie są fałszywymi trafieniami. Bramka nie może być uniwersalnym filtrem, bez promocji. Selekcja pozytywnych przypadków z klucza jest tylko diagnostyką, nie naturalną trafnością top3.

## Nowy materiał referencyjny i przygotowanie P3
Działająca kopia [Winning Teams Submissions](http://www.johnculp.net/sc/dnloads/Winning%20Teams%20Submissions.pdf) oraz [Honorable Mentions](http://www.johnculp.net/sc/dnloads/Honorable%20Mentions.pdf) z archiwum Johna Culpa, PDF 8 i 18 stron, zweryfikowane SHA256 w references.json. Na stronie 4 zwycięzców P3: oryginał 788×1132 oraz częściowa rekonstrukcja 1024×908 z przestawionymi grupami. Nie można stosować jednego globalnego przeliczenia pozycji między nimi; potrzebna lokalna rejestracja poszczególnych grup. P2 ma także lepsze obrazy referencyjne na stronie 3; stary klucz nie został podmieniony. P4–5 zawarte w PDF, nie oceniano. Surowe PDF zachowano prywatnie w folderze danych DARPA.

P3 pełna segmentacja 444+363+298 = 1105 regionów, tyle co wcześniejsza półskala; 0 flag wg starej reguły, nie dowód prawdziwej liczby. Mediana 42×230 px (P2 78×656), dlatego przeliczenie z P2 do 1/2 skali powodowałoby utratę większości regionów przez próg szerokości >25. S10an predefiniować skalę na podstawie **nieetykietowanych rozmiarów** (P3 1:1, zmienna długość FFT do maksymalnej wysokości) i zamrozić przed budową klucza/testem. P3 nie oceniano ani nie dostrajano na kluczu. Zachowujemy osobną bramkę S10d.

## Reprodukcja
`python search_s10am.py ../al ../am`; `python evaluate_s10am.py ../al ../am`; `python beam_s10am.py ../am`; `python delay_s10am.py ../am`; `python evaluate_layout_s10am.py ../al ../am`; `python blind_s10am.py ../al ../am`; po zapisaniu choices i SHA256 `python assess_blind_s10am.py ../al ../am`; `python prepare_p3_s10am.py ../sources_ak/puzzle3.zip ../am/p3`. Dane pomiarowe zapisane oddzielnie od repo.
\nRegresja: 559/559 testów (6 nowych). Bez promocji; wariant top50 z alternatywami kandydatem do niezależnego pomiaru na P3.
