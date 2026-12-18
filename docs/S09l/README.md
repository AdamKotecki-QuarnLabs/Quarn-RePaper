# S09l · Iteracyjne hipotezy i Terra
18 grudnia 2026 · v0.10.16 · [protokół](protocol.md) · [wyniki](metrics.csv) · [wyniki dla korzeni](seeds.csv).

Pierwsza rzeczywista, ślepa pętla układania pod nadzorem wizualno-semantycznym GPT-6.1 Terra. W 189 próbach geometrycznych top 3 daje 46 wystąpień znanych styków zamiast 41, 10 różnych styków zamiast 9. Pilotaż Terra daje 2 zamiast 1 znanego styku dla top 3 na sześciu korzeniach; top 1 geometryczny ma już 2. Brak dowodu przewagi semantyki lub podstaw do promocji. S09i pozostaje najlepszą metodą generowania kandydatów.

## Pętla
Punkt wyjścia: pięć końcowych propozycji S09i dla każdego ścinka, wraz z fizycznymi przesunięciami. Używamy też odwróconych kierunków tych samych hipotez. Korzeń nieruchomy, kolejne kroki dodają jeden ścinek do dowolnej krawędzi układu. Nigdy nie powtarzamy numeru, odrzucamy nakładanie dokładnych masek >1% mniejszej powierzchni. Wynik geometryczny to suma odwrotności pozycji zgodnych styków podzielona przez n−1. Uwzględniamy dodatkowe zgodne styki, lecz brak zgodnego styku tam, gdzie maski leżą blisko, nie jest jeszcze osobnym zakazem. Wybieramy różne grafy styków przed alternatywnymi położeniami tych samych styków. Pierwszy pilot rozszerza układy, nie wykonuje jeszcze zamian wcześniej dodanych ścinków ani cofania ruchów.

Każdy z 189 ścinków występuje jako korzeń. Oba warianty osiągają 5 ścinków we wszystkich 189 próbach. Układy z różnych korzeni mogą obejmować te same styki i nie są niezależnymi próbami.

| Wariant | Korzenie | Wystąpienia znanych styków | Różne znane styki | Znane styki w całej wiązce |
|---|---:|---:|---:|---:|
| Geometria 1 | 189 | 41 | 9 | 9 |
| Geometria 3 | 189 | 46 | 10 | 11 |

## Ślepa kontrola Terra
Losowo wybrano 6 z 60 ścinków o największym udziale ciemnych pikseli; ten sam zbiór we wszystkich ramionach (40,108,110,155,163,171). Cztery iteracje; oddzielne panele dla każdej kombinacji korzenia i szerokości; maksymalnie 6 kandydatów w panelu. Terra widziała tylko obrazy, litery kandydatów i anonimowe identyfikatory paneli — bez klucza, numerów ścinków, wyniku geometrii oraz informacji o szerokości wiązki. Wynik 0 (abstencja) nie zmienia oceny, 1 daje −0,5, 2 daje +0,15, 3 daje +0,5. W każdej iteracji ocenę liczymy na nowo. Zapisano wszystkie decyzje oraz obrazy przed oceną klucza.

| Wariant | Korzenie | Wystąpienia znanych styków | Różne znane styki | Znane styki w całej wiązce |
|---|---:|---:|---:|---:|
| Geometria 1 | 6 | 2 | 2 | 2 |
| Terra 1 | 6 | 2 | 2 | 2 |
| Geometria 3 | 6 | 1 | 1 | 2 |
| Terra 3 | 6 | 2 | 2 | 2 |

Terra przywróciła styk 14–23 w układzie korzenia 40; drugi styk 2–171 był już poprawny. 286 ocen w 48 panelach: 91 abstencji, 21 negatywnych, 172 słabe wsparcie, 2 wyraźne wsparcie. 195 różnych konfiguracji w ramach rund (91 powtórzeń między ramionami), powtórzone oceny były identyczne; nie są to niezależne osądy. Zaledwie 2 oceny wyraźnej ciągłości (w rzeczywistości ta sama konfiguracja powtórzona w dwóch ramionach). Model oceniał także wizualną ciągłość kresek i liniatury, zatem nie izolujemy czystej semantyki. Na podstawie tak małej próby nie można wnioskować o skuteczności językowej i nie wolno liczyć styków poza częściowym kluczem jako błędnych.

Zbiór DARPA zawiera tylko przybliżony klucz wtórnej ilustracji, 66 różnych znanych styków. Trafienie wymaga zgodności numeru, boku i zwrotu; długie styki także pionu w tolerancji 6 px ilustracji. Krótkie styki bez weryfikacji dokładnego przesunięcia. Oceniamy kontakty zgodne z zapisanymi hipotezami w końcowych układach, nie każdą przypadkowo bliską krawędź. Nie wyliczamy precyzji. 

## Reprodukcja
```sh
sha256sum -c docs/S09l/pre.sha256
python beam_s09l.py geometry workL2 tmp09l
python beam_s09l.py panels workL2 tmp09l 2
# Wczytać oryginalnie zapisane judge2.json ... judge5.json z pakietu pomiarów.
# Dla każdego kroku: choose tmp09l K, potem panels workL2 tmp09l K+1 (do K=5).
(cd tmp09l; sha256sum -c ../docs/S09l/frozen.sha256)
python eval_s09l.py workL2 tmp09l
python -m unittest test_s09l
```
Zachowano osobne oceny Terra i dane geometrii, obrazy, mapy, wybory etapów oraz raport. 4 nowe testy przeszły; w całej regresji 333 poprawne testy, trzy moduły niezaimportowane bez PyTorch. Powtarzalność dotyczy obliczeń z zamrożonymi ocenami, nie ponownego odpytywania modelu.

**S09m:** iteracje z zamianą i usuwaniem ścinków oraz mechanizmem cofania, a także rozszerzenie puli propozycji przed oceną semantyczną (oddzielna kontrola budżetu). Priorytetem nadal niezależny fizyczny zbiór 2D z pełnym kluczem; w tej sesji nowego zbioru nie pozyskano. S10 pozostaje walidacją na oddzielnym materiale.

Audyt dryfu: zakres zachowany; żadnych wygenerowanych pikseli, automatycznego zatwierdzania ani dopisywania treści. Nowy algorytm eksploracyjny, nie produktowy.

Kontrola po ocenie: struktura końcowych układów nadal preferuje krótkie styki (Geo 1: 567 pionowych i 189 poziomych; Geo 3: 568 i 189). 40/189 oraz 47/189 układów składa się wyłącznie z krótkich styków. W obu ramionach Terra końcowe układy zawierają 17 krótkich i 7 długich styków. To ważne ograniczenie dla semantyki: wąskie pionowe łańcuchy zawierają zbyt mało pełnych słów. S09m powinien oddzielnie ocenić rozwijanie wzdłuż wierszy tekstu, nie wymuszać pełnej kartki. Powtórzenie z zamrożonymi ocenami dało identyczne SHA-256 wszystkich JSON i obrazów z czterech iteracji.
