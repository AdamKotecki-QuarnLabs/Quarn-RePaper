# S08i · Prawdziwe paski i oryginały dokumentów

**Korekta z 17 grudnia 2026 po S08h.** Poprzedni plan S08i dotyczący dokładania sztucznych formularzy jest wycofany. Wpis „bez dryfu” przy S08h pomijał zmianę pochodzenia danych. Badanie główne ma łączyć skany fizycznie zniszczonych dokumentów z ich oryginałami. Zachowujemy dotychczasowe eksperymenty w historii. Nie zaliczamy symulacji do oceny skuteczności na papierze.

## Jakimi materiałami dysponujemy

W [archiwum DeepRec-PR20](https://drive.google.com/file/d/1hWpdOemB4ERppMBYRgKItK5zoGgy_qc3/view) sprawdzonym w [S01c](../S01c/README.md) jest 4274 fizycznych pasków z 180 stron przed filtrowaniem. Suma SHA-256 z metadanych źródła zgadza się z [zapisem S01c](../S01c/results.json). Ostatnia kontrola polegała na porównaniu sumy oraz przeliczeniu wcześniejszych wyników na poziomie stron i mieszanek, bez ponownego pobrania obrazów.

| Zbiór | Paski | Oryginał tej samej strony | Zastosowanie |
|---|---:|---|---|
| D2 · S-ISRI-OCR | 507 | 20 plików TIFF w `datasets/D2/integral/` | Próba techniczna. Dostępne także skany przed wyodrębnieniem pasków. |
| D3 · S-CDIP | 2292 | 100 plików wskazanych w `datasets/D3/mechanical/doc2image.json` | Próba główna na znanym korpusie. |
| D1 · S-Marques | 1475 | W projekcie brak potwierdzenia pełnego zestawu par | Poza oceną względem oryginału do czasu weryfikacji. Brak gotowych masek. |

DARPA Puzzle 1 dostarczył skan ścinków krzyżowych. W materiale sprawdzonym w S01c brak zweryfikowanego przypisania każdego ścinka do oryginału. CUMCM ma rozwiązanie konkursowe, ale pochodzenie cięć nie zostało potwierdzone. ShredBench jest symulacją. Tych wyników nie włączamy do miar dla D2 i D3.

## Co rzeczywiście zmierzyliśmy

- [S02](../S02/README.md) przy znanej orientacji i paskach jednej strony, obrys z nadrukiem. Według numeracji pasków prawidłowa kolejność na 19/20 D2 i 85/100 D3. Sąsiedztwa 478/487 oraz 2166/2192. Nie sprawdzono w ten sposób pionowego wyrównania ani zgodności odtworzonego tekstu z oryginałem.
- [S08, wyłącznie strips.csv](../S08/strips.csv), grupy po 10 stron, wariant gate, bez usuwania pasków. D2 ma 356/487 prawidłowych styków i jeden między stronami. D3 ma 1637/2192 prawidłowych styków i dwa błędy w obrębie stron. Kompletne łańcuchy odpowiednio 0/20 i 1/100. Algorytm może odmówić połączenia i używa wyłącznie obrysów, więc różnicy względem S02 nie można przypisać samemu mieszaniu.
- [S08, D049](../S08/README.md) zawiera częściową kontrolę nadruku względem oryginału. Trzy pasy wysokości wskazały możliwe odwrócenie numeracji pasków 20 i 21. Wynik według indeksu pozostaje bez zmian do niezależnego rozstrzygnięcia.
- S03–S06 łączyły fizyczne paski z symulacją cięć poprzecznych. W części S07–S08 i w S08b–S08g korzystano z cyfrowych podziałów oryginałów lub generowanych formularzy. S08h badał podmiany na wygenerowanych formularzach. Żaden z tych wariantów nie mierzy skuteczności na fizycznych ścinkach krzyżowych.

## Następny pomiar, jeszcze niewykonany

1. Zweryfikować archiwum według SHA-256 z S01c. Sprawdzić dostępność obu elementów każdej pary. Dopuścić wyłącznie fizyczne paski z katalogów `mechanical` i ich skany. Bez generowania stron, doginania krawędzi, nowych cięć ani sztucznych ubytków. Braki w danych wykazać jawnie.
2. Odtworzyć wynik S02 na D2 i D3. Podczas składania ukryć wzorzec, numery, ścieżki i kolejność wejściową. Zapisać i zamrozić kolejność oraz obraz rekonstrukcji przed otwarciem wzorca przez proces oceny.
3. Na D2 ustalić sposób porównania nadruku we wnętrzach pasków z oryginałem, uwzględniając różnice skali, przesunięcia i zniekształcenia skanu. Zamrozić reguły przed D3. Nie poprawiać układu na podstawie wzorca. Przypadki niejednoznaczne, w tym puste paski, pozostawić nierozstrzygnięte. Osobno pokazać D2/D001 i D3/D049.
4. Dla każdej strony zestawić oryginał, rekonstrukcję i miejsca rozbieżności. Raportować oddzielnie poprawność kolejności według indeksów, zgodność z oryginałem i zakres, którego nie dało się sprawdzić. Uwzględnić wszystkie 120 stron w rozliczeniu. D2 i D3 były używane wcześniej, więc jest to kontrola znanego wyniku.
5. Oddzielnie prowadzić walidację cięcia krzyżowego dopiero po potwierdzeniu skanów fizycznych ścinków i odpowiadających im oryginałów. Pierwszeństwo mają istniejące korpusy.
