# S09t · Wspólny kosz: gdzie ginie prawidłowy fragment?
18.12.2026 · v0.10.24 · [protokół](protocol.md) · [miary](metrics.csv) · [decyzje](decisions.csv) · [dostępność](availability.csv).

8 korzeni z S09s, po 15 anonimowych kandydatów we wspólnym koszu, cztery kompletne, cztery z jednym brakującym fragmentem (braki na pozycji 2: jeden, 3: trzy; nie testowano braku pozycji 1). Wspólny pierwszy krok, 12 rozwinięć w kroku 2 i 3: jedna gałąź po 12, trzy gałęzie po 4. Koszt 39 ocenianych propozycji na korzeń. Po zakończeniu wiązki 3: cofanie do trzech rezerwowych prefiksów kroku 2 vs dalsze przeszukiwanie 3 aktywnych prefiksów (po 12 nowych propozycji + 3 ponowne oceny, 54 propozycje łącznie). 56 ślepych paneli Terra. Identyczny budżet liczby propozycji w porównaniach, nie pomiar czasu ani kosztu tokenów. Wszystkie fragmenty z wcześniejszych źródeł, równe prostokąty, znany kierunek i kotwica.

| Metoda | Pełne top1 /4 | Pełne top3 /4 | Poprawne akceptacje /4 | Błędne akceptacje na brakujących /4 |
|---|---:|---:|---:|---:|
| Wiązka 1 | 2 | 2* | 2 | 1 |
| Wiązka 3 | 1 | 1 | 1 | 0 |
| Wiązka 3 + cofanie do rezerwy | 1 | 1 | 1 | 1 |
| Wiązka 3 + poszerzenie aktywnych | 3 | 3 | 3 | 1 |

* Ranking jest diagnostyczny, wiązka 1 faktycznie przechowuje tylko pierwszy. Odmowy na brakujących odpowiednio 3, 4, 3, 3. Cofanie miało dodatkowo jedno błędne zatwierdzenie na kompletnym koszu. Brak przypisania odpowiedzi do konkretnych luk, odmowa oznacza brak podstaw do przyjęcia, nie zawsze rozpoznanie braku. 

**Retencja na czterech kompletnych:** po pierwszym kroku 2/4 dla 1, 4/4 dla 3; po drugim 2/4 vs 3/4; po trzecim 2/4 vs 1/4. W grupie kompletnej wszystkie prawidłowe układy, które dotarły do oceny Terra po pierwszym kroku, zajęły pierwsze miejsce (g2 2/2, b2 3/3, g3 2/2, b3 1/1, rescue 1/1, control 3/3). W pierwszym kroku poprawny prefiks był dostępny 4/4, top1 2/4, top3 4/4. Nie oznacza to skuteczności samej semantyki: pełny obraz zawiera również cechy wizualne i materiał znany z poprzednich prób.

**Główne ograniczenie: filtr wstępny.** Dla korzeni 1 i 5 prawidłowy prefiks drugiego kroku był na pozycji 1, lecz jego następny fragment na pozycji 5 rankingu kreski. Limit czterech rozwinięć na gałąź go odrzucił. Poszerzenie do kolejnych czterech przywróciło oba i Terra wybrała prawidłowe pełne układy. Dla korzenia 4 prawidłowy prefiks był trzeci w kroku 1, jego następny fragment dopiero siódmy w rankingu kresek; nie został w ogóle oceniony w kroku 2, więc archiwum odrzuconych prefiksów z kroku 2 nie mogło go odzyskać. Cofanie sprawdzono tylko o jeden krok do trzech rezerwowych prefiksów, nie pełne permutowanie.
 
**Decyzja:** nie promujemy wiązki top3 z równym, sztywnym podziałem budżetu; w tym pilotażu gorsza niż top1. Nie odrzucamy samego mechanizmu wielu hipotez. Dalsza selekcja aktywnych gałęzi dała 3/4 vs 1/4 dla cofania przy identycznym dodatkowym budżecie, ale próba jest bardzo mała, a wynik 3/4 nie obejmuje braków. Porównanie nie jest z S09i, tylko wewnątrz nowego mechanizmu. Nie ma materiału fizycznego ani niezależnego testu.

**S09u:** adaptacyjny rozdział budżetu zamiast sztywnego 4+4+4. Porównać 12 propozycji na krok: 4+4+4 vs 6+4+2 vs 8+3+1 oraz globalny ranking z zabezpieczeniem min. jednego rozwinięcia na gałąź; zmierzyć retencję generatora przed Terra osobno od trafności oceny. Test na nowych korzeniach i większych koszach, w tym brakach na wszystkich pozycjach; rozważyć odzyskiwanie odrzuconych jeszcze przed sędzią. S10 fizyczna nadal priorytetem.

Audyt dryfu: zakres zachowany, wyłącznie oryginalne piksele. Dwa nowe testy, regresja 360 poprawnych, 3 błędy importu bez PyTorch.

## Reprodukcja
```sh
sha256sum -c docs/S09t/pre.sha256
python basket_s09t.py generate tmp09t --previous /ścieżka/do/S09s/pomiary
python basket_s09t.py prepare tmp09t --arm start
# Po wygenerowaniu każdego panelu: skopiować zamrożone judgments z pakietu.
# Kolejność: start, g2, b2, g3, b3, rescue, control.
python basket_s09t.py eval tmp09t --docs docs/S09t
python audit_s09t.py tmp09t docs/S09t
python -m unittest test_s09t
```
