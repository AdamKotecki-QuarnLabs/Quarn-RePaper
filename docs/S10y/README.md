# S10y · zachowanie rodzin fizycznych hipotez
18.12.2026 · v0.10.53. [Plan wstępny](protocol_initial.md) · [Plan z diagnostyką](protocol.md) · [Wyniki](results.json) · [Szczegóły](details.csv).
DARPA Puzzle 1, ta sama wcześniej znana kartka. Niepełna referencja 78 skierowanych styków (39 par) na 72 zorientowanych korzeniach. 354 z 378 możliwych zorientowanych korzeni mają długie krawędzie z kandydatami. Odtworzono wszystkie 124608 dopuszczonych hipotez S09i z zamrożonych macierzy; piątki boczne identyczne z S09i (identyfikator, orientacja, lag, score). Nie zmieniono wag ani lagów.

| Pula na bok | Potwierdzone kierunki /78 | Korzenie z potwierdzonym sąsiadem /72 |
|---|---:|---:|
| top5 | 27 | 26 |
| top12 | 36 | 34 |

9 dodatkowych kierunków, 8 dodatkowych korzeni. To recall propozycji, nie precyzja, nie liczba zaakceptowanych połączeń.

## Dwie krawędzie, trzy ścinki
| Pula (pierwszy × drugi sąsiad) | Liczba propozycji łącznie na 72 korzeniach | Top1 pierwsze | Oracle top3 pierwsze | Oracle top3 suma styków w łańcuchu | Oracle różnorodny top3 pierwsze/suma |
|---|---:|---:|---:|---:|---:|
| 3×3 | 640 | 21 | 23 | 40 | 25/38 |
| 5×5 | 1783 | 21 | 23 | 43 | 25/42 |
| 6×6 | 2564 | 21 | 23 | 44 | 25/43 |
| 3×12 | 2566 | 21 | 23 | 40 | 25/38 |
| 12×3 | 2572 | 21 | 23 | 44 | 25/44 |
| 12×12 | 10284 | 21 | 23 | 44 | 25/44 |

Top1 porównuje geometryczny lider zwykłej puli. Różnorodna lista chroni pierwotnego geometrycznego lidera i dopuszcza dwa inne pierwsze fizyczne sąsiady. Oracle pierwszego i oracle sumy maksymalizują odrębne kryteria; niekoniecznie ten sam układ. Główna próba 12×3 nie zwiększyła oracle pierwszego ponad zwykłe 23 ani ponad różnorodne 25 obecne już dla 3×3. Nie ma przewagi poszerzania dla tej miary przy top3. Suma potwierdzonych styków w oracle rośnie 40→44 (zwykły) lub 38→44 (różnorodny). Ochrona trzech odmiennych rodziców z R1 i trzech liderów rodzin R2 daje 270 unikalnych zachowanych hipotez na 72 korzeniach (maks. 432), oracle 25/45. Nie jest to równe top3. W całej puli 354 korzeni 11562 układów 12×3 zmienia oba elementy za korzeniem względem lidera R1, a nie tylko jeden. Nie użyto oceniającego semantycznego, ponieważ najpierw sprawdzamy utratę hipotez.

## Diagnostyka po wyniku: jedna propozycja na rodzinę
Każdy z 354 korzeni ma 12 różnych rodzin pierwszego fizycznego sąsiada. W każdej zachowano najlepszy geometrycznie łańcuch; wybór po kluczu wyznacza pułap:
| Rodziny | Oracle pierwszy /72 | Oracle suma styków |
|---:|---:|---:|
| 1 | 21 | 32 |
| 3 | 25 | 44 |
| 6 | 30 | 56 |
| 12 | 34 | 66 |

Wszystkie 34 korzenie z dostępnym prawdziwym dopasowaniem w top12 pozostają w archiwum 12 rodzin, ale rank1 nadal 21. Nie nazywamy tego poprawą automatycznej rekonstrukcji ani dowodem, że LLM rozstrzygnie wybór. Wąskim gardłem pozostaje także fizyczny generator: 38 z 72 korzeni nie ma prawidłowego sąsiada nawet w top12. Analiza rodziny jest wtórna, parametry nie zostały potwierdzone niezależnie.

**Decyzja:** bez promocji. Rozdzielić archiwum hipotez (12 rodzin) od aktywnej pętli (top3). Następny S10z: test mechanizmu powrotu do odrzuconych rodzin w razie braku potwierdzenia, przy zachowaniu lidera geometrycznego; osobno krótkie boki DARPA. S10d bez zmian. Bez strojenia cyfrowego. Nieznane styki nie są błędami; brak klucza uniemożliwia pomiar precyzji. 

Powtórzenie z katalogu repo i macierzami z pakietów S09h/S09i: `python wide_s10y.py . wynik` i następnie `python family_s10y.py . wynik`. Pierwotne SHA protokołu porównywać z protocol_initial.md; final_code.sha256 zawiera protokół po diagnostyce. 
Regresja 486/486 testów.
