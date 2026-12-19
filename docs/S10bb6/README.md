# S10bb6 — nowe fizyczne referencje pasków, sygnał nadruku
19.12.2026 · v0.10.87 · wynik diagnostycznie dodatni dla nadruku, brak promocji.

## Źródło i poprawność klucza
[DocDataset, Liang i Li, IEEE TMM 2019](https://www.ece.lsu.edu/xinli/DocReassembly/index.html), [archiwum](https://www.ece.lsu.edu/xinli/DocReassembly/data/DocDataset.zip), 59 576 097 B, SHA256 d00ca3aabff4d099f716cc5f98ac9bef9e841bd2a891f8303e44cd27271ee364, CRC zgodne, wcześniej zinwentaryzowano w S10ak, brak wcześniejszego udokumentowanego pomiaru na tych trzech dokumentach. 27+56+39=122 fizyczne paski; 122 różne pliki PNG (unikalny SHA w obrębie grup), 122 dopasowane maski 0/255, po 1800/1750/1755 wierszy w grupie. Kolejność z order.txt jest pełną permutacją indeksów, definicja kierunkowego sąsiada potwierdzona w kodzie autorów [stripes_solver.cpp](https://github.com/xmlyqing00/DocReassembly/blob/master/src/solver/stripes_solver.cpp) i [debug_tool.cpp](https://github.com/xmlyqing00/DocReassembly/blob/master/src/debug_tool.cpp) (order[i+1] jest następnym ID). Maski autorów są wyznaczone z obrazu i wygładzone; obrys nie jest całkowicie niezależny od nadruku. W gt brak pełnych oryginałów real1–3; klucz pochodzi od autorów, bez niezależnej kontroli całej strony. Nie redystrybuujemy obrazów i kodu autorów, uprawnienia do użycia komercyjnego niezweryfikowane.

119 prawdziwych skierowanych par, 5145 błędnych skierowanych ID spośród 5264 możliwych bez pętli; 5026 negatywnych w ocenianych korzeniach (bez ostatniego paska każdej strony, który nie ma prawego sąsiada). To zależne obserwacje z trzech dokumentów; nie są 119 niezależnymi stronami. Mierzymy wybór w obrębie znanej strony z już ustawioną orientacją, nie wymieszany kosz i nie krótkie cięcie krzyżowe.

## Procedura
[Protokół](protocol.json) zapisany przed obliczeniami. W trakcie kontroli metadanych sprawdzono zawartość order.txt przed zamrożeniem; nie jest to podwójnie ślepa próba. Predykcje wykorzystują wyłącznie losowo uporządkowane obrazy i maski; mapowanie ID oddzielne od algorytmu, zapisano hash predykcji przed oceną, powtórzono bez pliku mapowania w katalogu wejściowym — identyczne bajtowo. Nie dopasowywano parametrów do wyników. S02 shape/ink/combined oraz greedy chain bez zmian w kodzie. Nowy stroke: pas 2–8 px wewnątrz krawędzi, znormalizowana względem jasnego papieru intensywność ciemnego nadruku, uśrednianie w 4 pikselach i wygładzanie w 3 binach, maksimum znormalizowanej korelacji ±40 binów (do 160 pikseli), bez zawijania. Paper: odległość RGB 85. percentyla. Fusion: równy udział rang kształt/nadruk; fusion_paper .45/.45/.10. Żaden wynik nie jest oceną ścisłej zgodności XY. Brak optymalizacji pozycji wspólnie dla wszystkich styków.

## Wyniki
| Metoda | Top1/119 | Top3/119 | Top12/119 | MRR | Łańcuch: poprawne styki/119 |
|---|---:|---:|---:|---:|---:|
| S02 shape |5|13|43|.1290|8|
| S02 ink |11|33|82|.2482|11|
| S02 combined |12|27|72|.2360|10|
| stroke |29|47|96|.3828|30|
| paper |1|4|17|.0728|5|
| fusion |14|30|79|.2584|13|
| fusion_paper |12|29|77|.2454|14|

Nadruk stroke kontra S02 combined: Top1 +17/119, Top3 +20/119, MRR +.14679, łańcuch +20/119. Kontra S02 ink: Top3 +14/119; real1 spadek 13→9, real2 wzrost 12→24, real3 wzrost 8→14. MRR rośnie na każdym dokumencie względem obu baseline (real1 stroke .362 vs ink .356; różnica mała). Żadna z 3 stron nie jest dokładna dla żadnej metody. Dodanie kształtu i papieru za pomocą stałych rang pogarsza sam sygnał stroke. Kolor papieru w tej próbie ma niską wartość rozróżniającą. Nie traktujemy wyboru najlepszego wariantu po tym pomiarze jako potwierdzonego niezależnego wyniku na nowych dokumentach.

## Testy i drift
8 nowych testów; pełna regresja 674/674. Zachowano model, runner i protokół P5 (SHA zgodne), nie dotykano predykcji ani klucza P5. Kontrola odchylenia: cel rekonstrukcji nieznanych dokumentów z dowodem pochodzenia, zakres i architektura produkcyjna bez zmian. S10bb6 jest nową kontrolą paskową, nie spełnia bramki krótkich ścinków. S10bb7: przygotować z góry zamrożony test krótkiej krawędzi, najpierw nowy rozłączny materiał z pełną lub wiarygodną referencją, a jeśli dostępne wyłącznie archiwalne P2–4, tylko jawna diagnostyka (bez promocji). Porównać stroke z dotychczasowym rankingiem przy tej samej puli hipotez, skalach krótkich krawędzi i z oceną położenia. P5 zachować do transferu wg istniejącej bramki.

## Reprodukcja
```bash
python current/transfer_s10bb6.py prepare DocDataset.zip input
mv input/mapping.json mapping.json
python current/transfer_s10bb6.py predict input predictions.json
sha256sum predictions.json
python current/transfer_s10bb6.py assess DocDataset.zip mapping.json predictions.json results.json
```
Surowe macierze i mapowanie anonimowych ID w paczce pomiarowej S10bb6; wyniki per dokument w [results.json](results.json).
