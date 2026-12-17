# S08k · Gdzie zaczyna się strona?

**17 grudnia 2026 · v0.9.10.** Z trzech proponowanych zmian jedna przywróciła pełną kolejność, na D3/D028. Na D3/D074 pokrycie nadruku oryginału spadło o 10,38 punktu procentowego. Pozostawiamy S08i jako wersję odniesienia. Metoda spełniła warunki do dalszego badania, lecz wynik na tych samych kartkach nie uzasadnia automatycznego stosowania.

[Plan i warunki](protocol.md) · [Sumy przed oceną](code.sha256) · [Decyzje i sumy obrazów](locked.json.gz) · [Reguły](summary.csv) · [Wszystkie strony](pages.csv) · [Zmiany](changes.csv) · [Porównania obrazów](whole.csv) · [Osiem przesunięć](rank.csv)

## Przebieg

Odtworzyliśmy z archiwum [DeepRec-PR20](https://drive.google.com/file/d/1hWpdOemB4ERppMBYRgKItK5zoGgy_qc3/view) wszystkie 120 rekonstrukcji S08i, korzystając z 507 pasków D2 i 2292 pasków D3. Wyłącznie skany fizycznych pasków i ich maski. Każdy komplet pochodził z jednej strony, orientacja była znana. Program wyboru otrzymał przetasowane obrazy bez nazw. Nie zmieniał kolejności cyklicznej. Przenosił początkową grupę pasków na koniec o ile dotychczasowe końce do siebie pasowały, a znaleziony styk był wyraźnie słabszy od pozostałych. Zmiana kolejności powoduje też ponowne dopasowanie pionowe w S08i.

Przed otwarciem skanów odniesienia zapisaliśmy wszystkie 120 obrazów bazowych i 20 odmiennych propozycji. SHA-256 nieskompresowanego pliku locked.json wynosi `12b5de5439d72ebfeaf20e15617ffa9673a7213efe0c7ed6ff51934d129f60e5`. Odtworzone PNG, ich kolejności, lokalne oceny i pełne porównania bazowe są identyczne z S08i. Geometrię całych 140 obrazów oceniono od nowa zgodnie z [S08i](../S08i/whole_plan.md). Udało się dopasować 139, w tym wszystkie obrazy głównej próby. Kontrolny D3/D016 z przesunięciem o 6 ma puste pola. Do lokalnej oceny użyliśmy niezmienionych [pomiarów nadruku na poszczególnych paskach](../S08i/bands.csv.gz) w nowej kolejności. Progi tej oceny pozostawiliśmy bez zmian.

## Wynik

| Reguła | Zmian | Naprawy z 8 | Utrata ze 104 | Pełna kolejność ze 120 | Poprawne styki z 2679 |
|---|---:|---:|---:|---:|---:|
| S08i | 0 | 0 | 0 | 104 | 2644 |
| Oba pasy, główna | 3 | 1 | 0 | 105 | 2645 |
| Bez progów | 18 | 2 | 9 | 97 | 2636 |
| Szeroki pas | 5 | 1 | 1 | 104 | 2644 |
| Wąski pas | 2 | 1 | 1 | 104 | 2644 |
| Zgodność trzech ocen, po wynikach | 1 | 1 | 0 | 105 | 2645 |

Numeracja wskazuje 19/20 pełnych układów w D2 i 86/100 w D3 dla metody głównej. W ośmiu pozostałych przypadkach z błędami innymi niż przesunięcie początku metoda główna nic nie zmieniła. Kolumna needed wskazuje liczbę pasków do przeniesienia według numeracji, 0 oznacza poprawną stronę, −1 brak rozwiązania samym przesunięciem. Kolumna shift podaje faktyczną decyzję. Warianty czasem wybierają ten sam obraz.

| D3 | Pierwszy pasek, przed → po | Pokrycie oryginału | Pokrycie rekonstrukcji | Wynik |
|---|---|---|---|---|
| D028 | 2 → 1 | 53,69 → 67,23% | 53,39 → 63,26% | Lewa kolumna tabeli wraca na miejsce. Nadruk potwierdza 20 z 24 styków. |
| D074 | 18 → 16 | 72,02 → 61,64% | 70,85 → 60,66% | Prawa część artykułu pozostaje po lewej. Obraz się pogorszył. |
| D010 | 4 → 17 | 54,69 → 56,07% | 56,37 → 55,78% | Otwory przy lewym brzegu oryginału znalazły się wewnątrz strony. |

Pokrycie liczymy jako odsetek ciemnych pikseli danego obrazu z ciemnym odpowiednikiem w promieniu 4 px na drugim obrazie po dopasowaniu globalnym przy wysokości 1400 px. Miara zależy od gęstości nadruku i przesunięć wierszy. Nie określa poprawności znaków. W kontroli na D081 pokrycie oryginału wzrosło o 19,64 p.p. mimo utraty poprawnej kolejności według indeksu.

Nadruk na paskach potwierdza 1911 połączeń, podważa 14, a 754 pozostawia bez oceny. Dodatkowy potwierdzony styk przypada na D010. Jak w S08i wszystkie połączenia mają potwierdzenie na 25 stronach, 7 ma rozbieżności, 88 pozostaje bez pełnej oceny. Nie utożsamiamy numeracji plików z pewnością co do treści.

## Dodatkowe kontrole i decyzja

Po poznaniu wyniku sprawdziliśmy jednomyślność reguły głównej i obu wariantów jednopasmowych. Pozostała tylko D028. To hipoteza do niezależnego sprawdzenia. W [kontroli kolejności wejściowej](shuffle.csv) sto razy dla każdej strony przestawiliśmy wiersze i kolumny tej samej macierzy dopasowań S02. Po cofnięciu zmiany etykiet 12 000 na 12 000 wyników było identycznych. Kontrola dotyczy rozstrzygania remisów, liczba dokumentów pozostaje równa 120.

Na D074 oraz D035 prawdziwy brzeg według numeracji dostał najwyższą ocenę ciągłości ze wszystkich styków. Samo obniżenie progu nie naprawi tych przypadków. W S08l sprawdzimy, czy odróżnienie ciągłości kresek liter od powtarzających się poziomych linii pozwoli wykryć fałszywe połączenia. Bez podawania wzorca do wyboru. Weryfikacja obejmie też pogorszenie geometrii wcześniej błędnych stron.

## Odtworzenie

Środowisko jak w S08i. Ostatnie polecenie wymaga ReportLab i fontów DejaVu Sans. Raport pokazuje wyniki tej wersji. Oryginały, PNG i atlas pozostają poza repozytorium.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c docs/S08k/code.sha256
python freeze_s08k.py ../archive8i.zip ../raw8k 6
sha256sum ../raw8k/locked.json
python compare_s08k.py ../archive8i.zip ../raw8k docs/S08k 6
python report_s08k.py ../raw8k
python shuffle_s08k.py ../archive8i.zip 6
python -m unittest discover
python atlas_s08k.py ../archive8i.zip ../raw8k ..
```
