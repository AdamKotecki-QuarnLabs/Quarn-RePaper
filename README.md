# Quarn RePaper

Projekt badawczy QuarnLabs. Badamy, jak odtwarzać dokumenty z fragmentów papieru i jak wskazać, które części wyniku da się potwierdzić na skanach. Każde połączenie powinno dać się sprawdzić w materiale źródłowym. Brakująca treść pozostaje luką.

**S01 · v0.2.0 · 16 grudnia 2026** — działa generator ścinków i pomiar poprawności połączeń. Próba na papierze jest otwarta. Samodzielne odtwarzanie dokumentów pozostaje kolejnym etapem.

[Uruchomienie generatora i wyniki S01](docs/S01/README.md) · [Kod](repaper.py) · [Testy](test_repaper.py)

## Wynik

Wzór cięć stosowano już do ręcznego składania ścinków. Znane są również metody łączące informację z dwóch stron kartki oraz metody minimalizujące sumę kosztów niedopasowania. Warto zbadać, ile dodatkowej informacji zachowują fizyczne ścinki przy małej ilości nadruku. Rozstrzygnie to porównanie z dobrze dobraną metodą odniesienia.

- [Raport S00 z odnośnikami do źródeł](docs/S00/PRZEGLAD.md)
- [Porównanie zastrzeżeń patentowych](docs/S00/PATENTY.md)
- [Metoda wyszukiwania i ograniczenia](docs/S00/KWERENDA.md)
- [Plan badań](ROADMAP.md)

Badania prowadzimy na własnych materiałach testowych albo dokumentach objętych zgodą dysponenta. W publicznej części projektu nie zamieszczamy wrażliwych skanów ani nieopublikowanych szczegółów rozwiązań rozważanych do ochrony.
