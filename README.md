# Quarn RePaper

Projekt badawczy QuarnLabs. Badamy, jak odtwarzać dokumenty z fragmentów papieru i jak wskazać, które części wyniku da się potwierdzić na skanach. Każde połączenie powinno dać się sprawdzić w materiale źródłowym. Brakująca treść pozostaje luką.

**S02 · v0.3.0 · 16 grudnia 2026** — przy znanej stronie i orientacji pasków sam obrys dał 2143 poprawne sąsiedztwa na 2192 i pełną kolejność na 69 ze 100 stron D3. Po dodaniu nadruku uzyskano 85 kompletnych kolejności. Rozpoznawanie egzemplarza niszczarki pozostaje otwarte.

[Wyniki S02 i kontrole na skanach](docs/S02/README.md) · [Kod próby](run_s02.py)

[Źródła, ograniczenia i instrukcja S01c](docs/S01c/README.md) · [Kontrola danych](check_s01c.py)

[Wyniki S01b i wpływ skali wydruku](docs/S01b/README.md) · [Kontrola liczników](check_s01b.py)

[Uruchomienie generatora i wyniki S01](docs/S01/README.md) · [Kod](repaper.py) · [Testy](test_repaper.py)

## Wynik

Wzór cięć stosowano już do ręcznego składania ścinków. Znane są również metody łączące informację z dwóch stron kartki oraz metody minimalizujące sumę kosztów niedopasowania. Warto zbadać, ile dodatkowej informacji zachowują fizyczne ścinki przy małej ilości nadruku. Rozstrzygnie to porównanie z dobrze dobraną metodą odniesienia.

- [Raport S00 z odnośnikami do źródeł](docs/S00/PRZEGLAD.md)
- [Porównanie zastrzeżeń patentowych](docs/S00/PATENTY.md)
- [Metoda wyszukiwania i ograniczenia](docs/S00/KWERENDA.md)
- [Plan badań](ROADMAP.md)

Badania prowadzimy na własnych materiałach testowych albo dokumentach objętych zgodą dysponenta. W publicznej części projektu nie zamieszczamy wrażliwych skanów ani nieopublikowanych szczegółów rozwiązań rozważanych do ochrony.
