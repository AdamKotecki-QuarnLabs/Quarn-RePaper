# S09m · Cofanie oraz rozwijanie wzdłuż wierszy
18.12.2026 · v0.10.17 · [protokół](protocol.md) · [miary](metrics.csv) · [korzenie](seeds.csv).

Zachowujemy S09i i historyczne S09l. S09m to eksperyment na tym samym materiale DARPA, bez ponownego odpytywania Terra. Wszystkie 189 korzeni osiągnęło pięć ścinków w każdym z siedmiu ramion; B odtworzył dokładnie wszystkie historie S09l top3. Pula 5 lub 10 oznacza liczbę wybranych sąsiadów na źródło przed dodaniem relacji odwrotnych i obrotów. Warianty H oraz R mają zerowy dostęp do klucza przy wyszukiwaniu. Zamrożono siedem pełnych zapisów przed oceną.

| Ramię | Wystąpienia znanych styków top1 | Różne top1 | Różne top3 | Poziome X | Pionowe Y | Bez X | Ocenione stany |
|---|---:|---:|---:|---:|---:|---:|---:|
| B top3 | 46 | 10 | 11 | 189 | 568 | 47 | 20511 |
| W top6 | 53 | 10 | 11 | 190 | 568 | 46 | 38209 |
| H wiersze | 59 | 9 | 12 | 327 | 434 | 7 | 20955 |
| R naprawa | 49 | 9 | 11 | 194 | 563 | 44 | 120132 |
| RH naprawa+wiersze | 67 | 8 | 11 | 342 | 420 | 6 | 121599 |
| P pula10 | 46 | 10 | 11 | 189 | 568 | 47 | 40606 |
| PRH | 67 | 8 | 11 | 342 | 420 | 6 | 236473 |

W osiąga 13 różnych znanych styków w całej szóstce. H to najlepsza liczba różnych styków w top3 (12) i niski koszt: 2,2% więcej ocen niż B. RH zwiększa wystąpienia o 45,7%, ale redukuje różnorodność 10→8 w top1. Najczęściej powtarzany styk 73–157 występuje 16 razy względem 3 w B. R rozpatruje 5103 ruchy naprawy, z czego 63 ślady ruchów prowadzą do nowego wybranego stanu dla 46 korzeni; RH odpowiednio 54 i 38. Ślady nie są unikatowymi układami. P oraz PRH nie zmieniają wyniku końcowego w tych miarach, koszt rośnie. W jest kontrolą przybliżoną (38 tys. ocen), nie zrównuje kosztu z RH (122 tys.; 28 tys. różnych stanów sumowanych po korzeniach); nie izolujemy czystej przewagi naprawy przy równym budżecie.

# Decyzja
Żadnej zmiany wariantu produkcyjnego. H jest kandydatem do następnego pilotażu z Terra ze względu na dostęp do dłuższych ciągów znaków oraz różnorodność top3 przy niższym koszcie. Zachować B oraz W jako kontrole. W S09n zamrozić nowe korzenie, tworzyć układy 5–10 fragmentów z poziomym rozwojem, ślepo oceniać najwyżej 6 możliwych układów, zachowywać top3, uwzględnić zamienianie ścinków i abstencję. Porównać H z H+Terra oraz RH i RH+Terra przy tej samej puli wejściowej i budżecie. Sprawdzić również różnorodność grafów, koszt ocen modelu. Najpierw pozyskać pełny niezależny klucz fizycznego cięcia 2D; w S09m go nie pozyskano.

66 znanych styków DARPA to tylko niepełny przybliżony klucz wtórnej ilustracji. Nie liczymy precyzji, nie ustanawiamy poprawności nieznanych styków. Styki powtarzają się między korzeniami. H to premia za kierunek, nie model semantyczny. To pomiar mechanizmu wyszukiwania, nie nowej skuteczności Terra. Audyt zakresu: bez generowania tekstu/pikseli, automatycznego zatwierdzania ani zmiany celu.

## Reprodukcja
```sh
sha256sum -c docs/S09m/pre.sha256
mkdir -p tmp09m
for a in B W H R RH P PRH; do python beam_s09m.py workL2 tmp09m "$a"; done
# Zachowane JSON zawierają również zmienny pomiar sekund; porównywać pola bez seconds.
# Do ewaluacji oryginalnego pomiaru wypakować zamrożone JSON z pakietu pomiarów.
(cd tmp09m; sha256sum -c ../docs/S09m/frozen.sha256)
python eval_s09m.py workL2 tmp09m
python -m unittest test_s09m
```
Regresja: pięć nowych testów; 338 poprawnych testów łącznie, trzy moduły niezaimportowane bez PyTorch.
Powtórne uruchomienie siedmiu ramion odtworzyło wszystkie historie, ruchy i liczniki dokładnie (bez czasu wykonania).
