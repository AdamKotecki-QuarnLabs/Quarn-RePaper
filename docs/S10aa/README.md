# S10aa · wspólne dopasowanie długich i krótkich krawędzi
18.12.2026 · v0.10.55. [Protokół](protocol.md) · [Wyniki](results.json) · [Szczegóły](details.csv) · [Audyt zmienionych hipotez](witness_diagnostic.json).
Ten sam fizyczny DARPA Puzzle 1; 354 zorientowane korzenie, 4248 zamrożonych propozycji długich styków, 72 korzenie z częściową referencją 78 kierunków. Krótkie boki: pięć różnych fizycznych kandydatów z S09e color.csv przed premią za długie boki. Nie zmieniono lagów ani oryginalnych punktacji. Sprawdzono cztery różne ścinki: A→B długi styk, A↓C i B↓D dwa krótkie, C→D drugi długi; pozycje pionowe muszą zamykać pętlę w 32 px rektyfikacji. Analogicznie nad parą. Nie weryfikujemy pełnego przesunięcia poziomego ani kolizji masek. Jest to spójność częściowa, nie niezależny dowód ani pełna rekonstrukcja.
## Wynik główny — długie boki
| Wariant | Top1 korzenie /72 | Top3 oracle /72 | Top1 kierunki /78 | Top3 kierunki /78 | Zysk / strata korzeni |
|---|---:|---:|---:|---:|---:|
| Bazowy S09i top12 | 21 | 25 | 21 | 26 | 0/0 |
| Premia 1.0, krótkie fizyczne | 23 | 25 | 23 | 26 | 2/0 |
| Premia 2.0, krótkie fizyczne | 23 | 25 | 23 | 26 | 2/0 |
| Kontrola zależna auto.csv 1.0 | 23 | 25 | 23 | 26 | 2/0 |
| Kontrola zależna auto.csv 2.0 | 24 | 25 | 24 | 26 | 3/0 |

1100/4248 propozycji uzyskało wsparcie fizyczne, 335/354 korzenie miały co najmniej jedną wspartą propozycję. Kryterium diagnostyczne spełnione częściowo: +2 rank1 i brak strat, ale top3 nie wzrósł, więc bez promocji. Kontrola auto.csv korzystała już z długich boków przy tworzeniu krótkich, nie jest dowodem niezależnym.
20 permutacji identyfikatorów krótkich końców w grupach długości: przy wadze 1.0 wszystkie 21/72 rank1, przy 2.0 wyniki 19–22/72, top3 zawsze 25. To kontrola pomocnicza, nie formalne p-value ani uogólnienie na nowe arkusze.
## Archiwum rodzin
| Waga wsparcia pierwszego styku rodziny | Rank1 pierwszy /72 | Oracle top3 pierwszy | Rank1 suma potwierdzonych | Oracle top3 suma |
|---|---:|---:|---:|---:|
| 0 | 21 | 25 | 32 | 44 |
| 1 | 22 | 25 | 33 | 45 |
| 2 | 22 | 25 | 34 | 44 |
Archiwum 12 rodzin zachowane, pierwotny lider nadal dostępny; eksperymentalna lista nie zastępuje domyślnej. Nie wykonano oceny semantycznej.
## Audyt po wyniku
Przy wadze 1.0 zmieniono cztery rank1 na 72 korzeniach; dwa z nich to oba kierunki tej samej pary fizycznej 25–48, zatem 1 nowy różny styk, nie dwa niezależne połączenia. W obu kierunkach dodatkowy krótki styk czwórki jest obecny w częściowym kluczu; pozostałych dwóch dodatkowych styków nie potwierdzono. Dwa pozostałe zmienione wybory nie mają potwierdzenia przed ani po, nie nazywamy ich błędnymi lub poprawnymi. Nie ma możliwości wyliczenia pełnej precyzji. Graf 2D nie jest zamknięty w sensie zweryfikowanego całego obrysu, tylko modelowego pionowego domknięcia.
**Decyzja:** eksperymentalny challenger, bez promocji i bez zamiany lidera. S10ab: zweryfikować zgodność poziomą i kolizje masek rzeczywistych fragmentów w czwórkach; oddzielić rzeczywisty zysk od nadmiernej tolerancji modelu. Następnie ocenić większe grupy bez odrzucania alternatyw. S10d bez zmian. Jeden znany dokument, nie niezależna walidacja. Wagi 1/2 zamrożone przed wynikiem, nie wybieramy na podstawie wtórnego audytu.

Powtórzenie: `python cycle_s10aa.py . wynik_s10y wynik_s10aa` i `python diagnose_s10aa.py . wynik_s10aa`. Wymaga workL2 oraz zamrożonych danych S10y. Predykcje i potencjalne czwórki kontrolne zapisane przed kluczem. Wtórny audyt zapisano osobno.
Regresja: 496/496 testów.
