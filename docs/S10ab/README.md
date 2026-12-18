# S10ab · wzajemność czwórek i osiągalność sześciu ścinków
18.12.2026 · v0.10.56. [Protokół](protocol.md) · [Wyniki](results.json) · [Liczebności](witness_stats.json).
Po odtworzeniu sesji z właściwej kopii v0.10.55 (MD5 94cede5bc57b3bcc2697afbdfdc12c96) brak masek źródłowych workL2. Próba odzyskania skanu nie powiodła się. Nie sprawdziliśmy kolizji ani pełnego domknięcia w poziomie. W zamian wykonano audyt zamrożonych fizycznych pomiarów DARPA (bez ponownego pomiaru pikseli).
Ponownie enumerowano wszystkie czwórki, a nie tylko wcześniej wybrane. Odtworzenie wartości wsparcia S10aa dokładne dla fizycznego grafu i 20 permutacji. Cztery niezależne warianty, premia 1.0.
| Wariant | Wspierane propozycje /4248 | Top1 /72 | Top3 /72 | Top1 /78 kierunków |
|---|---:|---:|---:|---:|
| Bez premii | — |21|25|21|
| S10aa |1100|23|25|23|
| Pion <16 px |888|23|25|23|
| Długie wzajemne ±12 px |798|23|25|23|
| Wszystkie wzajemne |505|23|25|23|
Ostatni wariant usuwa 54,1% wspieranych propozycji, nie samych kandydatów; archiwum top12 zachowano. Waga 2 daje te same wartości trafień. Poprawa 2/72 względem bazy to jedna fizyczna para, bez strat, top3 bez zmian. W kontrolach null przy wadze 1 wszystkie 21/72 poza jedną kontrolą all_recip z 22/72. Nie ma formalnej istotności ani niezależnego pomiaru.
## Większe układy
Dwie czwórki dzielące dokładnie tę samą pionową krawędź mogą połączyć się w sześciowęzłowy układ bez powtórzonego ścinka. Wyliczono 249 ukierunkowanych możliwości z 158 korzeni; 20 permutacji 77–147 możliwości i 58–99 korzeni. Liczby obejmują orientacje i zależności, brak oceny poprawności sześciu ścinków. To wyłącznie graf z przybliżonym domknięciem pionowym, nie fizyczny montaż. 
## Decyzja
Bez promocji. Wzajemność redukuje wsparcie bez utraty znanego wyniku; brak podstaw do kasowania alternatyw lub utożsamiania niepotwierdzonego styku z błędem. S10ac: odzyskać/autoryzować źródłowe maski, zamrozić ich wersję, wykonać pełne domknięcie XY i kolizje; dopiero potem renderować większe grupy dla oceny semantycznej. Niezależna bramka S10d bez zmian.
Powtórzenie z katalogu repo: python reciprocal_s10ab.py generate . ../y ../aa ../ab ; python reciprocal_s10ab.py assess . ../y ../aa ../ab. Źródła y i aa to archiwa pomiarowe S10y/S10aa, nie wymagają masek.

Testy: 6/6 nowych. W pełnym discovery 309 pozycji, 36 błędów importu / zależności środowiskowych; brak potwierdzenia pełnej regresji (poprzedni pełny wynik 496/496). Log w pakiecie pomiarowym. Nie uznajemy za regresję funkcjonalną ani za zaliczenie pełnego zestawu.
