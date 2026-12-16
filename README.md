# Quarn RePaper

Projekt badawczy QuarnLabs. Badamy, jak odtwarzać dokumenty z fragmentów papieru i jak wskazać, które części wyniku da się potwierdzić na skanach. Każde połączenie powinno dać się sprawdzić w materiale źródłowym. Brakująca treść pozostaje luką.

**S02b · v0.3.1 · 16 grudnia 2026** — w głównej próbie nie potwierdziliśmy przewagi odpowiadających sobie pozycji na dwóch kartkach. W osobnej próbie sam obrys wskazał właściwego sąsiada na pierwszym miejscu w 1997 z 2192 zapytań w puli 2292 pasków D3. Ocenialiśmy pojedyncze połączenia przy znanej orientacji.

[Wyniki S02b](docs/S02b/README.md) · [Plan testu](docs/S02b/protocol.md) · [Kod](run_s02b.py)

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
