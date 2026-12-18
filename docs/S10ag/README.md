# S10ag · sam styk kontra kontekst pięciu
18.12.2026 · v0.10.61 · [protokół](protocol.md) · [podsumowanie](summary.json) · [audyt](audit.json).
12 losowych korzeni z 161 kwalifikowanych, wykluczono 12 korzeni z S10ae blind (nie jest to gwarancja braku udziału ścinków w innych wcześniejszych pilotach). Ramię new S10af, 3 alternatywy różnego fizycznego nowego styku, niezależne permutacje liter, 12/12 par plansz o identycznych wymiarach i skali. Dwa świeże agenty bez historii i klucza widziały po 12 plansz, wybory zamrożono przed audytem.
| Metryka | Geometria | Sam styk | Pięć ścinków |
|---|---:|---:|---:|
| Wybrane |12|9|9|
| Odmowy |0|3|3|
| Potwierdzone nowe styki |2|2|2|
| Unikatowe fizyczne pary |—|2|2|
2/12 przypadków mają choć jedną potwierdzoną opcję, oba liderem (05,06), oba agenty poprawnie wybrały lidera. Pozostałe 10/12 bez potwierdzenia którejkolwiek opcji. Zgodność wyboru 7/9, odmowy identyczne (03,07,11). Dwie rozbieżności (10,12) nierozstrzygalne kluczem. Żadnej dodatkowej ani utraconej potwierdzonej pary. Pewność sam styk 6 wysokich, 6 średnich; kontekst 5 wysokich, 4 średnie, 3 niskie (odmowy). Nie można rozdzielić efektu warunku od indywidualnej zmienności agentów; niepełna referencja, jeden dokument. Brak dowodu przewagi nie oznacza dowodu braku efektu.
**Decyzja:** bez promocji. S10ah: diagnostyczna próba wzbogacona o przypadki, gdzie top3 ma potwierdzony nowy styk, lecz lider nie jest potwierdzony; niezależnie losowana kontrola bez takiego potwierdzenia; ukryć rodzaj przypadku i permutować litery. Cel: sprawdzić zdolność odzyskania dostępnej alternatywy, nie estymować dokładności na naturalnej populacji. Klucz tylko u operatora do doboru i oceny, nie u agentów. Brak strojenia parametrów, S10d bez zmian. 530/530 testów (4 nowe).
Powtórzenie: python context_s10ag.py generate ../ae ../af ../ac ../ag; python context_s10ag.py audit . ../y ../ag.
