# S09j • Wybór przesunięcia bez jawnego pomiaru liniatury

17 grudnia 2026 · v0.10.14 · [plan](protocol.md) · [wyniki](metrics.csv) · [78 prób na wariant](directions.csv).

**Nie zastępujemy S09i.** Wariant główny bez jawnego składnika liniatury uzyskał 11/78 kierunków, 6/39 par. Ponowny wybór pionu z liniaturą poprawił trafność samego przesunięcia z 33/39 do 35/39 par, ale nie poprawił końcowej listy: nadal te same 23/78 i 13/39. Przy ostrzejszej tolerancji wynik spadł z 19 do 17 kierunków.

## Metoda

Skan fizycznego cięcia krzyżowego DARPA Puzzle 1, SHA-256 7213e5901b021ce2d065a0603c55664c9d10647e8057b4f3c645cd41dc63b33c. Wyodrębniono 219 obiektów, 189 po filtracji i wyprostowaniu osi, 378 orientacji. Wykorzystano identyczne reguły S09i: 124608 dopuszczonych hipotez, 681 przesunięć, minimum 155 wspólnych poprawnych wierszy. Każde przesunięcie oceniono przez korelacje FFT na wspólnym odcinku; składniki, kary i wagi identyczne jak w S09i. Zachowano wszystkie rezerwacje krótkich boków (korzystające z wcześniejszej liniatury) i pięć różnych numerów na ścinek. Listy zamrożono przed oceną. Kontrola stałego pionu bez linii odtwarza wszystkie pozycje, numery, orientacje i przesunięcia z S09i dla odpowiedniego wariantu.

| Wariant | Pion (kier./78) | Pion (par/39) | Numery (par/39) | Trafienia (kier./78) | Pary/39 | Obustronnie |
|---|---:|---:|---:|---:|---:|---:|
| S09e | 66 | 33 | 12 | 17 | 9 | 8 |
| S09i | 66 | 33 | 17 | 23 | 13 | 10 |
| Stały pion, bez linii | 66 | 33 | 9 | 10 | 5 | 5 |
| Ponowny pion, obrys i pismo bez linii | 60 | 30 | 10 | 11 | 6 | 5 |
| Ponowny pion, sam obrys | 44 | 22 | 6 | 7 | 4 | 3 |
| Ponowny pion, pełny S09i | 70 | 35 | 17 | 23 | 13 | 10 |

Wszystkie wyniki są oparte na częściowym, przybliżonym kluczu ilustracji wtórnego złożenia (6 px ilustracji ≈29 px skanu). Pion mierzony przy właściwej orientacji, niezależnie od miejsca na liście; trafienia wymagają numeru, boku, zwrotu i pionu. Kierunki i pary są zależne. Sam obrys odnajduje 2 nowe kierunki, traci 18 względem S09i. Główny wariant bez jawnej liniatury traci 12 kierunków, nie dodaje żadnego. Pełny S09i z ponownym pionem naprawia położenia 78–97 i 155–79, lecz nie doprowadza ich do poprawnego ustawienia w końcowej piątce. Zatem nadal główną barierą jest selekcja sąsiada, nie samo ustalenie pionu.

Nie jest to wynik na gładkim papierze: nawet przy zerowej wadze jawnego składnika liniatury linie pozostają na obrazach i mogą wpływać na cechy pisma, a rezerwacje krótkich boków pozostają dziedziczone. Nadal brak niezależnej próby ścinków krzyżowych z oryginałami. Nie wprowadzamy automatycznych połączeń ani uzupełniania treści.

## Powtórzenie
Kod i plan zamrożone w pre.sha256. Skan zgodny z S09f, katalog workL2 z regions.csv i regions/ z check_s01c.split_sheet. peaks.npz i repeat.csv w tmp09h z pakietu S09i. Python, NumPy 2.3.5, SciPy 1.17.0, OpenCV 5.1.0.
```sh
sha256sum -c docs/S09j/pre.sha256
mkdir -p tmp09j
python rank_s09j.py workL2 tmp09h tmp09j
(cd tmp09j; sha256sum -c ../docs/S09j/frozen.sha256)
python eval_s09j.py tmp09j
python -m unittest test_s09j
```
Pakiet pomiarów zawiera macierze (wartości i przesunięcia wszystkich par, kontrola stałego pionu), listy i klucz oceny w osobnych plikach. Testy: cztery nowe testy przechodzą; 319 pozostałych testów przeszło, trzy moduły testowe nie mogły zostać zaimportowane bez PyTorch (nie jest to pełna regresja). Dotychczasowy kod nie został zmieniony.

**S09k** — sprawdzić, czy zgodność kilku sąsiedztw na małym układzie 2D podnosi pozycję właściwych numerów w końcowej piątce bez dostępu do klucza. Zachować S09i jako punkt odniesienia i ocenić kolizje; żadnych automatycznych połączeń. S10 pozostaje niezależną walidacją fizyczną.

Audyt dryfu: cel, zakres, zachowanie źródłowych pikseli i niezależna weryfikacja pozostają bez zmian. Badanie dotyczy fizycznych ścinków, nie symulacji.

Powtórne pełne przeliczenie na tym samym skanie dało identyczne SHA-256 wszystkich czterech list i macierzy. 
