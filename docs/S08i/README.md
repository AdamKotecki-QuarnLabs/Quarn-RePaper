# S08i · Rekonstrukcje 120 fizycznie zniszczonych dokumentów

**17 grudnia 2026 · v0.9.8.** Na 104 stronach odtworzyliśmy pełną kolejność według numeracji pasków. Porównanie z nadrukiem na oryginałach potwierdziło wszystkie sąsiedztwa na 25 stronach. Wykryło rozbieżności na 7, a dla pozostałych 88 nie rozstrzygnęło całej kolejności. Te liczby odpowiadają na różne pytania. Nie stwierdzamy, że odzyskaliśmy bezbłędnie treść 104 dokumentów.

[Plan](protocol.md) · [Kryteria po D2](criteria.md) · [Wyniki łączne](results.json) · [Strony](pages.csv) · [Paski i styki](strips.csv) · [Porównanie całych obrazów](whole.csv) · [Sumy obrazów](hashes.csv)

## Co weszło do składania

Wszystkie 507 pasków D2 i 2292 paski D3 z katalogów mechanical w [DeepRec-PR20](https://drive.google.com/file/d/1hWpdOemB4ERppMBYRgKItK5zoGgy_qc3/view). SHA-256 źródła zgodna z [S01c](../S01c/results.json). Użyliśmy dostarczonych masek. Bez tworzenia dokumentów, cyfrowego docinania, usuwania pasków lub łączenia skanów w sztuczne kartki dwustronne. Paski każdej kartki stanowiły osobny zestaw, pion był znany. Oceniliśmy dane używane wcześniej w projekcie. Wynik dotyczy pasków podłużnych, bez mieszania stron.

Przed złożeniem potwierdziliśmy obecność ścieżek do wzorców, bez odczytu ich pikseli. Algorytm S02 otrzymał przetasowane obrazy i maski bez nazw, klucza ani wzorca. Wykorzystaliśmy wspólną ocenę obrysu i nadruku. Na potrzeby mozaiki każdy pasek można przesunąć i obrócić jako całość. Dopasowanie pionowe wykorzystuje korelację obrysów sąsiadów. W miejscu nakładania się brzegów widać pasek położony później. Odcień szarości 226 oznacza tło poza maskami. Względem powierzchni zajętej przez paski średni udział nakładania wyniósł 2,05% w D2 i 1,61% w D3. Zostają przerwy, przesunięcia wierszy i miejscami brak widoczności znaku. Pikseli nie uzupełniamy.

Przed otwarciem oryginałów zapisaliśmy 120 PNG i [manifest](frozen.json.gz) z kolejnością, przekształceniami i sumami obrazów. D2 ma oryginały TIFF, D3 korzysta z mapy doc2image.json. Po próbie technicznej D2 utrwaliliśmy [sumy kodu i reguł](locked.sha256), następnie uruchomiliśmy identyczne reguły na D3. Weryfikacja badała nadruk w środku każdego fizycznego paska, bez użycia numeracji do lokalizacji. [Dane z siedmiu przedziałów](bands.csv.gz) pomijają obszary bez wystarczającego nadruku lub szerokości. Nie poprawialiśmy rekonstrukcji na podstawie wzorca.

## Wynik

| Korpus | Cała kolejność wg indeksu | Zlokalizowane paski | Zgodne styki | Rozbieżne | Bez oceny |
|---|---:|---:|---:|---:|---:|
| D2 | 19/20 | 478/507 | 438 | 9 | 40 |
| D3 | 85/100 | 1643/2292 | 1472 | 5 | 715 |
| Łącznie | 104/120 | 2121/2799 | 1910 | 14 | 755 |

Wynik według indeksu odtworzył S02 dla każdej strony, w sumie 2644 z 2679 styków. Nadruk pozwolił ocenić 1924 styki (71,82%). Dla 755 nie rozstrzygamy poprawności. Spośród 35 styków niezgodnych z numeracją 14 ma też rozbieżne położenie na oryginale, 3 są zgodne z nadrukiem, 18 pozostało bez rozstrzygnięcia.

| Ocena stron na podstawie nadruku | D2 | D3 | Razem |
|---|---:|---:|---:|
| Zgodność wszystkich styków | 7 | 18 | 25 |
| Co najmniej jedna rozbieżność | 1 | 6 | 7 |
| Część styków sprawdzona, bez wykrytej rozbieżności | 12 | 62 | 74 |
| Brak oceny wszystkich styków | 0 | 14 | 14 |

Poza bezpośrednimi sąsiadami sprawdzamy też odwróconą kolejność rozpoznanych pasków rozdzielonych niepewnymi elementami. Dlatego D3/D053 i D3/D078 mają status rozbieżności bez bezpośredniego styku oznaczonego jako błędny. Rozbieżności wskazują miejsca do przeglądu. Słaby, pusty lub powtarzalny nadruk oraz ograniczenie zakresu dopasowania mogą uniemożliwić ocenę.

## Co pokazały obrazy

- **D2/D001.** Udało się zlokalizować wszystkie 26 pasków. Wszystkie dziewięć przerw w numeracji ma potwierdzenie w nadruku.
- **D3/D035.** Kolejność 15–21, potem 1–14. Tylko jeden błędny styk spośród 20, lecz prawa część listu znalazła się po lewej. Analiza po pomiarze wykazała, że na 8 z 16 stron z niezgodnością numeracji wystarczyłoby zmienić początek ciągu. To D3/D010, D019, D028, D029, D035, D053, D074 i D096. Ten rachunek używa klucza i nie oznacza poprawy algorytmu.
- **D3/D049.** W układzie 19 → 21 → 20 → 22 środki nadruku na oryginale mają współrzędne poziome 485,6, 507,8, 531,5, 552,4 px po normalizacji. Paski 21 i 20 mają po pięć zgodnych przedziałów. Obraz wspiera układ algorytmu w tym miejscu. Pozostawiliśmy trzy błędy względem numeracji plików w archiwum. Cztery inne styki na stronie są nierozstrzygnięte.

## Dodatkowa diagnostyka geometrii

Z powodu 14 stron bez oceny styków wykonaliśmy [dodatkowy pomiar](whole_plan.md), bez zmiany głównego wyniku. Dopasowanie całej mozaiki do oryginału jednym obrotem, przesunięciem i skalą udało się według kryteriów technicznych na 120 stronach. Po sprowadzeniu obrazów do wysokości 1400 px sprawdziliśmy, czy ciemny piksel ma odpowiednik w promieniu 4 px. Mediany wyniosły 74,69% dla pikseli oryginału oraz 78,64% dla pikseli rekonstrukcji. W D2 było to odpowiednio 85,33% i 92,40%, w D3 72,97% i 76,24%. Miara reaguje na przesunięcie linii, jakość skanu i gęstość nadruku. Nie mierzy odsetka odzyskanych znaków ani słów.

## Powtórzenie

Wersje Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0 i opencv-python-headless 5.1.0. Z katalogu repozytorium i ze świeżymi katalogami roboczymi. Przed oceną kolejnych zbiorów porównać sumę manifestu z criteria.md. Ostatnie dwa polecenia są opcjonalne i wymagają ReportLab oraz fontów DejaVu Sans. Atlas odtwarza opis tej konkretnej wersji wyników. Oryginały, PNG i atlas pozostają poza publicznym repozytorium.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python freeze_s08i.py ../archive8i.zip ../freeze8i 5
sha256sum -c docs/S08i/locked.sha256
python match_s08i.py ../archive8i.zip ../freeze8i ../hits8i D2 6
python assess_s08i.py ../freeze8i ../hits8i ../eval8i D2
python match_s08i.py ../archive8i.zip ../freeze8i ../hits8i D3 7
python assess_s08i.py ../freeze8i ../hits8i docs/S08i
python report_s08i.py ../freeze8i ../hits8i docs/S08i
python whole_s08i.py ../archive8i.zip ../freeze8i docs/S08i 5
python -m unittest discover
python plates_s08i.py
(cd .. && python repo/atlas_s08i.py)
```

## Decyzja

Pozostawiamy ręczną kontrolę. W S08j sprawdzimy, czy rozpoznanie początku i końca strony na fizycznych paskach usuwa przesunięcia całych bloków. Algorytm nie może zobaczyć indeksów ani oryginałów. Wynik porównamy na wszystkich 120 stronach, licząc też regresje na 104 stronach zgodnych wcześniej z indeksem. To dalsza praca na znanym korpusie. S09 nadal wymaga oddzielnej próby na rzeczywistych ścinkach krzyżowych.
