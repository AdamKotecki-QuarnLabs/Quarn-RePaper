# S08b • Ile obrazu przy krawędzi warto porównywać?

16 grudnia 2026 · v0.9.1 · [Plan główny](protocol.md) · [Wybór po części rozwojowej](selection.md) · [Zmiana ubytków](stress_plan.md) · [Próg po błędach](guard_plan.md)

**Wniosek.** Na 15 odłożonych mieszankach D3 porównanie ilości i położenia nadruku na jednej linii skrajnych pikseli zwiększyło udział odzyskanych styków z 19,64% do 25,00%. Zysk był dodatni w każdej mieszance, od 7 do 79 styków. Szersze pasy same nie dały przewagi nad tą metodą. Po zmianie miejsc brakujących ścinków pojawiły się dodatkowe pomyłki. Pozostawiamy S08 jako punkt odniesienia, a w1 służy do proponowania połączeń do sprawdzenia.

## Materiał i pomiar

Użyliśmy dokładnie tego samego [zbioru i schematu S08](../S08/README.md). D3 obejmuje 100 czarno-białych skanów tworzących 50 umownych kartek dwustronnych. Mieszamy po dwie kartki, z każdej usuwamy 21 z 209 pól. Przypisanie obu zdjęć do ścinka i pion są znane, strona i położenie ukryte. Wartości odniesienia odtwarzamy z obrazów i sprawdzamy względem każdego wiersza S08. Pokrycie oznacza odsetek poprawnie odzyskanych styków wśród dostępnych po usunięciu ścinków. Oceniane są wszystkie styki grupy, także wynikające z geometrii.

Metodę wybraliśmy na 10 mieszankach (skany 1–40). Dla nowej reguły odłożyliśmy 15 kolejnych (41–100). Znaliśmy już wyniki S08 na tym materiale. D2 to osobna kontrola na 20 skanach w odcieniach szarości. Nie wykorzystujemy tutaj fizycznych pasków z eksperymentu S08. Cięcia poprzeczne są cyfrowe.

## Jak powstaje propozycja

Zachowujemy przyjęte cykle z S08. Dla każdej współrzędnej na brzegu liczymy średnie zaczernienie w głąb fragmentu. W1 wykorzystuje tylko piksel skrajny. W4 dodaje pas 4 px, w12 także 12 px, w24 również 24 px. Łączymy obie strony i wszystkie szerokości. Podobieństwo wynosi `2 × (a · b) / (||a||² + ||b||²)`. Dwa puste brzegi dostają zero. Przy cięciu pionowym uwzględniamy odwróconą kolejność na rewersie. Normalizacja ogranicza przewagę prawie pustych brzegów.

Wymagamy ścisłego wzajemnego wyboru, zgodności położenia i drugiego przejścia przez graf styków. Odrzucenie połączenia nie usuwa poprzednich grup. Warianty w4x12 i w12x24 wymagają tego samego wskazania obu metod. Dodatkowy wariant extra najpierw zachowuje w1, a następnie dodaje zgodne propozycje w4 i w12. Klucz ani numer skanu nie trafiają do algorytmu.

## Wynik główny

| Próba | Poprawne S08 | Poprawne w1 | Dostępne | Błędy S08 → w1 | Odmowy przy luce w1 |
|---|---:|---:|---:|---:|---:|
| D3 • wybór, 10 mieszanek | 1154 | 1558 | 6292 | 0 → 0 | 1383 / 1383 |
| D3 • sprawdzenie, 15 mieszanek | 1850 | 2355 | 9420 | 0 → 0 | 2102 / 2102 |
| D3 • razem | 3004 | 3913 | 15 712 | 0 → 0 | 3485 / 3485 |
| D2 • kontrola, 5 mieszanek | 1967 | 2468 | 3142 | 2 → 2 | 701 / 703 |

Na odłożonych mieszankach w4 dało 2178 trafień, w12 2263, w24 2324 i dwie pomyłki. W1 wygrało zgodnie z wyborem rozwojowym. Extra dało 2439 trafień bez pomyłek na tych mieszankach, lecz podniosło błędy D2 z 2 do 4. Nie przyjmujemy tego wariantu. Wzrost w1 względem S08 obejmuje zarówno działanie normalizacji, jak i powtórzenie składania na zachowanych grupach.

Przy kompletnych mieszankach D3 wzrost wyniósł 4520 → 5984 poprawne styki na 19 400 bez błędów. Zero spośród 50 kartek stanowiło jedną całą poprawną grupę. Na D2 były 2 takie grupy na 10 kartek. Porównanie dotyczy grup bez końcowego układania na stronie z S07b.

[Wybór CSV](dev.csv) · [Wybór JSON](dev.json) · [Sprawdzenie CSV](test.csv) · [Sprawdzenie JSON](test.json) · [Komplet CSV](complete.csv) · [Komplet JSON](complete.json)

## Co pokazały kolejne losowania

Na tych samych 25 mieszankach D3 przy jednej prostokątnej wyrwie 3 × 7 na kartkę uzyskaliśmy 4828 poprawnych styków wobec 3712 w S08. Trzy dodatkowe losowania rozproszonych braków przyniosły łącznie 2671 nowych trafień i sześć nowych błędów. Pomyłki dotyczyły połączeń na jednej kartce. Powstały w grupach złożonych z 4, 4 i 17 ścinków. Dwie małe grupy zbudowano z wcześniej pojedynczych ścinków.

Dopiero po tym wyniku wprowadziliśmy wymóg zgodności co najmniej 0,75 dla nowych styków. W kolejnych pięciu losowaniach D3 przy 78 417 dostępnych stykach wyniki były następujące.

| Metoda | Poprawne | Błędne ogółem | Dodatkowe błędy | Połączenia różnych kartek |
|---|---:|---:|---:|---:|
| S08 | 15 170 | 7 | — | 0 |
| w1 | 19 781 | 11 | 4 | 0 |
| guard | 15 654 | 7 | 0 | 0 |

Różnica w liczbie prawidłowych styków między w1 a guard wyniosła 4127. To zbyt duży koszt, by uznać stały próg za rozwiązanie. Na D2 w1 dodało 2073 trafienia bez zwiększenia liczby błędów (13). Sumy dotyczą powtarzanych prób na tych samych dokumentach. Nie interpretujemy ich jako liczby niezależnych obserwacji.

[Losowania CSV](stress.csv) · [Losowania JSON](stress.json) · [Próg CSV](guard.csv) · [Próg JSON](guard.json)

## Eksport i odtworzenie

```bash
python export_s08b.py /path/paired.npy /path/new_folder --method w1
```

Jak w S08, tablica uint8 o kształcie (n, 2, wysokość, szerokość) zawiera pionowe obrazy obu stron w skali szarości. Opcja guard stosuje dodatkowy próg. Plik audit.json zawiera metody, skróty pikseli, przyjęte wcześniej połączenia original_links, aktualne links i współrzędne względne parts. Indeks obrazu to 2 × numer fragmentu + numer strony, od zera. Eksport obu stron grup od czterech elementów zachowuje puste pola jako przezroczyste. Wszystkie pliki są przeznaczone do weryfikacji. W próbie odłożonej sprawdzono 308 obrazów, 3454 widoczne strony ścinków oraz 820 pustych pól. [Wyniki kontroli](exports.json).

Uruchomić z katalogu repozytorium po instalacji requirements.txt i pobraniu [archiwum DeepRec](../S01c/README.md) jako ../datasets.zip. Katalog eksportu powinien być nowy.

```bash
export OPENBLAS_NUM_THREADS=1
python -m unittest discover
mkdir -p ../rep8b
for stage in dev test complete; do
  python run_s08b.py ../datasets.zip ../rep8b "$stage" || exit 1
done
python stress_s08b.py ../datasets.zip ../rep8b
python guard_s08b.py ../datasets.zip ../rep8b
python verify_s08b.py ../datasets.zip ../out8b > ../rep8b/exports.json
for file in ../rep8b/*; do cmp "$file" "docs/S08b/${file##*/}" || exit 1; done
```

97 testów przeszło. Powtórzenie dało identyczne pliki wynikowe, obrazy i mapy źródeł. W prywatnym archiwum zachowujemy obrazy i mapy 15 mieszanek.

## Kontrola zakresu

Zachowaliśmy poprzednie wersje i rozdzielenie hipotez. S08b bada nadruk przy wirtualnych krawędziach. Nie identyfikuje niszczarki. S08c sprawdzi ocenę łączonych grup przy zmiennym rozkładzie braków. Pełne przypisanie ścinków do kartek i niezależna weryfikacja fizyczna S09 wciąż pozostają otwarte.
