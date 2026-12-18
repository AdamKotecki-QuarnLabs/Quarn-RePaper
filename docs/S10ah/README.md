# S10ah · diagnostyka odzyskiwania alternatywy
18.12.2026 · v0.10.62 · [protokół](protocol.md) · [wynik](diagnostic.json) · [audyt](audit.json).
Zamrożone top3 new S10af, wykluczone 24 korzenie AE/AG. 22 kwalifikowane recovery, 10 preserve, 116 unknown; pominięto przypadek z wieloma potwierdzonymi opcjami. Wylosowano 6/3/3, dziewięć różnych potwierdzonych par fizycznych pomiędzy przypadkami (możliwe powtórzenie fragmentów z wcześniejszych sprintów). Dwaj agenci bez historii otrzymali wyłącznie po 12 obrazów i instrukcję, wybory zamrożono przed audytem.
| Metryka | Geometria | Sam styk | Pięć |
|---|---:|---:|---:|
| Odzysk /6 |0|4|2|
| Ochrona /3 |3|2|2|
| Potwierdzone pary /9 |3|6|4|
| Wybory /12 |12|10|9|
| Odmowy /12 |0|2|3|
Losowy jednolity wybór bez odmowy daje w oczekiwaniu 2/6 odzysków i 1/3 ochrony (łącznie 3/9). Nie jest to empiryczny rozkład ani test istotności. Obie metody odrzuciły potwierdzonego lidera w 04; nie przesądzamy poprawności wybranego innego styku, ale tracimy dowód. Sam styk dodatkowo odzyskał 08 i 09, których kontekst nie odzyskał; oba ramiona 07 i 11. Zgodność 7 wyborów (4 potwierdzone), w tym wspólna utrata 04; zgoda nie gwarantuje zachowania potwierdzeń. Unknown: oba wybrały 1/3, 2/3 odmów, brak dowodu błędności. Pewność 7/3/2 (wys./śr./niska) vs 5/4/3. Dobór wzbogacony kluczem, jeden dokument, jeden agent na warunek: wyniku 6/9 nie interpretować jako dokładności systemu, nie przypisywać różnicy wyłącznie kontekstowi. 
**Decyzja:** bez promocji. Lokalny agent jest obiecującym proposerem, ale nie może sam zatwierdzać podmian. S10ai: niezależny ślepy weryfikator porównuje pierwotnego lidera z propozycją agenta lokalnego na przypadkach zmiany; wybór obu alternatyw w losowej kolejności, możliwość odmowy, pozostawić lidera gdy brak potwierdzenia zmiany. Zmierzyć odzysk i utratę, bez dostrajania. Jest to test na tej samej próbie diagnostycznej, nie walidacja niezależna; osobno zaplanować fizyczne dane S10d. 534/534 testów (4 nowe).
Powtórzenie: python diagnostic_s10ah.py generate . ../y ../ae ../af ../ag ../ac ../ah; python diagnostic_s10ah.py audit . ../y ../ah.
