# S09w · Terra w pętli na nowych koszach
18.12.2026 · v0.10.27 · [protokół](protocol.md) · [miary](metrics.csv) · [decyzje](decisions.csv) · [analiza kontrfaktyczna](counterfactual.csv).
24 kosze S09v, osiem renderowanych tekstów, po 20 anonimowych elementów, 12 pełnych koszy i 12 z brakiem. Dwa ramiona (kreska i szersze okno), 12 propozycji na krok, 36 na kosz i 864 na ramię. 144 ślepe panele Terra (6 instancji, każda 8 koszy i trzy kolejne kroki), 1728 zaprezentowanych układów. Koszt liczby propozycji identyczny z S09v, nie czas lub koszt modelu.
| Wariant | Top3 krok 1 /12 | Top3 krok 2 /12 | Top3 krok 3 /12 | Top1 krok 3 /12 | Poprawna akceptacja /12 | Fałszywa akceptacja na brakach /12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Matematyczny, kreska (S09v) | 9 | 4 | 2 | 1 | — | — |
| Matematyczny, okno (S09v) | 9 | 3 | 2 | 1 | — | — |
| Terra, kreska | 12 | 7 | 4 | 4 | 4 | 0 |
| Terra, okno | 12 | 8 | 4 | 4 | 3 | 0 |
Na wszystkich dostępnych prefiksach w obu ramionach Terra utrzymała w top3 każdy prawidłowy układ, który jej pokazano: kreska 19/19, 9/9, 4/4; okno 19/19, 10/10, 4/4. Końcowe trafienia: kreska 2,15,16,23; okno 2,3,15,23. Wspólnych trzy, suma różnych pięć; poprawna końcowa akceptacja 4 i 3 (okno odmówiło na korzeniu 23 mimo poprawnej top1). Oba matematyczne ramiona zachowały w top3 3 i 15, top1 15.
Na niekompletnych koszach końcowa odmowa 12/12 w obu ramionach; nie dowodzi odporności na wszystkie braki. Na pierwszym kroku przy nieobecnym prawdziwym prefiksie 2/4 błędne akceptacje w każdym ramieniu, na drugim 2/8, na trzecim 0/12. Wcześniejsza akceptacja nie zatrzymuje wiązki.
## Gdzie gubimy prawidłową gałąź?
Na pełnych koszach po udanym wcześniejszym kroku mieliśmy 19 (kreska) i 20 (okno) okazji do rozwinięcia poprawnego rodzica na kroku 2/3. Poprawną opcję zaoferowano 11/19 i 12/20 (23/39 razem). W 37/39 poprawny rodzic był pierwszy w rankingu Terra, lecz 7 z 16 nieudanych rozwinięć miało tylko jedno miejsce przydzielone poprawnemu rodzicowi. Dynamiczna alokacja z silnym wpływem lokalnej kreski nadmiernie osłabia już dobrze ocenioną hipotezę.
Analiza retrospektywna na identycznych, zamrożonych rodzicach (nie pełna pętla): przydział 4+4+4 zaoferowałby 24/39, 6+4+2 i 6+3+3 po 27/39, 8+3+1 29/39 wobec dynamicznych 23/39. To diagnostyka po fakcie, nie dowód, że sztywny przydział poprawi końcową rekonstrukcję. Niektóre prawdziwe następne ścinki miały lokalną rangę >10, zatem sam przydział nie wystarczy.
## Decyzja
Bez promocji S09i. Wynik pokazuje korzyść z oceny całego obrazu przez Terra na tej samej próbie i budżecie propozycji; nie izoluje semantyki od jakości wzrokowej, nie dotyczy fizycznej rekonstrukcji ani populacji dokumentów. S09x: zamrozić eksperyment z 8+3+1 oraz chronionym dynamicznym budżetem (minimum 6 dla top1, minimum 1 dla pozostałych), porównać na nowych sparowanych koszach z oryginalnym dynamicznym; kontrola braków i różnorodności oraz analiza lokalnych rang. S10 fizyczna nadal priorytetem.
Audyt dryfu: zakres zachowany, wyłącznie piksele źródłowe. Dwa nowe testy, regresja 367 poprawnych, 3 błędy importu bez PyTorch. 125 artefaktów identycznych po odtworzeniu z zamrożonymi ocenami.
## Reprodukcja
```sh
# Rozpakuj pomiary; tmp09v zawiera obrazy, mapy i klucz, tmp09w zamrożone oceny.
python judge_s09w.py prepare --arm edge --step 2
python judge_s09w.py prepare --arm wide --step 2
python judge_s09w.py prepare --arm edge --step 3
python judge_s09w.py prepare --arm wide --step 3
python judge_s09w.py eval
python -m unittest test_s09w
```
