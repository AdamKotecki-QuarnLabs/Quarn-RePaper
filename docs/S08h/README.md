# S08h · Kiedy ścinek innej kartki zmienia treść?

**17 grudnia 2026 · v0.9.7.** W próbie głównej samo wyjęcie oryginału nie wywołało pełnej podmiany przez wskazany odpowiednik. W dodatkowym doświadczeniu usunięcie dwóch sąsiadów tego odpowiednika wywołało 13 podmian w 8 z 20 par na 4 z 5 wzorów. Przy wyjęciu dwóch odległych ścinków z tej samej kartki nie było żadnej. Utrzymujemy S08c i ręczną kontrolę. Przyleganie z dwóch stron nie potwierdza pochodzenia fragmentu.

## Przykład 03 · górny lewy ścinek

| Oryginał, kopia 31 | Wynik S08c z fragmentem kopii 30 |
|---|---|
| ![Oryginał](case_03_original_0.png) | ![Podmiana](case_03_actual_0.png) |
| [Odwrotna strona](case_03_original_1.png) | [Odwrotna strona](case_03_actual_1.png) |

Pierwszy pełny numer to 208788 na kartce docelowej i 432076 w tym samym miejscu drugiej kartki. Linia cięcia przebiega przez trzecią cyfrę. W wyniku początek „43” łączy się z końcówką „788”. Środkowy znak powstał z dwóch różnych cyfr. Nie przypisujemy mu wartości. Odwrotna strona zgadza się piksel po pikselu. Test porównuje cały obraz z wycinkami obu źródeł i sprawdza numery w generatorze.

## 1. Próba główna

[Plan przed pomiarem](protocol.md) · [Wyniki](main.csv) · [Zmiany dla tych samych miejsc](changes.csv) · [Wszystkie obserwacje](attempts.csv.gz)

100 nowych dwustronnych formularzy z pięciu znanych wzorów, cyfrowy podział 11 × 19, po 21 początkowych braków. W każdej z 20 piątek śledzimy dwa pierwsze dokumenty w obu kierunkach. Oryginał, jego czterej sąsiedzi i odpowiednik z drugiego dokumentu muszą być początkowo dostępni. Wybór 3260 miejsc poprzedza składanie. Badamy każde w ośmiu warunkach. Algorytm widzi wyłącznie sparowane obrazy. Klucz służy do tworzenia prób i oceny.

Za pełne obsadzenie uznajemy ten sam ścinek w odpowiedniej orientacji przy co najmniej dwóch prostopadłych bokach sąsiadów z kartki docelowej. Częściowe oznacza jeden styk lub styki tylko w jednej osi. Brak styków nie przesądza, czy algorytm utworzył ramkę wokół tego miejsca.

| Kartek | Dostępne z badanej dwójki | Oryginał | Podmiana | Częściowe | Bez styków |
|---:|---|---:|---:|---:|---:|
| 2 | oba | 224 | 0 | 3 | 3033 |
| 2 | tylko oryginał | 235 | 0 | 4 | 3021 |
| 2 | tylko odpowiednik | 0 | 0 | 4 | 3256 |
| 2 | żaden | 0 | 0 | 2 | 3258 |
| 5 | oba | 135 | 0 | 2 | 3123 |
| 5 | tylko oryginał | 140 | 0 | 2 | 3118 |
| 5 | tylko odpowiednik | 0 | 0 | 1 | 3259 |
| 5 | żaden | 0 | 0 | 1 | 3259 |

Główny kontrast dla dwóch kartek dał 0 nowych pełnych podmian i 0 zmian odwrotnych. Wariant z samym odpowiednikiem dał dwa pojedyncze styki z nim i dwa z innymi ścinkami. W puli pięciu nadal mogą występować odpowiedniki z pozostałych kartek. W żadnym wariancie nie było pełnego obsadzenia przez trzeci ścinek ani konfliktu. Poza tymi miejscami mogą występować obce połączenia.

Gdy oba ścinki były dostępne, przy dodaniu trzech kartek zniknęło 89 z 224 poprawnych obsadzeń, przybyło 0. Zostało 135 (spadek z 6,87% do 4,14% badanych miejsc). W 730 miejscach oba ścinki były identyczne po obu stronach. Przy obecności obu w żadnym z tych miejsc nie odzyskano oryginału. Wyjęcie samego odpowiednika dało 11 dodatkowych trafień w parach, ale w całych pulach sumarycznie utracono 463 poprawne styki między pozostałymi elementami i zyskano 130. To sumy po zmianach, które mogą wielokrotnie dotyczyć tego samego styku.

## 2. Próby dodatkowe po wyniku głównym

[Powtórzenie S08g](control.csv) · [Plan sąsiedztwa](neighbours_plan.md) · [Plan odległości](distance_plan.md) · [Wyniki](neighbours.csv) · [Zdarzenia](events.csv) · [Obrazy i różnice](examples.csv) · [Wszystkie narożniki](corners.csv.gz)

W znanym przypadku 6905 → 6907 z S08g przywrócenie górnego lub prawego sąsiada na kartce, z której pochodził obcy ścinek, usuwało oba błędne styki. Miejsce pozostawało bez połączeń. Ten przypadek jest poza pomiarem.

W 20 nowych parach (40 formularzy) badamy 3190 miejsc. Narożnik wyznacza jeden kierunek pionowy i jeden poziomy. Wymagamy także obecności ścinka po przekątnej na kartce docelowej i obu odpowiednich sąsiadów na drugiej kartce. W każdym wariancie brakuje oryginału. Liczymy styki wskazanego odpowiednika w tych dwóch kierunkach. W kontroli odległej wyjmujemy z drugiej kartki dwa ścinki odległe o co najmniej trzy kroki wzdłuż siatki. W rozszerzeniu dokładamy 60 kolejnych formularzy, po trzy na parę.

| Kartek | Braki na drugiej kartce poza początkowymi | Jeden styk | Dwa styki | Pary z podmianą |
|---:|---|---:|---:|---:|
| 2 | brak dodatkowych | 0 | 0 | 0 |
| 2 | sąsiad w poziomie | 0 | 0 | 0 |
| 2 | sąsiad w pionie | 31 | 5 | 4 |
| 2 | obaj sąsiedzi | 22 | 13 | 8 |
| 2 | dwa odległe | 0 | 0 | 0 |
| 5 | obaj sąsiedzi | 0 | 0 | 0 |
| 5 | dwa odległe | 0 | 0 | 0 |

Każdy wiersz obejmuje te same 9634 narożniki. Wszystkie 5 podmian po usunięciu pionowego sąsiada mieści się w 13 po usunięciu obu. To 13 różnych miejsc. W 12 przypadkach S08c połączył wszystkie cztery styki w bloku 2 × 2. W 6 z 13 jedna strona pozostała identyczna. Każda podmiana zmieniła piksele co najmniej jednej strony.

Przekroczono próg powtarzalności próby dodatkowej (5 par i 2 wzory), a próba główna nie osiągnęła swojego progu. Dobór braków był celowy. Narożniki współdzielą ścinki, a wzory się powtarzają. Nie wyznaczamy ryzyka na fizycznych dokumentach. Zanik podmian w powiększonych pulach nie daje gwarancji bezpieczeństwa. Sam błąd S08g wystąpił w puli pięciu kartek.

## Odtwarzanie i kontrola

Python 3.12.16, NumPy 2.3.5, Pillow 13.0.0, SciPy 1.17.0. Z katalogu głównego repozytorium, z nowymi katalogami roboczymi, bez zewnętrznych skanów. Ostatni argument liczbowy określa liczbę procesów.

```sh
export OPENBLAS_NUM_THREADS=1
python run_s08h.py ../raw8h 5
python neighbours_s08h.py ../corners8h 5
python examples_s08h.py ../corners8h ../examples8h
python distance_s08h.py ../corners8h ../distance8h 5
python report_s08h.py ../raw8h ../corners8h ../distance8h ../examples8h docs/S08h
python -m unittest discover
```

[Przyspieszenie](../../cache_s08h.py) zachowuje po dwóch kandydatów ponad największą liczbę usuwanych obrazów i pomija wyjęte ścinki na obu stronach. Porównano komplet styków z pełnym S08c w [40 próbach głównych](checks.csv), [98 próbach sąsiedztwa](runs.csv) i 60 próbach rozszerzenia. Nie stwierdzono rozbieżności. Wszystkie pełne podmiany sprawdzono pełnym przebiegiem. Skrypt odtwarza obrazy dla pełnych bloków, repo przechowuje przykład 03.

W danych surowych indeksy zaczynają się od zera. Kluczem miejsca jest zestaw `template, batch, doc, row, col` osobno dla każdego doświadczenia. W narożnikach dochodzą kierunki `dx, dy`. W pierwszej próbie `neither` oznacza brak obu ścinków, w drugiej brak obu sąsiadów. `no_x` to brak poziomego, `no_y` pionowego. `far2, far5, near5` opisują położenie braków i liczbę kartek. W próbie głównej `lost, gain` dotyczą poprawnych połączeń między nadal dostępnymi ścinkami względem obu obecnych, a `correct, cross` całej puli. Te same układy mogą wystąpić w wielu wierszach.

## S08i

Sprawdzimy, czy ponowne składanie po dodaniu niezależnych wypełnień tego samego wzoru pozwala wskazać podmiany do kontroli. Ocena obejmie zanik poprawnych i błędnych połączeń na tych samych próbach, porównanie przy stałym budżecie kontroli oraz osobny test na nowych parach. Klucz pochodzenia pozostaje poza selekcją. S09 nadal wymaga oddzielnej próby fizycznej.
