# S10aj · kontrola pikseli i perturbacji
18.12.2026 · v0.10.64 · [protokół](protocol.md) · [wynik](summary.json) · [diagnostyka](exploratory.json).
Odtworzono źródła S10ac/y z Biblioteki; zweryfikowano hash rectified_cv.npz i edges.json. Zamrożono 4248 hipotez na 354 korzeniach; 38 232 warianty (35 521 z dopuszczalnym pokryciem). Profil fizycznego obrysu, atramentu i liniatury, 9 przesunięć; nie zmieniono oryginalnego lagu i nie dostrajano wag. Predykcje zahashowano przed oceną.
| Ocena | Top1 /72 | Top3 /72 | Nominalny lepszy niż wszystkie odległe /36 |
|---|---:|---:|---:|
| Bazowa S10y |21|25|—|
| Liniatura |7|19|23|
| Atrament |1|7|34|
| Obrys |18|26|27|
| Średnia |12|25|34|
| Kontrast liniatury |1|5|25 (maks. lokalny)|
| Kontrast atramentu |2|11|34 (maks. lokalny)|
| Kontrast obrysu |15|25|27 (maks. lokalny)|
| Kontrast średniej |8|12|34 (maks. lokalny)|
Top12 34/72 oraz 36/78 kierunków bez zmian. Atrament dobrze różnicuje przesunięcie tego samego styku, ale sam słabo wybiera właściwą parę: 3414/4248 hipotez mają dodatni kontrast lokalny, 3505 dla średniej, 1552 obrys, 2681 liniatura. To nie są fałszywe akceptacje, ponieważ większość par nie jest rozstrzygnięta.
## Retrospektywny audyt AH
Po zamrożeniu przeanalizowano regułę przyjęcia propozycji tylko gdy nowa cecha wyższa od lidera (post hoc, nie walidacja). Geometria 3 potwierdzenia, agent 6 i utrata 1. Obrys: 6/7 podmian, odzysk 4, utrata 0, 7/9 potwierdzeń; średnia: 5/7, odzysk 4, utrata 0, 7/9. Odrzucono AH04 (obrys lider 0.751, alternatywa 0.524; średnia także chroni lidera). Pełny zestaw wszystkich ramion w exploratory.json. Nieznane pary nie są klasyfikowane jako złe ani dobre. Wynik oparty na jednym dokumencie i tej samej wcześniej analizowanej próbie; nie wybierać progu na AH04.
**Decyzja:** bez promocji. S10ak: zamrozić reguły obrys/średnia bez korekty i zweryfikować na innych fizycznych parach, wykluczyć pary potwierdzone w AH; z top12 wybrać warunki diagnostyczne oraz kontrole, ślepy lokalny proposer. Ujawnić ewentualny niedobór niezależnych par oraz zachować S10d. 544/544 testów (6 nowych).
Powtórzenie: python perturb_s10aj.py generate ../y ../ac ../aj; python perturb_s10aj.py assess . ../aj ../ah.
Retrospektywny audyt: python explore_s10aj.py ../aj ../ah.
