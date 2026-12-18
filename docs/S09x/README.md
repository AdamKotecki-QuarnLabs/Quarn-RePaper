# S09x · Ochrona budżetu najlepszej hipotezy
18.12.2026 · v0.10.28 · [protokół](protocol.md) · [miary](metrics.csv) · [decyzje](decisions.csv).
18 nowych koszy z dwóch wcześniej nieużywanych tekstów ShredBench (news_041 i news_044), po 9 rozłącznych dwuwierszowych kotwic, 20 elementów na kosz. 9 pełnych, 9 z brakiem (po 3 na każdej pozycji). Znana orientacja i wyrównanie. Wspólny start wybrany tym samym rankingiem szerszego okna, potem trzy strategie, ta sama liczba 12 propozycji na krok, 36 na kosz i 648 na ramię. 126 unikalnych ślepych paneli Terra (18 + 3×36), 1512 zaprezentowanych układów. 6 instancji, dynamiczny oceniany przez te same dwie instancje co wspólny start, pozostałe przez cztery nowe; to potencjalnie zakłócający czynnik. 
| Wariant | Top3 krok 1 /9 | Top3 krok 2 /9 | Top3 krok 3 /9 | Top1 krok 3 /9 | Poprawna akceptacja /9 | Fałszywa akceptacja na brakach /9 |
|---|---:|---:|---:|---:|---:|---:|
| Dynamiczny | 8 | 7 | 4 | 4 | 4 | 0 |
| 8+3+1 | 8 | 7 | 6 | 6 | 6 | 2 |
| Chroniony min 6/1/1 | 8 | 7 | 4 | 4 | 4 | 0 |

Wspólny start na dostępnych prawdziwych prefiksach: 14/15 zaoferowano, 13/14 zatrzymano i sklasyfikowano top1, na kompletnych utrata korzenia 2 mimo obecności opcji. Na dalszych krokach Terra zachowała i umieściła na top1 wszystkie pokazane prawidłowe układy: dynamiczny 8/8, 4/4; silny 9/9, 6/6; chroniony 9/9, 4/4. 
Końcowe trafienia dynamicznego i chronionego: 12,15,17,18. 8+3+1 zachował wszystkie cztery oraz 6 i 9. Dwa nowe trafienia, zero utraconych; mała próba nie daje rozstrzygnięcia statystycznego. Końcowa poprawność akceptacji: 4/4, 6/8, 4/4; na niepełnych odmowy 9/9, 7/9, 9/9. Błędne akceptacje 8+3+1: kosze 5 (brak drugiego) i 14 (brak pierwszego). Na wcześniejszych krokach akceptacje błędne wystąpiły także w obu dynamicznych strategiach; brak przedwczesnego zatrzymania. 
## Analiza przydziału
Przy zachowanym poprawnym rodzicu na pełnych koszach na krokach 2 i 3: 15 okazji na ramię i za każdym razem prawdziwy rodzic był top1. Oferowane prawidłowe rozwinięcia 11/15, 13/15, 11/15. Na korzeniach 6 i 9 po drugim kroku właściwi następcy byli na lokalnej pozycji 7; dynamiczny przydzielił 4 i 5, chroniony 6 i 6, silny po 8. Dwa przypadki, których nie odzyskał żaden wariant przy zachowanym dobrym rodzicu: korzeń 7 na kroku 2 lokalna ranga 10; korzeń 3 na kroku 3 ranga 11. Średnia liczba różnych rodziców zachowanych w top3 (wszystkie kosze, po kroku 2/3): dynamiczny 1,22/1,17, silny 1,06/1,06, chroniony 1,17/1,17. 
## Decyzja
Silny przydział jest lepszym kandydatem do generatora, lecz nie do automatycznej akceptacji: wzrost odzysku z 4/9 do 6/9 kosztem dwóch błędnych zatwierdzeń w niepełnych. Nie promujemy S09i. S09y: osobny ślepy audyt pełnych propozycji (niezależny od sędziego rankingu), weryfikacja każdego styku i dwóch konkurencyjnych alternatyw / NONE; ocena poprawnych akceptacji i błędnych przy brakach, bez strojenia progu po kluczu. Niezależny przyszły test na nowym materiale, w szczególności S10 fizyczna, pozostaje warunkiem promocji. Nie przypisujemy efektu wyłącznie semantyce; dwa teksty i różni sędziowie mogą zakłócać porównanie. 
Audyt dryfu: zakres zachowany, wyłącznie piksele renderów, żadnej generowanej treści. Dwa nowe testy, regresja 369 poprawnych, 3 błędy importu bez PyTorch. 537 artefaktów identycznych po odtworzeniu z zamrożonymi ocenami.
## Reprodukcja
```sh
python judge_s09x.py generate --pack /ścieżka/ShredBench_41bca03.zip
python judge_s09x.py prepare --step 1
# skopiować zamrożone oceny start_1, start_2 i dalsze z pomiarów.
for s in 2 3; do for a in dynamic strong protected; do python judge_s09x.py prepare --arm "$a" --step "$s"; done; done
python judge_s09x.py eval
python -m unittest test_s09x
```
Wejście SHA256 1bbf2608b057a9621c98d709a1d71cfb553f1bc2d84d2a9404e298885b783ff7.
