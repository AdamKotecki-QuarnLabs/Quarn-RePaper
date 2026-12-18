# S10af · retencja hipotez i ślepy agent
18.12.2026 · v0.10.60 · [protokół](protocol.md) · [wyniki](results.json) · [ślepy audyt](blind_audit.json).
Zachowano wszystkie 5082 grupy na 173 korzeniach; bez zmiany punktacji i geometrii. 20 permutacji identycznych z S10ae. Lider niezmieniony. Predykcje zapisano i zahashowano przed oceną.
| Ramię | Pierwszy /72 | Korzenie nowego styku /173 | Kierunki | Pary fizyczne |
|---|---:|---:|---:|---:|
| Rank1 | 7 | 14 | 8 | 6 |
| Top3 wg oceny | 7 | 36 | 19 | 13 |
| Top3 S10ae | 7 | 35 | 18 | 13 |
| Top3 nowy styk | 7 | 38 | 19 | 13 |
| Top3 oba kryteria | 7 | 37 | 18 | 13 |
| Top12 wg oceny | 7 | 45 | 22 | 15 |
| Pełna pula | 7 | 51 | 28 | 19 |
W top3 wszystkie 173 korzenie już mają różne nowe styki (co najmniej dwa). Kontrole null top3 nowy: 8–21 korzeni, 6–15 kierunków, 6–12 fizycznych par; pełna pula 17–35 korzeni. Przewaga w liczbie korzeni nie jest przewagą dokładności kompletnych układów. 38/51 = 74,5% możliwości pełnej puli; 45/51 = 88,2% w top12.
## Ślepa ocena 
Niezależny agent bez historii projektu widział wyłącznie 12 anonimowych plansz S10ae i instrukcję; wybory zapisane przed audytem. 12/12 wyborów, 10 zmian względem geometrii; 6 wysokich, 5 średnich, 1 niska pewność. W 9/12 przypadków żadna alternatywa nie zawierała potwierdzonego styku. W 3 przypadkach z dostępnym dowodem pierwszy styk 2→2, drugi 1→1, krótki 1→1, piąty 1→2 (plansza 05), suma 5→6. Agent wybrał oba dostępne potwierdzone nowe styki w tej próbie. Wystąpienia, nie niezależne fizyczne pary; nie znamy rzeczywistej liczby błędów. Wysoka pewność nie jest kalibrowana. Nie zmieniano rankingu na podstawie ocen.
**Decyzja:** bez promocji. Zachować archiwum top12 i pełną pulę; top3 nowy zwiększa pokrycie korzeni o 3 względem S10ae, ale nie liczbę par fizycznych. S10ag: porównać w ślepej próbie ocenę samego nowego styku z układem pięciu fragmentów (te same alternatywy, oddzielni oceniający, możliwość odmowy), kontrolować dostępność potwierdzeń oraz nieznane. Bez strojenia parametrów, S10d bez zmian. 526/526 testów (7 nowych). 
Powtórzenie: python diversity_s10af.py generate . ../y ../ae ../af; python diversity_s10af.py assess . ../y ../ae ../af; python diversity_s10af.py blind . ../y ../ae ../af.
