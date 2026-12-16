# S06 • Czy odczyt znaków pomaga odrzucać błędne połączenia?

16.12.2026 · v0.7.0 · [Protokół](protocol.md) · [Wyniki](results.json) · [D3](D3.csv) · [D2](D2.csv) · [Grupy](groups.json)

**Decyzja.** Nie dodajemy lokalnego OCR do wyboru sąsiadów. Poprawę dało inne wykorzystanie geometrii. Gdy układ czterech fragmentów daje premię zamiast stanowić konieczny warunek, na D3 liczba błędów spada z 250 do 174. Dodatkowe uwzględnienie pewności odczytu zwiększa tę liczbę do 182. Na D2 wynik zmienia się z 57 do 35 i pozostaje na 35 po dodaniu OCR. Warunek powodzenia odczytu nie został spełniony. Dla pojedynczych połączeń jako nowy punkt odniesienia przyjmujemy wariant base. Zachowujemy geo4 i strict4 z S05 do porównań całych grup.

## Porównanie przy identycznej liczbie decyzji na każdej stronie

| D3 • 100 stron | Przyjęte | Trafienia | Błędy | Precyzja | Pokrycie |
|---|---:|---:|---:|---:|---:|
| S05 geo4 | 9028 | 8778 | 250 | 97,23% | 57,21% |
| S06 base | 9028 | 8854 | 174 | 98,07% | 57,70% |
| S06 ocr | 9028 | 8846 | 182 | 97,98% | 57,65% |
| S06 lex | 9028 | 8846 | 182 | 97,98% | 57,65% |

| D2 • 20 stron | Przyjęte | Trafienia | Błędy | Precyzja | Pokrycie |
|---|---:|---:|---:|---:|---:|
| S05 geo4 | 2097 | 2040 | 57 | 97,28% | 59,84% |
| S06 base | 2097 | 2062 | 35 | 98,33% | 60,49% |
| S06 ocr | 2097 | 2062 | 35 | 98,33% | 60,49% |
| S06 lex | 2097 | 2062 | 35 | 98,33% | 60,49% |

Precyzja to odsetek poprawnych połączeń wśród wybranych. Pokrycie to odsetek odzyskanych połączeń spośród 15 344 rzeczywistych styków w D3 lub 3409 w D2. Liczymy wszystkie cztery rzędy, także błędy na brzegach. Wynik 73,43% z głównego testu S05 miał inny mianownik i dotyczył środkowego rzędu. Ostrożny strict4 z precyzją 99,69% w D3 pokrywał jedynie 25,20% styków.

## Metoda

- Korzystamy z tych samych modeli [S04](../S04/README.md) i macierzy [S05](../S05/README.md). Podłużne krawędzie pochodzą ze skanów fizycznych pasków, cięcia poprzeczne są wirtualne. Znamy orientację, wymiary, kompletność i przynależność do strony. Generator zna kolejność pasków podczas kalibracji. Ocena kandydata nie korzysta z klucza odpowiedzi.
- Dla każdej strony wśród geometrycznie spójnych propozycji geo30 wybieramy tyle połączeń, ile uzyskał geo4, który wymagał domkniętego rombu. W base do oceny S05 po wzmocnieniu dodajemy dwa punkty za domknięty romb. Model korzysta z obrysu i nadruku już w S04. Nazwa „geometria” w raporcie oznacza tę zmianę reguły selekcji.
- Dla wszystkich 14 672 propozycji wyprostowaliśmy brzegi wiersz po wierszu. Łączymy dwie odpowiednie połówki o wymiarach 80 × 164 piksele. Pomijamy skrajny piksel i wybielamy obszar poza maską. Odczyt Tesseract 5.5.0 w języku angielskim, tryb jednego bloku. Uwzględniamy słowa z co najmniej dwoma znakami alfanumerycznymi, których ramka przechodzi o minimum 4 piksele na obie strony szwu. Ramka przecinająca szew nie gwarantuje prawidłowej transkrypcji.
- Wariant ocr dodaje średnią przeskalowaną pewność słów, bez odczytu dodaje zero. Wariant lex dodaje jeszcze wynik sprawdzenia ciągów liter w angielskim słowniku Hunspell według [protokołu](protocol.md). To prosty test fragmentów wyrazów. Tesseract sam wykorzystuje kontekst. Nie ocenialiśmy pełnych zdań, generowania tekstu ani dokładności odczytu znak po znaku. Przygotowując propozycje, nie kopiujemy słów do wyniku rekonstrukcji.
- Na D3 sygnał odczytu uzyskano przy 5684/11 939 propozycjach (47,61%), słownikowy przy 3297. Na D2 odpowiednio 1948/2733 (71,28%) i 1168. Silnik zgłosił pięć zbyt wąskich linii, wszystkie propozycje mają rekord wyniku. Nie przechowujemy transkrypcji, wyłącznie wskaźniki liczbowe.

## Weryfikacja

1. **Wpływ OCR.** Na D3 zmiana precyzji względem base wyniosła −0,089 punktu procentowego (95% od −0,187 do 0,000). Wprowadzono 95 prawidłowych wskazań i utracono 103. Wynik wzrósł na 4 stronach i spadł na 11, na 85 był remis. Na D2 zmiana wyniosła 0,000 (od −0,186 do +0,198). Wpływ dodatkowego słownika na sumę trafień był zerowy na obu zbiorach. Porównania są sparowane po stronach, 5000 powtórzeń losowania ze zwracaniem przy stałych wagach modeli.
2. **Wpływ premii.** Base pokonał geo4 o 0,842 punktu na D3 (od 0,477 do 1,249) i 1,049 na D2 (od 0,489 do 1,706). Porównanie samego OCR z geo4 błędnie przypisałoby tę poprawę odczytowi.
3. **Przy identycznej liczbie trafień.** Zatrzymując na każdej stronie ranking dokładnie po osiągnięciu liczby trafień geo4, na D3 uzyskaliśmy 152 błędy dla base, 158 dla ocr i 159 dla lex. Na D2 odpowiednio 17, 18 i 18. Do ustalenia tego progu potrzeba klucza odpowiedzi, dlatego jest to wyłącznie pomiar diagnostyczny. Dla mniejszego limitu decyzji (90%, zaokrąglenie w dół na każdej stronie) OCR dał 5 trafień więcej na D3 i jedno mniej na D2. Oba przedziały obejmują zero.
4. **Przetasowanie.** W 1000 losowych przetasowaniach sygnału OCR w obrębie strony co najmniej wynik wariantu ocr uzyskaliśmy w 585 przypadkach na D3 i 34 na D2. Sygnał w D2 może nieść informację, ale nie poprawił wyniku względem całkowitego pominięcia go. Nie dostrajaliśmy wag.
5. **Dodatkowa kontrola grup po ocenie głównej.** Liczba ścinków w bezbłędnych grupach co najmniej czteroelementowych na D3 wyniosła 4453 w geo4, 4409 w base, 4451 w ocr, 4402 w lex. Na D2 odpowiednio 846, 912, 879 i 955. Przedziały różnic względem poprzedniego wariantu obejmują zero. Wyższa precyzja pojedynczego styku nie gwarantuje poprawy całych grup.

## Odtworzenie

[Odczyt](../../ocr_s06.py) · [Ocena](../../run_s06.py) · [Grupy](../../control_s06.py) · [Testy](../../test_s06.py) · [Skróty wyników odczytu](hashes.json)

Środowisko [S04](../S04/README.md) oraz Linux z libtesseract.so.5, eng.traineddata i en_US.dic. Dokładne skróty plików i ścieżki są w ocr_s06.py. Po odtworzeniu macierzy S05 wykonaj w katalogu repo poniższe polecenia. W prywatnym archiwum katalog private/S06_evidence zawiera 120 plików liczbowych i może zastąpić ../ocr6 przy pominięciu kroku OCR.

```bash
export OPENBLAS_NUM_THREADS=1
python -m unittest discover
python ocr_s06.py ../datasets.zip ../s05scores ../ocr6 6
python run_s06.py ../s05scores ../ocr6 ../results6
python control_s06.py ../s05scores ../ocr6 > ../results6/groups.json
for file in ../results6/*; do cmp "$file" "docs/S06/${file##*/}" || exit 1; done
```

W plikach NPY kolumny oznaczają kierunek, źródło, cel, liczbę obserwacji OCR, ocenę OCR, liczbę obserwacji słownikowych i ich ocenę. CSV podaje liczbę trafień dla poszczególnych metod, n jest liczbą przyjętych styków. Ponowne odczytanie skanów przy zmianie liczby procesów z 7 na 6 dało 120 identycznych plików NPY oraz te same raporty. Przeszło 56 testów.

## Przygotowanie S07 i kontrola zakresu

[DeepRec](../S01c/README.md) ma osobne zestawy pasków opisane front i back. Nie są to skany dwóch stron tych samych fragmentów. W [zadaniu CUMCM 2013 B](https://github.com/Amoiensis/Mathmatic_Modeling_CUMCM/blob/master/CUMCM2013/Problem-B/赛题说明.md) załącznik 5 zawiera jedną kartkę dwustronną w siatce 11 × 19. Sprawdziliśmy [indeks plików](https://github.com/yushugulao/CUMCM-Archive/tree/ef5fa17360e7ea37547320849eac1469403cda97/竞赛资料/2013/B/赛题/2013B/附件5) i [tablice 3 i 4 z rozwiązania uczestników](https://github.com/Gaussio/CUMCM_ALL_Promblems-Papers/blob/47bcf85ab7842dbed9aa04b547de8fa3164f27f7/优秀论文_MarkDown/2013/2013-B-814/2013-B-814.md). Wszystkie 418 nazw tworzy 209 par. W repozytorium są wpisy po 130 bajtów, przykładowy 000a.bmp jest wskaźnikiem Git LFS. Nie zweryfikowaliśmy pikseli. Po odwróceniu kolejności kolumn 208 par w tablicach jest spójnych. Wiersz 5, kolumna 10 zawiera „la” na awersie i „1b” na rewersie. Nie poprawiamy tej pozycji automatycznie. Rozwiązanie uczestników wymaga niezależnego sprawdzenia.

[Kontrola indeksu](../../duplex_precheck_s06.py) przyjmuje JSON [drzewa Git](https://api.github.com/repos/yushugulao/CUMCM-Archive/git/trees/0eb8aea45dd84288f174c5133db1d3cf038f894e) i wymieniony plik Markdown. [Wynik](duplex.json) dotyczy metadanych. Do S07 potrzebujemy obrazów i sprawdzonego klucza ułożenia. Materiał konkursowy nie dowodzi istnienia odcisku konkretnej maszyny.

Zachowaliśmy S00–S05, dodaliśmy ocenę i kontrolę odczytu. Cel rekonstrukcji z weryfikowalnym źródłem, zakres i architektura pozostają bez zmian. Nie dodajemy rozpoznanych słów do dowodowego obrazu dokumentu.
