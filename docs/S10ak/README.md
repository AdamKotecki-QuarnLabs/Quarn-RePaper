# S10ak · replikacja i duże pozyskanie danych
18.12.2026 · v0.10.65. [Wyniki](result.json) · [Protokół](protocol.json) · [Spis skanów](inventory.json).

## Ślepa replikacja bramek S10aj
Zamrożono obrys i równomierną średnią cech: propozycja zastępuje geometrycznego lidera tylko przy ściśle większej wartości danej cechy, odmowa zachowuje lidera. Wykluczono 36 nieskierowanych fizycznych par z wszystkich opcji AH, nie powtórzono par między planszami ani fizycznych korzeni. Z top12 dobrano z kluczem 6 przypadków dostępnego odzysku, 3 zachowania oraz 3 niepotwierdzone; w odzysku dołączono znane trafienie do lidera i najwyższego dostępnego innego kandydata. Nie jest to ślepa selekcja próby ani oszacowanie trafności populacji. Pary pochodzą z tego samego dokumentu. Świeży agent oglądał wyłącznie losowo permutowane anonimowe plansze, 2 odmowy. Zapis wyborów przed oceną.

| Ramię | Potwierdzone /12 | Odzysk | Utrata | Podmiany |
|---|---:|---:|---:|---:|
| Geometria | 3 | 0 | 0 | 0 |
| Agent | 6 | 4 | 1 | 5 |
| Agent + obrys | 7 | 4 | 0 | 4 |
| Agent + średnia | 5 | 3 | 1 | 4 |

**Decyzja:** obrys kandydatem do walidacji na innym dokumencie, bez promocji. Średnia nie powtórzyła poprawy AH. Nieznane pary nie są klasyfikowane jako błędne. S10d pozostaje niezaliczone. Wzbogacenie próby zawyża potencjalny odzysk.

## Rozszerzenie rzeczywistych danych
Działająca kopia publicznych konkursowych archiwów [John Culp](http://www.johnculp.net/sc/sc.html): Puzzle 2–5, 33 skany TIFF 400 DPI, CRC bez błędów. Dokładne SHA256 archiwów i plików w inventory.json. Wstępny detektor obiektów na tle magenta (skala 1/2, operacje morfologiczne 3x3; usuwanie nagłówków) wykrył 10 013 obszarów: P2 368, P3 1105, P4 2308, P5 6232. 299 oznaczonych według dotychczasowych limitów wielkości; w P2 długie paski same przekraczają limit. W dwóch skanach P4 nie rozpoznano automatycznie etykiety, możliwy błąd liczenia. To liczba komponentów, nie zweryfikowanych fizycznych ścinków. Nie ma klucza położenia w ZIP (skany i pytania). P2 rozwiązanie [Wikimedia](https://commons.wikimedia.org/wiki/File:Puzzle2_Solution_DARPA.png) jest niezależnym źródłem do budowy częściowego klucza. Pliki nie są dodawane do publicznego repo.

[DocDataset](https://people.tamu.edu/~xinli/DocReassembly/index.html), działające [LSU ZIP](https://www.ece.lsu.edu/xinli/DocReassembly/data/DocDataset.zip), 59 576 097 B, CRC pełne, lustrzana kopia TAMU identyczna SHA256. W katalogach real1_27, real2_56, real3_39 znajduje się 122 PNG pasków (27/56/39), bez liczenia masek. Danych cyfrowych nie doliczano. Zbiór paskowy, osobna kontrola. Licencję i sposób uzyskania klucza należy zweryfikować przed redystrybucją i oceną.

Kolejne źródła: [CCSD DOI](https://doi.org/10.6084/m9.figshare.1136126) 12 stron ciętych krzyżowo z kluczem, archiwalny link 404 (S09f), API figshare 403. [Richter i in.](https://d-nb.info/1237622654/34) 120 ręcznie podartych stron z opisanym kluczem, brak zweryfikowanego działającego downloadu. [LSU GVC](https://www.ece.lsu.edu/xinli/FragmentImageRepository/index.html) 40 zestawów ręcznie podartych + 10 puzzli, dostęp na prośbę, nie pozyskano. Nie wliczono ich do wyników.

## Następny krok S10al
Najpierw P2: kontrola segmentacji w pełnej rozdzielczości, rozdzielenie długich pasków od krótkich ścinków, orientacja, budowa klucza z publicznego rozwiązania w procedurze oddzielonej od predykcji, baseline vs zamrożony obrys. P3–5 zachować do transferu. Nie wybierać progu na nowej próbie testowej. Liczyć wynik po dokumencie oraz po parze; brak etykiety pozostaje nierozstrzygnięty. P5: indeksowanie cech zamiast pełnej macierzy kwadratowej, top-k i iteracyjne rozwijanie 3 układów. Gładki papier z kluczem nadal potrzebny.

Powtórzenie: `python inventory_s10ak.py ../sources_ak ../ak/inventory`; `python blind_s10ak.py generate . ../ak ../aj ../ah ../ac`; po ślepej ocenie `python blind_s10ak.py assess . ../ak`.

Regresja: 548/548 testów (4 nowe).
