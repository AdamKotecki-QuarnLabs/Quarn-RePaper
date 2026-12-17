# Odtworzenie pomiaru

Odwołania do folderów w poleceniach zakładają uruchomienie z katalogu głównego projektu. Środowisko jak w S09c.3 i kompilator g++ z OpenMP. Pliki PNG i oryginalny PDF jak w [S09c.3](../S09c3/replay.md). W katalogu tmp/trial_e umieścić plansze E. Program do wycinania ma dwa tryby. Tryb plates nie importuje modułu symulacji. W trybie native odtwarzamy istniejące piksele z PDF. Plikiem wejściowym wyszukiwarki jest w obu przypadkach wyłącznie zestaw gotowych ścinków.

```sh
sha256sum -c docs/S09c4/pre.sha256
sha256sum -c docs/S09c4/extra.sha256
mkdir -p tmp/alt tmp/isolated tmp/output
python inputs_s09c4.py plates tmp/trial_e tmp/plates
python inputs_s09c4.py native tmp/umowa.pdf tmp/native
g++ -O3 -march=native -ffast-math -fopenmp -fPIC -shared profiles_s09c4.cpp -o tmp/match.so
cp search_s09c4.py consensus_s09c4.py tmp/isolated/
(
cd tmp/isolated
export OMP_NUM_THREADS=7
for d in plates native
do
  python search_s09c4.py ../$d ../match.so ../$d.csv
  python consensus_s09c4.py ../$d ../match.so ../alt/$d.csv
done
)
python score_s09c4.py tmp/umowa.pdf tmp
python score_s09c4.py tmp/umowa.pdf tmp/alt extra
python viewer_s09c4.py tmp tmp/output/RePaper_S09c4_top5.html tmp/umowa.pdf
python -m unittest test_s09c4
```

Wyniki są porównywane z zapisanymi sumami SHA-256 list. Kompilator, sprzęt i wersje bibliotek mogą zmienić sortowanie bliskich remisów. W takim wypadku zachować bazowe sumy. W celu sprawdzenia oryginalnego pomiaru można umieścić odpowiednie zamrożone CSV z pakietu pomiarowego w tmp i tmp/alt.

```sh
python scramble_s09c4.py apply tmp/plates tmp/scrambled
python consensus_s09c4.py tmp/scrambled tmp/match.so tmp/scrambled.csv
python scramble_s09c4.py check tmp/scrambled.csv tmp/plates_details.csv
python physical_s09c4.py extract darpa tmp/darpa
python search_s09c4.py tmp/darpa tmp/match.so tmp/base.csv
python consensus_s09c4.py tmp/darpa tmp/match.so tmp/mutual.csv
python physical_s09c4.py assess tmp
python paper_s09c4.py rank darpa tmp
python paper_s09c4.py assess tmp
python paper_s09c4.py balanced tmp
```

Katalog darpa zawiera dane po segmentacji z S08l.2. Po zmianie etykiet i obrotów sprawdzamy tożsamość w oryginalnym układzie. Plik paper_invalid.json to zapis błędnego przebiegu sprzed poprawki, wyłącznie w celach audytowych.

W plikach propozycji plates.csv i native.csv lista pięciu dla ścinka wymaga ograniczenia rank do zakresu 1–5. Są tam również inne propozycje z pierwszej piątki dla osobnego boku. Wtedy filtrujemy po side i side_rank. Kolumny last i side_last podają ostatnią pozycję grupy o tym samym wyniku. Bok R, L, T, B oznacza prawy, lewy, górny, dolny według orientacji obrazu źródłowego. Turn 1 obraca kandydata o 180°. Wektor dx, dy przesuwa jego lewy górny narożnik względem źródła po wykonaniu obrotu. Pliki details to ujawniony klucz wraz z wynikiem pomiaru, numer 0 w kolumnie rank oznacza brak trafienia. W zestawie pierwotnym i dodatkowym porównujemy te same ścinki. W oknie HTML znajdują się oryginalne obrazy dokumentu. Nie wolno przekazywać okna agentom w ślepej próbie.

Jednostronicowe podsumowanie tworzy polecenie `python report_s09c4.py tmp tmp/output`.
