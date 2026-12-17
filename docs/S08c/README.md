# S08c • Czy warto oceniać całą grupę ścinków?

17 grudnia 2026 · v0.9.2 · [Plan główny](protocol.md) · [Wybór reguły](selection.md) · [Próba dodatkowa](pool_plan.md)

**Decyzja.** Na czarno-białych skanach D3 kontrola całej grupy spełniła trzy ustalone kryteria. Na szarych skanach D2 po zmianie par przepuściła wszystkie osiem dodatkowych błędów. Pozostawiamy ręczną weryfikację. S08 pozostaje punktem odniesienia.

## Co mierzymy

Korzystamy z [danych S08](../S08/README.md). Ze 100 skanów D3 i 20 skanów D2 tworzymy odpowiednio 50 i 10 umownych kartek dwustronnych. Tniemy je cyfrowo, usuwamy po 21 z 209 pól i mieszamy po dwie kartki. Algorytm zna pion i przypisanie obu stron do ścinka. Nie dostaje numerów stron ani pozycji. Wynik to liczba poprawnie odtworzonych sąsiedztw względem wszystkich dostępnych po ubytkach. Każdy styk liczymy raz. Te same skany pojawiają się w wielu próbach.

Wariant w1 z [S08b](../S08b/README.md) proponuje rozszerzenia na podstawie nadruku w skrajnej linii pikseli. Oceniając propozycję, sprawdzamy też styki narzucone przez wzajemne położenie ścinków. Potrzeba wcześniejszej grupy co najmniej czterech elementów, braku zbyt dużego skoku jasności i wystarczającej zgodności nadruku lub wsparcia przez wcześniejszy układ. [Kod reguły](../../decide_s08c.py) przyjmuje całą zmianę albo przywraca wszystkie poprzednie części. Żaden styk S08 nie znika.

## Wynik główny D3

25 mieszanek × 5 nowych losowań ubytków (10–14). Łącznie 78 506 dostępnych styków. Wszystkie błędy były wewnątrz kartek.

| Metoda | Poprawne | Błędne | Nowe poprawne | Nowe błędne |
|---|---:|---:|---:|---:|
| S08 | 14 979 | 6 | 0 | 0 |
| w1 | 19 576 | 11 | 4 597 | 5 |
| Próg S08b na pojedynczym styku | 15 522 | 9 | 543 | 3 |
| Tylko wymóg wcześniejszej grupy | 18 718 | 11 | 3 739 | 5 |
| S08c | 18 033 | 6 | 3 054 | 0 |

Przyjęliśmy 361 z 565 rozszerzeń. Pokrycie wzrosło z 19,08% do 22,97%. Koszt w porównaniu z w1 to 1543 odrzucone poprawne styki. Pięć nowych błędów pochodziło z [jednej propozycji](proposal.json) w tabeli na skanach 41–44. Skok jasności na styku wynikającym z ułożenia wyniósł 9,43 przy limicie 5. Powrót z 29 do 21 elementów i ośmiu osobnych ścinków kosztował tu dziewięć trafień.

## Czy wynik jest powtarzalny?

W ośmiu znanych losowaniach D3 wykorzystanych do wyboru reguły zachowaliśmy 4618 z 7282 dodatkowych trafień i wykryliśmy 9 z 10 dodatkowych błędów. Potem parametry pozostały stałe. W próbie zmienionych par łączymy skany (A,C) i (B,D) zamiast (A,B) i (C,D), z losowaniami 15–19. Zmieniają się też ubytki.

| Próba | Zachowane dodatkowe trafienia w1 | Przepuszczone dodatkowe błędy w1 | Wszystkie błędy S08 → S08c |
|---|---:|---:|---:|
| D3 główna | 3054 / 4597 | 0 / 5 | 6 → 6 |
| D3 inne pary | 3115 / 4558 | 0 / 3 | 0 → 0 |
| D2 główna | 1832 / 2101 | 2 / 4 | 14 → 16 |
| D2 inne pary | 1593 / 2010 | 8 / 8 | 16 → 24 |

W obu próbach D3 błędy w1 skupiały się każdorazowo w jednej grupie. To zbyt mało zdarzeń do oceny niezawodności. [Wyniki łączne](results.json) · [Losowania](per_rep.csv) · [Błędne propozycje](failed_extensions.csv)

## Dwie i pięć kartek

Dodatkowo porównaliśmy różne wielkości mieszanek na identycznych ubytkach w trzech losowaniach. [Zestawienie](pool.json) · [Pomiary](pool.csv)

| Korpus | Po dwie kartki | Po pięć kartek | Błędy ogółem | Błędy między kartkami |
|---|---:|---:|---:|---:|
| D3 | 10 927 / 47 040 | 9723 / 47 040 | 4 → 4 | 0 → 0 |
| D2 | 7286 / 9382 | 6723 / 9382 | 11 → 8 | 0 → 2 |

W [grupie D2](cross.json) do 23 właściwych ścinków dołączyły dwa obce. Podobieństwo nadruku na błędnych stykach wyniosło 96,0% i 96,8%. To miara podobieństwa, nie prawdopodobieństwo poprawności.

## Odtworzenie

W katalogu projektu z archiwum DeepRec z S08 w katalogu nadrzędnym i nowymi katalogami wyjściowymi uruchom poniższe polecenia.

```bash
set -e
export OPENBLAS_NUM_THREADS=1
python -m unittest discover
for stage in dev test remix; do python run_s08c.py ../datasets.zip ../raw8c "$stage"; done
python report_s08c.py ../raw8c ../rep8c
python pool_s08c.py ../datasets.zip ../rep8c
python examples_s08c.py ../datasets.zip ../examples8c
python verify_s08c.py ../datasets.zip ../new_export > ../rep8c/exports.json
for f in ../rep8c/* ../examples8c/*.json; do cmp "$f" "docs/S08c/${f##*/}"; done
```

Odtworzyliśmy 720 wcześniejszych rekordów porównawczych S08b. Dla losowania 14 na wszystkich 25 mieszankach D3 porównaliśmy 424 obrazy z wejściem. Wszystkie 5104 widoczne strony ścinków zachowały piksele, a 1268 pustych pól pozostało przezroczystych. [Kontrola eksportu](exports.json)

Eksport własnej próbki poleceniem `python export_s08c.py paired.npy nowy_folder` przyjmuje tablicę uint8 o wymiarach (n, 2, wysokość, szerokość) z co najmniej dwiema parami w skali szarości, wymiary ścinka co najmniej 4 × 4 px. Zapisuje obie strony grup od czterech elementów oraz audit.json z listą części, decyzjami i sumami SHA-256 źródeł. Status partial_for_review oznacza wynik częściowy do sprawdzenia.

**Kontrola zakresu.** Zachowujemy mapę pochodzenia i luki. Próba cyfrowa nie weryfikuje mechanicznego odcisku niszczarki. W S08d sprawdzimy osobne potwierdzenie na każdej stronie ścinka i policzymy koszt utraconych trafień. S09 nadal wymaga niezależnych fizycznych ścinków z potwierdzonymi pozycjami.
