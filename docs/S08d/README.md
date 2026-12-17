# S08d • Czy obie strony potwierdzają sąsiedztwo?

17 grudnia 2026 · v0.9.3 · [Plan główny](protocol.md) · [Dodatkowa próba](extra_plan.md)

**Decyzja.** Nie zastępujemy S08c nowym filtrem. Ścisłe potwierdzenie obu stron usunęło dwa znane obce styki D2, lecz w każdym wariancie głównej próby utraciło większość dodatkowych trafień. Pojedynczy głos zachował dużo więcej trafień, lecz w D3 wystarczył jeden czarny piksel, by błędnie połączyć kartki. Ręczna weryfikacja pozostaje konieczna.

## Co sprawdziliśmy

[Metoda](../../faces_s08d.py) porównuje skrajne linie nadruku osobno dla obu zdjęć fragmentu. Głos oznacza, że dwa brzegi wybrały się wzajemnie jako jedyny najlepszy wynik w puli. Dwa białe brzegi nie głosują. Odbicie drugiej strony odwraca kierunek poziomy. Oba obrazy brały udział w S08c, więc osobna ocena nie stanowi niezależnej próby statystycznej.

Zachowujemy całe pierwotne części S08. Dzielimy tylko zaakceptowane rozszerzenia S08c. W każdym pozostawionym rozszerzeniu musi wystąpić część bazowa z przynajmniej czterema ścinkami. Liczymy także styki narzucone przez geometrię. Nie każdy z nich musi otrzymać głos, jeżeli prowadzi do niego inna droga. Warianty:

- **both** wymaga, by części łączyły się przez styki z dwoma głosami.
- **paths** sprawdza spójność na obu stronach osobno. Po podziale ponownie sprawdza każdą część.
- **blank** dopuszcza jeden głos, gdy na odwrocie oba przylegające brzegi są białe.
- **either** w próbie dodatkowej dopuszcza jeden głos niezależnie od wyniku drugiej strony.

## Próba główna

DeepRec D2 i D3 z [S08](../S08/README.md). Cyfrowa siatka 11 × 19, po 21 brakujących ścinków. Dwie wielkości puli korzystają z tych samych ubytków. Sprawdzono 252 rekordy S08 i S08c w 126 znanych mieszankach. Dodatkowo 210 mieszanek z nowymi ubytkami. Każda liczba w kolumnach metod oznacza poprawne styki **ponad S08**. Procent w kolumnie głównej odnosi się do dodatkowych trafień S08c.

| Losowania | Dane | Kartek | S08c | both | paths | blank |
|---|---|---:|---:|---:|---:|---:|
| 1–3 | D2 | 2 | 1146 | 393 (34,3%) | 518 | 394 |
| 1–3 | D2 | 5 | 1081 | 321 (29,7%) | 366 | 321 |
| 1–3 | D3 | 2 | 1786 | 316 (17,7%) | 473 | 1219 |
| 1–3 | D3 | 5 | 1634 | 268 (16,4%) | 398 | 1033 |
| 4–8 | D2 | 2 | 1876 | 617 (32,9%) | 794 | 617 |
| 4–8 | D2 | 5 | 1935 | 591 (30,5%) | 698 | 591 |
| 4–8 | D3 | 2 | 2772 | 523 (18,9%) | 750 | 1941 |
| 4–8 | D3 | 5 | 2560 | 430 (16,8%) | 613 | 1543 |

W losowaniach 4–8 S08c na D2 dodał po osiem błędów wewnątrz kartek w obu pulach. To te same zdarzenia w dwóch układach. Wszystkie trzy filtry je usunęły. Pozostało po sześć pomyłek S08 w D2 i po dwie w D3. W tej serii S08c nie utworzył obcych styków, więc nie da się z niej ocenić ich redukcji. Na D3 w puli dwóch kartek 1396 z 2772 nowych poprawnych styków miało całkowicie białą linię po obu stronach szczeliny na co najmniej jednym obrazie. Na D2 tylko 4 z 1876. Kryterium bieli jest ścisłe i zależy od tła skanu.

[Zestawienie](summary.csv) · [Pomiary](trials.csv) · [Sygnały](signals.csv) · [Błędy rozszerzeń](errors.csv)

### Przykład D2 z S08c

Dwa obce styki uzyskały na jednym obrazie 96,84% i 96,08% podobieństwa, na drugim 0%. Żadna ze stron nie przyznała im głosu. Z grupy 25 fragmentów wariant both pozostawił razem 22, a paths zachował wszystkie 23 właściwe. W całej mieszance eksport both zachował piksele 1396 stron ścinków na 24 obrazach oraz 532 przezroczyste pola. [Kontrola](case.json)

## Próba dodatkowa po wyniku głównym

105 nowych mieszanek. D2, losowania 9–13. D3, losowania 9–10. Siedem dodatkowych powtórzeń D2 z losowania 1 w CSV służy wyłącznie kontroli znanego przykładu. Poniżej podano odrębnie liczbę błędnych styków pojawiających się ponad S08 i wszystkie obce styki, także odziedziczone.

| Dane / kartek | Trafienia either / zysk S08c | Utracone | Błędy dodane S08c → either | Obce styki S08 → either |
|---|---:|---:|---:|---:|
| D2 / 2 | 2047 / 2086 | 39 | 3 → 0 | 0 → 0 |
| D2 / 5 | 1749 / 1852 | 103 | 3 → 0 | 3 → 3 |
| D3 / 2 | 1147 / 1159 | 12 | 7 → 7 | 0 → 2 |
| D3 / 5 | 1033 / 1033 | 0 | 5 → 5 | 0 → 0 |

W D3 w losowaniu 10 (skany 97–100) w grupie siedmiu ścinków dwa były obce. Jeden styk uzyskał pełną zgodność na podstawie pojedynczego czarnego piksela na każdym brzegu długości 90 pikseli. Obie linie na odwrocie były białe. Drugi błędny styk znalazł się w układzie mimo braku głosów. W D2 w losowaniu 11 (skany 11–20) trzy obce styki znajdowały się już w 13-elementowej grupie S08. Żaden nie otrzymał głosu na żadnej ze stron. Wariant both również ich nie usunął.

[Próba dodatkowa](extra_summary.csv) · [Wiersze](extra.csv) · [Błędy](extra_errors.csv) · [Dwie mieszane grupy](conflicts.json)

## Odtworzenie

Z katalogu repozytorium po zainstalowaniu requirements.txt, z [archiwum](../S01c/README.md) w katalogu nadrzędnym i nowym katalogiem export8d:

```bash
set -e
export OPENBLAS_NUM_THREADS=1
python -m unittest discover
python run_s08d.py ../datasets.zip ../rep8d
python extra_s08d.py ../datasets.zip ../rep8d
python conflicts_s08d.py ../datasets.zip > ../rep8d/conflicts.json
python verify_s08d.py ../datasets.zip ../export8d > ../rep8d/case.json
for f in ../rep8d/*; do cmp "$f" "docs/S08d/${f##*/}"; done
```

Eksport eksperymentalny both uruchamia się przez `python export_s08d.py paired.npy nowy_folder`. Dane uint8 (n,2,h,w), pion znany, co najmniej dwie pary zdjęć o wymiarach co najmniej 4 × 4 px. W audit.json dla każdego nowego styku podano pary [głos, podobieństwo] oraz informację, czy styk pozostał. Wartości głosu 1, 0 i −1 oznaczają odpowiednio potwierdzenie, obustronną biel i brak potwierdzenia. Identyfikatory odnoszą się do spłaszczonego wejścia. Lista parts obejmuje też niewyeksportowane grupy mniejsze niż cztery elementy.

**Zakres i kolejny krok.** Nie zmieniamy pikseli ani nie uzupełniamy luk. S08e powinien ocenić również styki wewnątrz S08, biorąc pod uwagę ilość nadruku i porównując liczbę trafnie wskazanych błędnych grup przy tej samej liczbie grup do ręcznego sprawdzenia. S09 nadal wymaga niezależnie opisanych fizycznych ścinków.
