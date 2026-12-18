# S09p · Pismo a geometria i liniatura
18.12.2026 · v0.10.20 · [protokół](protocol.md) · [miary](metrics.csv) · [decyzje](decisions.csv) · [korzenie](roots.csv).

Wyszukiwanie bez klucza: 167 korzeni, 11022 par układów 7 ścinków, 6839 o identycznych liczbach X/Y, 2723 o pojedynczej różnicy X per opcja, 1157 z ciemnym nadrukiem po obu stronach obu odmiennych styków, 729 spełniających tolerancję fazy. 141 korzeni z co najmniej jedną kwalifikującą się parą; wylosowano 16. W 7 z 16 par wyżej sklasyfikowaną opcją jest pierwsza z 12; w pozostałych porównujemy dwie dalsze hipotezy. Nie mierzymy poprawy całego top1 generatora.

Dwa ramiona: pełny skan F, syntetyczny kontrolny M (dokładna maska i położenie, jednolity kolor, liniatura okresowa ze zmierzonej fazy 123 px). Usunięcie nie tylko pisma, lecz także faktury, koloru i lokalnych deformacji; nie jest to selektywna ablacja znaczenia. Oba obrazy pełne w obu orientacjach z detalami. Dwa ślepe wywołania GPT-6.1 Terra, te same pary, decyzja A/B/T. 16 głównych + 4 identyczne + 4 zamienione na ramię. Remis pozostawia wyżej sklasyfikowaną z dwóch opcji.

| Metoda | Wystąpienia znanych styków | Różne znane styki | Rozstrzygnięcia dwóch informatywnych korzeni |
|---|---:|---:|---:|
| Wyższa ranga (X identyczne) | 11 | 7 | 1/2 |
| Mniejszy błąd fazy linii | 12 | 8 | 2/2 |
| Zamrożony wybór losowy | 12 | 8 | 2/2 |
| F — pełny obraz | 12 | 9 | 2/2 |
| M — bez pisma | 11 | 8 | 1/2 |

Górna granica wystąpień w dwóch opcjach to 12, łącznie 9 różnych znanych styków w puli. Oczekiwanie wyboru 50/50 = 11 wystąpień (wylosowano 12). F rozstrzygnął 16/16, 13 uzasadnień kreską i 3 liniaturą; M rozstrzygnął 12/16, 6 liniaturą, 6 obrysem, 4 remisy. Oba 4/4 poprawne remisy na identycznych, 4/4 spójne po zmianie etykiet. 9/16 różnic decyzji F/M (w tym 4 remisy M); po zastosowaniu reguły remisu inne wybrane układy 8/16. W korzeniu 141 F odzyskuje jeden dodatkowy znany styk, także odzyskany przez fazę i losowanie; korzeń 99 wszystkie warianty zachowują lepszą opcję. Dla korzenia 31 F wybiera inną parę znanych styków przy tej samej ich liczbie, co zwiększa różnorodność. Brak uzasadnień całym słowem (0/16). Niepełny klucz 66 styków, nie mierzymy precyzji. Korzenie mogą powtarzać pary. Dwa informatywne korzenie nie dają rozstrzygającej mocy; osobne wywołania modelu są potencjalnym czynnikiem zakłócającym.

**Decyzja:** bez promocji. S09q powinien zapewnić pełny klucz na cyfrowo pociętych rzeczywistych skanach, w oddzielnym materiale, z parami równymi pod względem geometrii i lokalnej ciągłości kreski, ale różniącymi się kontekstem tekstowym. Zamrozić kontrole: tylko obrys/liniatura, lokalne kreski, pełny tekst z kontekstem; dobrać przypadki bez użycia wyniku sędziego, zweryfikować negatywy i znane pozytywy, badać zarówno trafność A/B, jak i odmowy. Cyfrowa walidacja nie zastąpi fizycznego S10. Pełnego fizycznego zbioru w S09p nie pozyskano. Pilotaż na DARPA uznajemy za diagnostykę, nie dowód.

Audyt dryfu: zakres zachowany, nie generujemy liter. Syntetyczna kontrola M wyłącznie do pomiaru, nie do wynikowej rekonstrukcji.

## Reprodukcja
```sh
sha256sum -c docs/S09p/pre.sha256
mkdir -p tmp09p/full tmp09p/masked
python matched_s09p.py workL2 tmp09p
(cd tmp09p; sha256sum -c ../docs/S09p/panels.sha256)
# Wczytać full_judgments.json i masked_judgments.json z pakietu.
(cd tmp09p; sha256sum -c ../docs/S09p/frozen.sha256)
python eval_s09p.py workL2 tmp09p
python -m unittest test_s09p
```
4 nowe testy, 350 poprawnych w regresji; trzy moduły niezaimportowane bez PyTorch.
Powtórne wygenerowanie paneli odtworzyło wszystkie zamrożone pliki i obrazy zgodnie z SHA-256.
