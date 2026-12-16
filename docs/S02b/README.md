# S02b • Powtarzalność obrysu między arkuszami

16.12.2026 · v0.3.1 · [Plan głównej próby](protocol.md) · [Źródło danych](../S01c/README.md) · [Poprzedni pomiar](../S02/README.md)

**Wniosek.** W próbie głównej nie potwierdziliśmy użytecznej powtarzalności profilu cięcia na podobnej pozycji innych arkuszy. Skuteczne pozostaje dopasowanie dwóch brzegów powstałych podczas tego samego cięcia. W S03 sprawdzamy, ile z tej przewagi pozostaje przy krótkich krawędziach.

## Jak odróżniliśmy oba zjawiska

Dla prawej krawędzi paska z arkusza A wybraliśmy na arkuszu B dwie lewe krawędzie. Jedna pochodziła z przewidywanej pozycji, druga była oddalona o co najmniej cztery miejsca przy zachowaniu parzystości. Ocenialiśmy, jak często pierwsza krawędź pasowała lepiej. Przy braku informacji oczekujemy 50%. Pozycję ustalaliśmy na górnej części profilu, a dopasowanie ocenialiśmy na oddzielonej części dolnej. Uwzględniliśmy możliwość przesunięcia strony o maksymalnie trzy paski w każdą stronę.

W S02b wykorzystujemy numery pasków do zdefiniowania pozycji. Nie znamy numerów ostrzy, początku obrotu wału ani faktycznego ustawienia arkusza. Próba dotyczy informacji o miejscu na stronie w tych danych. Nie jest testem identyfikacji egzemplarza niszczarki.

## Główny wynik

| Miara | [D2](D2.json) · techniczna | [D3](D3.json) · główna |
|---|---:|---:|
| Rozłączne pary stron | 10 | 50 |
| Porównania w obu kierunkach | 1588 | 5052 |
| Odpowiadająca pozycja wygrywa z odległą | 53,35% | **48,67%** |
| Przedział 95% dla wyniku powyżej | 49,55–56,99% | **46,33–50,93%** |
| Odpowiadająca pozycja wygrywa z oddaloną o dwa miejsca | 54,44% | 49,79% |
| Kandydat ze spodziewanego miejsca na pierwszym miejscu w swojej klasie parzystości | 14,24% | 15,38% |
| Oczekiwanie losowe dla pierwszego miejsca | 13,11% | 16,32% |
| Bez korekty przesunięcia | 52,02% | 48,52% |
| Prawy brzeg z prawym | 50,45% | 49,39% |
| Po przetasowaniu pozycji w klasie parzystości | 50,19% | 49,98% |
| Prawdziwy sąsiad z tej samej strony wygrywa z odległym paskiem tej strony | 97,91% | 99,98% |

Każda para stron ma równą wagę. W parze uśredniamy oba kierunki, w każdym kierunku wszystkie dopuszczalne porównania. Na najkrótszych stronach dla niektórych środkowych pozycji nie ma konkurenta o wymaganej odległości. W głównym wyniku uwzględniamy tylko istniejące porównania. Do przedziałów losowaliśmy całe pary ze zwracaniem 20 000 razy. Nie traktujemy tysięcy porównań z tych samych stron jako niezależnych obserwacji.

Na części D3 wykorzystanej do wyboru przesunięcia wynik wyniósł 60,13%. Spadek do 48,67% na odłożonym fragmencie pokazuje, dlaczego obu operacji nie można oceniać na tych samych pikselach. Średnia korelacja dla przewidywanej pozycji wyniosła 0,21837, dla odległej 0,21840, a dla drugiej krawędzi tego samego cięcia 0,70344.

## Dodatkowe analizy po obejrzeniu wyników

**Zmiana par.** Dla 12 kolejnych podziałów D3 średnia wyniosła 51,06%, zakres 49,79–52,20%. D2 dało średnią 50,08%, zakres 45,82–51,95%. Te podziały wykorzystują ponownie te same strony.

**Wszystkie pary.** Dla [4950 możliwych par D3](all_pairs.json) wynik wyniósł 50,61%. Przybliżony przedział 95% z usuwania po jednej stronie wyniósł 50,26–50,95%. D2 dało 50,94% dla 190 par (49,74–52,15%). W D3 widać małą dodatnią różnicę w analizie dodatkowej. To nie jest niezależne potwierdzenie. Strony mogą mieć wspólne cechy prowadzenia, skanowania albo segmentacji. Nie przeprowadzano korekty na wiele dodatkowych analiz. Wynik nie zmienia decyzji głównego testu.

**Najtrudniejszy konkurent z innej strony.** Każdy pasek z istniejącym prawym sąsiadem porównaliśmy osobno ze wszystkimi pozostałymi, także z końcowymi. Wykorzystaliśmy centralne 600 próbek obrysu (2400 pikseli), bez JPEG. Ocena kandydata nie używa numerów strony i paska. Klucz służy wyłącznie do policzenia trafień. Porządek danych w macierzy nie rozstrzyga remisów. Tylko ścisła wygrana daje punkt.

| Wynik pojedynczego wyszukiwania | [D2](stress_D2.json) | [D3](stress_D3.json) |
|---|---:|---:|
| Paski w puli | 507 | 2292 |
| Zapytania z istniejącym sąsiadem | 487 | 2192 |
| Pierwsze miejsce przy ograniczeniu do własnej strony | 438 · 89,94% | 2068 · 94,34% |
| Pierwsze miejsce w całej puli | **418 · 85,83%** | **1997 · 91,10%** |
| Pierwsze miejsce paska z innej strony | 66 | 190 |
| Remis właściwego sąsiada na pierwszym miejscu | 1 | 0 |

W D3 pozostałe 5 błędów dotyczyło niewłaściwego paska z tego samego arkusza. W D2 były 2 takie błędy. Wynik dotyczy pojedynczych wyszukiwań. Nie rozwiązywaliśmy konfliktów między wyborami różnych pasków, nie przewidywaliśmy końca strony, nie testowaliśmy braków i obrotów. W S02 układano całe strony osobno, dlatego procentów nie należy porównywać bezpośrednio.

## Powtórzenie

Wymagania jak w S02 dla Python 3.12, NumPy 2.3.5, SciPy 1.17.0 i Pillow 13.0.0. Polecenia z katalogu głównego. Skrypty sprawdzają SHA-256 źródłowego ZIP. Nie pobierają plików z sieci.

```sh
python -m pip install -r requirements.txt
python -m unittest discover
python run_s02b.py datasets.zip D2
python run_s02b.py datasets.zip D3
python stress_s02b.py datasets.zip D2
python stress_s02b.py datasets.zip D3
python all_pairs_s02b.py datasets.zip
```

[Pomiar główny](../../run_s02b.py) · [Zmiana par i wyszukiwanie](../../stress_s02b.py) · [Wszystkie pary](../../all_pairs_s02b.py) · [Testy](../../test_s02b.py)

Kontrola zakresu potwierdza zgodność z celem rekonstrukcji. Odkładamy modelowanie noży do czasu uzyskania znanych pozycji i powtórzeń. W S03 obniżymy długość wspólnej krawędzi w kontrolowanych warunkach, a następnie porównamy siatki cięcia. S08 pozostaje etapem pełnej rekonstrukcji po wymieszaniu stron.
