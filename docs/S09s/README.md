# S09s · Iteracyjna wiązka top3, trzy styki
18.12.2026 · v0.10.23 · [protokół](protocol.md) · [korekta notacji](amendment.md) · [miary](metrics.csv) · [decyzje](decisions.csv).

Osiem korzeni, po dwa na czterech znanych obrazach z S09r. Cztery równe kawałki w wierszu, trzy styki, co najmniej jeden przez atrament i jeden w przerwie. Pięć opcji na etap, cztery negatywy dobrane podobieństwem lokalnym przy tworzeniu benchmarku. Trzy konkurencyjne układy rozwijane w kolejnym kroku do 15, oceniane i redukowane znów do trzech. Prawdziwy fragment zawsze obecny w puli kroku, ale prawdziwy prefiks po odrzuceniu nie może wrócić. Identyczny budżet 280 proponowanych układów na ramię (40 + 120 + 120); dwa ślepe ramiona Terra po 24 panele, nie 280 osobnych wywołań. Geometria to prosta suma niezgodności atramentu przy stykach, nie S09i.

| Ramię | Top3 po 1 | Top3 po 2 | Top3 po 3 | Top1 po 3 | Prawidłowe styki top1 po 3 |
|---|---:|---:|---:|---:|---:|
| Prosta miara kresek | 6/8 | 3/8 | 3/8 | 0/8 | 8/24 |
| Terra pełny kontekst | 8/8 | 8/8 | 8/8 | 8/8 | 24/24 |
| Terra sam OCR | 6/8 | 4/8 | 4/8 | 3/8 | 12/24 |

Pełne top1 po krokach 6/8, 8/8, 8/8; korzenie 4 i 6 miały błędną pierwszą hipotezę po pierwszym kroku, lecz prawdziwy prefiks pozostał w top3 i po drugim wyszedł na pierwsze miejsce. Gdyby zachować tylko pierwszą z tych konkretnych list, obu prawidłowych prefiksów nie można byłoby odzyskać w tym wyszukiwaniu bez cofania. Nie jest to osobny eksperyment dla wiązki 1. Na końcu pełny model zaakceptował 6 poprawnych, 0 błędnych i 2 odmowy; OCR 1 poprawny, 1 błędny, 6 odmów. Ramię kresek nie ma skalibrowanej decyzji akceptacji. Liczba prawidłowych fragmentów poza kotwicą w top1 na końcu: kreska 10/24, pełne 24/24, OCR 14/24 (różni się od liczby poprawnych sąsiedztw). 
 
**Decyzja:** pierwszy kontrolowany test wielokrokowy wykazuje sens oceniania całych konkurencyjnych układów, nie tylko lokalnego styku. W tym pilotażu pełny obraz daje 8/8 kompletnych czteroelementowych łańcuchów, podczas gdy OCR 3/8, prosta miara kresek 0/8. Zachowujemy S09i jako champion: próbka mała, te same źródła z wcześniejszego sprintu, ryzyko zapamiętania znanych tekstów, prostokątne cięcie, uporządkowane pule etapowe z prawdziwym fragmentem. Nie testuje pełnego kosza, stron wielowierszowych, brakujących fragmentów, cofania, obrotów, fizycznych deformacji; nie jest bezpośrednim porównaniem z S09i. Nie generowano znaków ani treści. 
 
**S09t:** usunąć etapowe pule. Wspólny kosz przetasowanych fragmentów, co najmniej 12 na korzeń (wielowierszowe negatywy), bez wskazywania pozycji; ranking z budżetem maks. 15 ocenianych rozwinięć na krok i porównanie wiązki 1/3 przy wyrównanym budżecie, z/bez cofania i z brakującym fragmentem. Mierzyć odzysk całego łańcucha, fałszywą akceptację, koszty, retencję przed i po cofnięciu. Niezależny fizyczny S10 nadal priorytetem.

Audyt dryfu: zakres zachowany; OCR tylko jako kontrola diagnostyczna. 3 nowe testy, regresja 358 poprawnych, 3 błędy importu bez PyTorch.

## Reprodukcja
```sh
sha256sum -c docs/S09s/pre.sha256
python beam_s09s.py generate tmp09s --pack /ścieżka/RePaper_S01c_paski.zip --extra /ścieżka/do/2col_i_eurotext
(cd tmp09s; sha256sum -c ../docs/S09s/pieces.sha256)
# Każdy etap: prepare, wczytać zamrożone oceny Terra z pakietu, następnie weryfikacja.
for s in 1 2 3; do
 python beam_s09s.py prepare tmp09s --step "$s"
 # skopiować full i ocr judgments etapu s z pakietu
 (cd tmp09s; sha256sum -c ../docs/S09s/step"$s".sha256)
done
python eval_s09s.py tmp09s docs/S09s
python -m unittest test_s09s
```
