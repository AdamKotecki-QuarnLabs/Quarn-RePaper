# S09k · Czy układy czterech ścinków poprawiają wybór sąsiada?
18 grudnia 2026 · v0.10.15 · [protokół](protocol.md) · [wyniki](metrics.csv) · [dowody](witness_audit.csv).

**S09i pozostaje punktem odniesienia.** Wzrost 23 → 25 trafień kierunkowych, lecz nadal 13/39 różnych długich styków. Kontrola bez geometrii daje dokładnie te same dwa dodatkowe trafienia. Nie ma dowodu, że domknięcie geometryczne poprawiło trafność w tym doświadczeniu.

## Metoda
Ten sam fizyczny skan DARPA Puzzle 1, 189 ścinków, 378 orientacji. Odtworzono S09i bitowo ze zmierzonych macierzy S09h i S09i. Dla każdej długiej hipotezy wśród 20 orientacji z jednej lub drugiej strony, badamy po pięciu krótkich propozycjach pod ścinkami i długi styk dolnej pary (też pierwsze 20 orientacji). Wymagamy czterech różnych numerów. Uwzględniamy obrót 180°, czyli również wsparcie z góry. Geometria opiera się na pierwszym kontakcie masek przy stałym pionie; osi x na krótkich bokach nie optymalizowano. Domknięcie w granicach 8 px x, 29 px y. Dodatkowo odrzucamy układy, w których którykolwiek z sześciu styków lub przekątnych ma nakładanie przedziałów zajętości wierszy >1% mniejszej maski (przybliżona, konserwatywna kontrola, nie dokładny pikselowy pomiar). Wagi i progi ustalono przed oceną. Końcowy budżet 945 propozycji (5 na ścinek), wszystkie krótkie rezerwacje jak S09i.

| Wariant | Numery (par/39) | Długie kierunki /78 | Długie pary /39 | Obustronnie | Wszystkie kierunki /132 | Ścinki /61 |
|---|---:|---:|---:|---:|---:|---:|
| S09i | 17 | 23 | 13 | 10 | 34 | 27 |
| Geometria | 17 | 25 | 13 | 12 | 36 | 28 |
| Bez geometrii | 17 | 25 | 13 | 12 | 36 | 28 |
| Permutacja | 14 | 21 | 12 | 9 | 32 | 27 |

Przybyły wyłącznie kierunki 25→48 i 25→153, bez strat, więc oba sąsiedztwa już były potwierdzone z drugiej strony. Zmieniło się 73 z 945 numerów na listach końcowych; wśród pozostałych dwie propozycje zmieniły bok, zwrot lub pion. 82 to różne numery względem wariantu bez geometrii, mimo identycznego zbioru trafień. Brak propozycji w częściowym kluczu nie oznacza fałszu.

## Domknięcie oraz kolizje
8 558 długich hipotez, 14 635 czwórek z czterema różnymi numerami i dopuszczonym dolnym stykiem; 2 346 przeszło domknięcie, 315 odrzucono z powodu nakładania (13,4% domkniętych); 2 031 zaakceptowanych. Dla 1 712 skierowanych hipotez przed symetryzacją zapisano najlepszy świadek. W kontroli permutacji odpowiednio 14 064, 1 345, 110 i 1 235. Jedna permutacja nie jest testem istotności statystycznej.

Audyt znanych kierunków w 1 712 najlepszych czwórkach: 1 633 bez znanej krawędzi w przybliżonym kluczu, 70 z jedną, 9 z dwiema, zero z trzema lub czterema. Nie wolno na tej podstawie wyliczyć odsetka fałszywych układów. Świadki dwóch odzyskanych kierunków mają odpowiednio 2 i 1 potwierdzony styk, nie są zweryfikowanymi rekonstrukcjami. Częściowy klucz 64 lokalizacji z wtórnej ilustracji nie wystarcza do walidacji całego kontekstu.

## Reprodukcja
```sh
sha256sum -c docs/S09k/pre.sha256
mkdir -p tmp09k
python rank_s09k.py workL2 tmp09h tmp09i tmp09k
(cd tmp09k; sha256sum -c ../docs/S09k/frozen.sha256)
python eval_s09k.py tmp09k
python audit_s09k.py tmp09k
python -m unittest test_s09k
```
Wejścia: skan i katalog regionów jak S09j; peaks.npz w tmp09h, features.npz w tmp09i, z pakietu S09i. Drugie przeliczenie daje te same sumy kontrolne wszystkich plików. 6 nowych testów zaliczono; pełny przebieg 329 poprawnych testów, 3 moduły niezaimportowane z braku PyTorch. Brak automatycznego łączenia ani generowania pikseli.

**S09l:** zakończyć iteracyjne strojenie na DARPA. Priorytet: pozyskać niezależne fizyczne cięcia krzyżowe z pełnym kluczem (lub przygotować próbę fizyczną zgodnie z S09c/S10), ocenić odsetek poprawnych i błędnych układów czterech ścinków oraz wariant bez kontekstu. S10 pozostaje niezależną walidacją; zbiór rozwojowy musi być od niej oddzielony.

Audyt dryfu: zakres i cel zachowane; fizyczne skany, pochodzenie pikseli, brak uzupełniania treści, niezależna weryfikacja nadal wymagana.
