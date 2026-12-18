# S10n — archiwum hipotez oraz rozdzielenie kryteriów retencji
18.12.2026 · v0.10.42. Nowe podobne strony C (64 ścinki, 8 braków, seed 20261229); A/B powtórzone teksty z nową symulacją, nie są pomiarem S10n.
## Protokół
Generator S10c/S10i, retencja S10l bez zmian. Ramię elite: rodzic plus top3 S10l, deduplikacja względem etykiet stron. Ramię archive: wszystkie 12 z listy S10l, zawierają rodzica i top3. Niezależnie od klucza: 12 uporządkowanych par w obu ramionach (elite wszystkie kombinacje, powtórzenie jeżeli mniej niż 4 ziarna; archive przypisanie maksymalizujące sumę .6 odległości położeń + .4 odległości podziału, każdy z 12 ziaren raz jako biorca i raz jako dawca). Dla każdej pary ten sam operator S10m (podzbiory cykli/przeszczepy bloków) i limit 40 propozycji po generowaniu, 20 każdego typu o ile dostępne; losowanie deterministyczne i przeniesienie niewykorzystanego limitu. Deduplikacja, ziarna zachowane; maks. 480 przed deduplikacją + ziarna; rzeczywiste liczby mogą być mniejsze. Jest to dopasowany limit par i proponowanych wariantów po operatorze, nie identyczny czas CPU ani liczba wszystkich wewnętrznych prób.
Shortlista 12 identyczna reguła S10m z chronionym rodzicem i trzema pierwotnymi hipotezami (unikalne); pozostałe wg geometrii, granic, kontekstu linii, podobieństwa trigramów OCR, dywersyfikacji i miękkich blokad. OCR po 12 na ramię, cache z istniejącej listy i wspólnych układów. Na każdej liście dwa automatyczne top3: stara reguła S10l (84/85) i rozdzielenie ról (86/87): 1. max geometrii; 2. max .45 granice +.30 kontekst wierszy +.25 OCR (położenie, tylko proksy), 3. .7 jakości (.35 geo+.45 leksyka+.20 OCR) + .3 odległości (.35 pozycje+.65 strony) od najbliższego już zachowanego. Wszystkie wartości rangowane, wybieramy różne układy. Dwaj świeży agenci oceniają 84 i 87 (88/89), pozostałe ramiona służą osobnej ablacji top3 bez dodatkowego agenta. Losowe etykiety, brak klucza, tylko obrazy, izolacja proceduralna; nie Terra. Żadna pełna rekonstrukcja nie jest automatycznie akceptowana.

## Wynik C
Maksima względem klucza (oracle) osobne; mogą pochodzić z różnych układów.
| etap | liczba | max par/92 | max pozycji/64 | max przypisań stron/64 |
|---|---:|---:|---:|---:|
| Początkowa wiązka | 3 | 37 | 3 | 44 |
| S10l lista | 12 | 42 | 10 | 44 |
| S10l top3 | 3 | 41 | 9 | 36 |
| Elite pełny | 426 | 44 | 10 | 48 |
| Archiwum pełne | 457 | 42 | 12 | 46 |
| Elite lista | 12 | 41 | 9 | 38 |
| Archiwum lista | 12 | 41 | 10 | 44 |
| Elite top3 stary | 3 | 36 | 9 | 36 |
| Archiwum top3 stary | 3 | 41 | 9 | 36 |
| Elite top3 role | 3 | 36 | 9 | 36 |
| Archiwum top3 role | 3 | 33 | 9 | 36 |

469 vs 474 propozycje przed deduplikacją, identyczny limit 480 (12 par po maks. 40), odpowiednio 426 i 457 unikalnych wraz z ziarnami. Propozycje wewnętrzne przed limitem nie są dopasowane czasowo. 12 OCR na ramię, odpowiednio 8 i 4 nowe wywołania dzięki cache. Oba ramiona mają 7 blokad probabilistycznych rodzica dostępnych dla preferencji, nie dowód prawdziwości.

| wybór | pary/92 | poz./64 | przypisania stron/64 |
|---|---:|---:|---:|
| Rodzic | 37 | 3 | 36 |
| Elite + agent | 36 | 1 | 34 |
| Archiwum + agent | 31 | 2 | 36 |

Elite V>U>W (niska do umiarkowanej pewność), archive U>V>W (niska). Żaden kompletny. Szersze źródło ze starą retencją poprawia oracle top3 styków 36→41, bez poprawy pozycji/stron. Nowa selekcja ról w szerszym koszu traci 8 styków oracle (41→33) przy niezmienionych pozycjach (9) i stronach (36); nie stosować. Oba końcowe wybory gorsze od rodzica w co najmniej dwóch kryteriach; nie dowodzą przewagi. Różni agenci i różne metody retencji w końcowych ramionach, automatyczna ablacją pozwala oddzielić wpływ retencji na oracle. Nowy C to pojedyncza próba syntetyczna; brak fizycznego potwierdzenia. PyTorch 2.16.0+cpu zainstalowany, pełne testy 447/447.

## Decyzja
Bez promocji, S09i nadal referencja, S10d czeka na skany. S10o: zmienić kolejność procesu dla C w osobnym challengerze: najpierw oszacować rozdział stron za pomocą styków i dłuższych wiarygodnych łańcuchów, utrzymywać alternatywne partycje bez wczesnego wyboru, następnie układać położenia osobno w obrębie każdej partycji. Porównanie z dotychczasową wspólną optymalizacją przy ustalonym budżecie; osobny pomiar rozdzielenia stron i położeń, przy zachowaniu rzeczywistej ewidencji fragmentów. Cel i architektura nadrzędna bez zmian.
