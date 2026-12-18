# S10x · lokalne układy na fizycznych ścinkach DARPA
18 grudnia 2026 · v0.10.52 · [protokół](protocol.md) · [wszystkie korzenie](all_roots.json). Jedna znana kartka DARPA Puzzle 1, niepełna referencja ze wtórnej ilustracji. S09i dostarcza pięć hipotez długiego boku z orientacją i przesunięciem, bez dostępu do klucza. 378 zorientowanych korzeni, 354 z kandydatami. 78 referencyjnych kierunków (39 par), 72 różne zorientowane korzenie; kilka ma więcej niż jednego sąsiada na tym samym boku.

## Pułap generatora
| Wariant | Korzenie z odzyskanym pierwszym stykiem / 72 |
|---|---:|
| R1 rank1 łańcucha | 21 |
| R1 najlepszy możliwy wybór top3 | 23 |
| Pełna pula 5 × 5 | 26 |
| R2 kontrola rank1 | 21 |
| R2 kontrola najlepszy możliwy top3 | 21 |

Oracle oznacza wybór z dostępnych propozycji po przeczytaniu klucza, niemożliwy w normalnym użyciu. Ponad połowa korzeni nie ma właściwego kandydata już w piątce S09i. Nie dodano nowych przesunięć ani ocen krawędzi. W R2 rodzic jest zachowany i rozważane są dwie najlepsze pojedyncze zmiany; może to wykluczyć odbudowę dwóch kolejnych styków jednocześnie. W przyszłości należy zachować top3 rodziców oraz zmieniać całe podłańcuchy, ale najpierw potrzebne są szersze propozycje krawędzi. 

## Pilotaż dwóch ślepych ocen
Losowych 12 unikatowych korzeni ze znanym co najmniej jednym stykiem (72). 24 panele z trzema alternatywami każdy, dwie odrębne świeże instancje tego samego modelu, nie Terra. Oceniający widzieli piksele, bez numerów ID, ocen liczbowych i klucza. Izolacja proceduralna (wspólne środowisko). Pismo często nie pozwalało odczytać całego słowa; decyzje opierały się przede wszystkim na przebiegu kresek i liniatury, nie rozumieniu pełnych zdań. Wizualizacje zachowują odstępy wynikające z ujednolicenia osi długich; nie są bezszwowym fotomontażem.

| Wariant | Pierwsze styki potwierdzone /12 | Drugie potwierdzone | Razem potwierdzone /24 propozycje |
|---|---:|---:|---:|
| R1 geometria | 3 | 2 | 5 |
| R1 agent | 1 | 2 | 3 |
| R2 geometria | 3 | 2 | 5 |
| R2 pula agenta + geometria | 1 | 1 | 2 |
| R2 agent | 1 | 2 | 3 |
| R1 najlepszy możliwy wybór top3 | 3 | 3 | 6 |
| R2 kontrola najlepszy możliwy wybór top3 | 3 | 4 | 7 |
| R2 pula agenta najlepszy możliwy wybór top3 | 1 | 3 | 4 |

Wiersze oracle maksymalizują sumę obu styków w ramach jednego łańcucha, przy remisie pierwszy. Mianownik 24 to propozycje (12 × 2), nie liczba znanych prawdziwych styków. Niepotwierdzone połączenia mogą być błędne lub nieznane — brak pełnego klucza, zatem nie obliczamy precyzji. Łańcuchy mogą mieć te same styki. Pierwsza ocena utraciła dwa potwierdzone pierwsze połączenia, przez co kolejna generacja miała mniejszy pułap. Nie było automatycznych zatwierdzeń. Druga instancja stanowi osobną ocenę rankingu, nie pełen niezależny audyt zaakceptowanych połączeń (nie było akceptacji). Niezależny fizyczny klucz nadal niedostępny.

**Decyzja:** bez promocji. Nie odrzucać hipotez wyłącznie na podstawie semantycznego top1; pozostawić geometrycznego rodzica i różnorodne rodziny układów. Najpierw zbadać poszerzenie fizycznych kandydatów do top12 z zachowaniem zamrożonej pozycji i budżetu; osobno krótkie boki DARPA. S10d bez zmian. Nie kontynuować cyfrowego strojenia.
Regresja 482/482. [Oceny R1](choice1.json), [R2](choice2.json), [miary](results.json).
Powtórzenie z katalogu repo i skanami workL2:
```sh
python loop_s10x.py generate . wynik r1
python loop_s10x.py aggregate . wynik r1
# skopiuj choice1.json i choice2.json z docs/S10x do wynik
python loop_s10x.py mutate . wynik r2 --choice wynik/choice1.json
python loop_s10x.py evaluate . wynik r2 --choice wynik/choice2.json
python -m unittest test_loop_s10x
```
Korektę referencji (wielu sąsiadów na boku) udokumentowano przed ocenami; skróty pierwotnego protokołu, korekty i finalnego kodu zachowane.
