# S10ae · wzrost o jeden ścinek i ślepy audyt
18.12.2026 · v0.10.59. [Protokół](protocol.md) · [Liczebności](counts.json) · [Wyniki](results.json) · [Ślepy audyt](blind_audit_ad.json).
## Ślepa ocena S10ad
Odrębny agent bez historii projektu widział wyłącznie trzy plansze i instrukcję. Wybrał B, B, A; ranking geometryczny A, B, B. W dwóch przypadkach zmienił wybór. Żadna z siedmiu alternatyw nie zawierała styku potwierdzonego w częściowym kluczu. Nie da się ocenić trafności wyborów, mimo wysokiej pewności agenta. Zachowano oryginalne uzasadnienia i hash decyzji przed audytem. Nie używano wyborów do strojenia.
## Wzrost geometryczny
Start: 257 czwórek S10ac side=0 loose, 173 zorientowane korzenie; rozszerzenie o jeden ścinek na prawo od górnego lub dolnego sąsiada. Sprawdzono kolizje wszystkich par w obu położeniach D. Wymaganie kolizji <=3%, bez wymuszania drugiego nowego ścinka. Brak optymalizacji parametrów. 
| Wariant | Grupy | Korzenie | Pokrycie znanych /72 | Top1 /72 | Top3 /72 |
|---|---:|---:|---:|---:|---:|
| S10ad 6 |24|20|5|1|1|
| 4 loose |257|173|38|7|7|
| 5 loose |5082|173|38|7|7|
| 5 loose + wzajemność |1613|81|16|4|4|
| 5 strict <=1% |33|8|2|1|1|
5 loose zachowuje wszystkie korzenie czwórek, wszystkie 173 mają więcej niż jedną hipotezę. Tylko 54 mają co najmniej dwa różne pierwsze sąsiady w top3 (tak samo jak czwórki). Pierwszy styk w ustalonej grupie, nie globalny ranking S10ac; nie porównujemy bezpośrednio 7/72 z 23/72 z s10ac. 
W 173 liderach 5 loose 14 wystąpień potwierdzonego nowego styku (8 różnych zorientowanych kierunków, 6 par fizycznych); oracle top3 35 korzeni z potwierdzonym nowym stykiem (18 różnych kierunków, 13 par); pełna pula 28 kierunków, 19 fizycznych par. Są to potwierdzenia tylko w częściowym kluczu, nie miernik całkowitej precyzji. Kontrole null 1934–3187 grup, 0–2 pierwszych trafień /72, 2–14 wystąpień potwierdzonych nowych styków w liderach i 9–21 korzeni oracle top3. Przewaga w pokryciu, nie formalna niezależna walidacja.
Zamrożono 12 losowych anonimowych plansz po maks. trzy warianty, z możliwością odmowy. Klucz nie jest w pakiecie dla agenta. 
**Decyzja:** bez promocji. Wzrost pojedynczy odzyskuje pokrycie, ale eksplozja liczby kandydatów (20 razy względem czwórek) wymaga oceny semantycznej i różnorodności nowego styku. S10af: niezależny ślepy agent na 12 planszach; dodatkowo zestawić oracle dostępności nowego styku względem jego rangi i badać różnicowanie top3 również po nowym styku. Zachować archiwum top12 i czwórki; S10d bez zmian.
Powtórzenie z repo: python grow_s10ae.py generate . ../y ../aa ../ac ../ae; python grow_s10ae.py assess . ../y ../aa ../ac ../ae; python blind_audit_s10ae.py . ../y ../ad ../ae. 519/519 testów, 5 nowych.
