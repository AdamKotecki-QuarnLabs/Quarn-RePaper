# S09r · Pięć opcji, rzeczywiste kreski i brak odpowiedzi
18.12.2026 · v0.10.22 · [protokół](protocol.md) · [miary](metrics.csv) · [decyzje](decisions.csv).
 
Cztery wejścia rastrowe, 20 prób (16 z prawdziwym sąsiadem, 4 bez niego), 8 cięć w przerwie, 12 przez atrament (w tym 4 bez sąsiada). D2 i Ranca znane z wcześniejszych sprintów, dwa nowe publiczne obrazy: [2col.png](https://github.com/tesseract-ocr/tessdoc/blob/main/images/2col.png) i [eurotext.tif](https://github.com/tesseract-ocr/test/blob/main/testing/eurotext.tif), których fizycznego pochodzenia nie zweryfikowano. Oryginalne piksele; cięcie cyfrowe prostokątne, dopasowanie negatywów na podstawie podobieństwa wąskiego pasa do prawdziwego. Pełny klucz pochodzenia, nie pełne wyszukiwanie. 60 ślepych ocen Terra, trzy osobne wywołania. OCR Tesseract na złożonych kandydatach, jedynie jako kontrola diagnostyczna. 
 
| Metoda | Przyjęte prawidłowe /16 | Pierwsza hipoteza /16 | Top3 /16 | Odmowy przy sąsiedzie /16 | Odmowy bez sąsiada /4 |
|---|---:|---:|---:|---:|---:|
| Niezgodność kreski na styku (wymuszona) | 7 | 7 | 11 | 0 | 0 |
| Terra pełny kontekst | 6 | 10 | 15 | 10 | 2 |
| Terra lokalny pas | 0 | 0 | 0 | 16 | 4 |
| Terra sam OCR | 6 | 7 | 14 | 9 | 3 |

Pełne: 8/8 cięć przez atrament w top3, 7/8 w przerwach; na 2col 4/4, D2 4/4, Ranca 3/4, eurotext 4/4. OCR: 8/8 przez atrament, 6/8 w przerwach. Miara kresek: 8/8 i 3/8. Pełne odzyskuje cztery z pięciu wcześniejszych przeoczeń miary kresek i nie traci żadnego z 11 trafień; OCR odzyskuje trzy. Losowe top1/top3 oczekiwane 3,2/9,6 z 16, miara kresek przy losowym rozstrzyganiu remisów 6,3/11,9 (19/20 paneli ma jakieś remisy). Średnia długość rankingu pełnego i OCR na pozytywach 2,0625; baseline wykorzystuje zawsze trzy miejsca. Żaden przypadek z prawdziwym sąsiadem nie został błędnie zaakceptowany przez pełny obraz, lecz przy braku sąsiada zaakceptowano dwa negatywy; 6/8 wszystkich akceptacji poprawnych. OCR 6/8 (jeden błędny przy dostępnym sąsiedzie, jeden bez sąsiada). Lokalna odmowa 20/20 nie testuje wymuszonego rankingu lokalnego. N łączy niepewność i brak opcji. Brakujące opcje występują tylko przy cięciu przez atrament: nie porównujemy ich z cięciami w przerwie. Zaledwie 4 negatywy. Różnice top3 nie są potwierdzeniem statystycznym na populacji stron.

**Decyzja:** test potwierdza sens zachowywania kilku hipotez, nie automatycznego zatwierdzania pojedynczego styku. Pełny kontekst +25 p.p. top3 względem deterministycznej prostej miary kresek (15/16 vs 11/16). Ta miara nie jest pełnym rankingiem S09i. Nie promujemy silnika: S09i pozostaje championem. Nie utożsamiamy poprawnej hipotezy z odzyskanym dokumentem.

**S09s:** użyć kontrolowanego cyfrowego kosza z pełnym kluczem i co najmniej 3 kolejnymi połączeniami na korzeń. Porównać beam top3 geometryczny z top3 ocenianym pełnym obrazem i tańszym OCR, przy zachowaniu tego samego budżetu kandydatów; test ślepy, pomiar retencji prawdziwego łańcucha, jakości top1, błędnych zatwierdzeń i czasu. Przy cofnięciu zachowywać konkurencyjne układy i nie dopisywać liter. S10 niezależne fizyczne cięcia nadal priorytetem.

Audyt dryfu: zakres zachowany, oryginalne piksele, OCR tylko do oceny i nie do wynikowej rekonstrukcji. Trzy nowe testy, regresja 355 poprawnych, 3 błędy importu bez PyTorch.

## Reprodukcja
```sh
sha256sum -c docs/S09r/pre.sha256
python context_s09r.py /ścieżka/RePaper_S01c_paski.zip /ścieżka/do/2col_i_eurotext tmp09r
(cd tmp09r; sha256sum -c ../docs/S09r/panels.sha256)
# Oceny z pakietu pomiarów umieścić w tmp09r.
(cd tmp09r; sha256sum -c ../docs/S09r/frozen.sha256)
python eval_s09r.py tmp09r docs/S09r
python -m unittest test_s09r
```
