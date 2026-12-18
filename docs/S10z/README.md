# S10z · adaptacyjny powrót do rodzin na fizycznych ścinkach
18.12.2026 · v0.10.54. [Plan wstępny](protocol_initial.md) · [Plan z osobną kontrolą](protocol.md) · [Wyniki](results.json) · [Szczegóły](details.csv).
DARPA Puzzle 1, ta sama wcześniej znana kartka. Archiwum S10y 354 korzeni, 12 odmiennych rodzin na korzeń. Zachowano pierwotnego geometrycznego lidera w każdej aktywnej trójce. Nie zmieniano rankingu ani przesunięć. G1 sprawdza wzajemność pierwszej krawędzi (odwrócenie obu pasków, top3 odwrotnej krawędzi i zgodność lag do 12 pikseli po rektyfikacji). G2 wymaga zgodności obu krawędzi. To kontrola spójności tych samych obrazów, nie niezależny dowód. Żadna hipoteza nie jest zatwierdzana automatycznie.
| Polityka | Wszystkie korzenie: odwiedzone | Odmowy /354 | Znane 72: potwierdzone pierwsze | Potwierdzone styki razem | Pułap odwiedzonych pierwszych |
|---|---:|---:|---:|---:|---:|
| G1 stałe 3 | 1062 | 42 | 21 | 31 | 25 |
| G1 stałe 6 | 2124 | 31 | 21 | 32 | 30 |
| G1 stałe 12 | 4248 | 22 | 21 | 32 | 34 |
| G1 adaptacyjne | 1356 | 22 | 21 | 32 | 26 |
| G2 stałe 3 | 1062 | 50 | 20 | 30 | 25 |
| G2 stałe 6 | 2124 | 39 | 20 | 31 | 30 |
| G2 stałe 12 | 4248 | 33 | 20 | 31 | 34 |
| G2 adaptacyjne | 1434 | 33 | 20 | 31 | 26 |

Liczba odwiedzonych odnosi się do 354 korzeni, potwierdzone styki do częściowego klucza 72 korzeni. Liczenie odwiedzin to logiczne sprawdzenia hipotez, nie pomiar czasu ani kosztu całego generatora; dowody wzajemności zostały w tej implementacji obliczone uprzednio dla pełnego archiwum. G1 adaptacyjne oszczędza 68,1% logicznych odwiedzin względem stałego 12, 42/354 korzenie wymagają powrotu do archiwum. Na znanej części tylko 3/72 wymagały powrotu. G1 pozostawia 21 pierwszych trafień (0 utraconych, 0 nowych) i dodaje jedno potwierdzone połączenie drugie względem stałego 3. G2 traci 1 pierwszy styk względem geometrycznego lidera. G1 spełnia literalne kryterium diagnostyczne (zachowane 21 pierwszych i +1 drugi styk wobec stałej trójki), ale brak poprawy pierwszego styku; G2 nie spełnia kryterium. Nie ma podstaw do promocji. Lider pozostaje hipotezą nawet jeśli bramka nie przejdzie; fallback nie jest akceptacją. Aktywną trójkę uzupełniamy najpóźniej odwiedzoną odmienną rodziną, jeśli brakuje przechodzących kandydatów. 
## Rozkład przyczyn dla G1
Spośród 72 znanych korzeni: 21 pierwszy styk wybrany; 5 prawidłowy pierwszy styk odwiedzony, lecz niewybrany; 8 dostępny w archiwum, lecz nieodwiedzony z powodu wcześniejszego przejścia bramki; 38 niedostępny w archiwum. W aktywnym top3 oracle 25, odwiedzonych 26; pełne archiwum 34. To nie jest precyzja — niepotwierdzone styki mogą być błędne lub nieznane.

## Krótkie boki · osobna kontrola
Zamrożone piątki S09e, 378 zorientowanych końców, 54 znane kierunki. Porównujemy pierwszy proponowany numer i orientację, nie lag (brak wartości). 
| Polityka | Korzenie z hipotezą /378 | Pierwszy /54 | Pułap listy /54 |
|---|---:|---:|---:|
| Zwykła piątka | 378 | 6 | 22 |
| Wzajemność w odwrotnej trójce | 333 | 6 | 15 |
| Wzajemność w odwrotnej piątce | 357 | 6 | 18 |
Wzajemność nie poprawiła lidera, ogranicza pokrycie. Nie jest samodzielną bramką akceptacji. Zapisano anonimowe predykcje przed kluczem. [Wyniki](short_results.json).

**Decyzja:** bez promocji. Następny S10aa: dowód z dodatkowego, innego styku — spójność 2D (długie+krótkie krawędzie, cykle i konkurencja) na istniejących fizycznych ścinkach, bez wymogu konkretnej liczby stron. Zostawić archiwum 12 rodzin, aktywny top3 i lidera geometrycznego; nie zamykać eksploracji wyłącznie dlatego, że dopasowanie jest wzajemne. Bramka S10d bez zmian. Nie wykonano oceny semantycznej w tym sprincie; potrzebny dodatkowy sygnał. Nadal jeden wcześniej znany dokument, nie niezależny zbiór, brak precyzji. 

Powtórzenie: `python revisit_s10z.py . wynik_s10y wynik_s10z` (wymaga skanów workL2) i `python short_s10z.py . wynik_s10z`. Pierwotny protokół w protocol_initial.md; final_code.sha256 obejmuje protokół rozszerzony o kontrolę krótkich boków.

Regresja: 491/491 testów.
