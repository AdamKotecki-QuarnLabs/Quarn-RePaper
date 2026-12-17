# S08g • Brzeg kartki i ciągłość tabeli

**17 grudnia 2026 • v0.9.6.** Zostawiamy S08c jako punkt odniesienia i utrzymujemy kontrolę ręczną. Na 214 nowych mieszankach dwie reguły usunęły 18 z 20 obcych styków, ale dotyczyło to tylko dwóch znanych par kartek. Na trzeciej parze, w nowych wypełnieniach, zabrakło właściwego ścinka. Fragment innej kartki dał pozornie spójny wynik z błędnymi liczbami.

## Próba główna

[Plan](protocol.md) ustaliliśmy po obejrzeniu błędów S08f, przed nowymi losowaniami. W każdej mieszance pięciu kartek usuwamy po 21 z 209 ścinków. Porównujemy dokładnie te same dane. 120 wcześniej używanych skanów DeepRec tworzy 60 umownych kartek dwustronnych. Druga część to 25 znanych i 25 nowych sztucznych formularzy o tych samych pięciu wzorach. Wszystkie cięcia są cyfrowe.

[Kontrola](../../guard_s08g.py) szuka pustego marginesu po obu stronach ścinka zakończonego cieniem lub załamania regularnego odstępu linii tabeli. Działa tylko na obrazach i już ułożonych grupach. Jeżeli po wyłączeniu podejrzanych styków elementy nadal są połączone inną drogą, układ pozostaje widoczny. Liczymy faktyczne rozdzielenia, również w grupach poniżej czterech elementów. W kolejnych kolumnach podajemy wynik S08c i wynik po obu kontrolach.

| Blok | Pule | Obce styki | Poprawne styki | Ścinki w bezbłędnych grupach 4+ |
|---|---:|---:|---:|---:|
| D2 | 64 | 2 → 0 | 72 146 → 71 998 | 43 593 → 43 488 |
| D3 | 50 | 0 → 0 | 16 080 → 16 070 | 11 684 → 11 664 |
| Znane formularze | 50 | 16 → 0 | 1337 → 1337 | 1235 → 1235 |
| Nowe wypełnienia | 50 | 2 → 2 | 1321 → 1321 | 1225 → 1225 |

Na D2 filtr brzegu wskazał 575 styków, faktycznie zniknęło 150, z czego 148 poprawnych. Kontrola tabeli na D3 usunęła 10 poprawnych połączeń z 52 wskazanych. Na znanych formularzach za każdym razem wychwyciła te same dwa styki w ośmiu mieszankach. Na nowych wypełnieniach nie usunęła żadnego. Liczba pomyłek w obrębie właściwej kartki pozostała bez zmian (86 na D2, 6 na D3). Żadna z reguł nie zwiększa liczby poprawnych połączeń.

**Decyzja.** Z sześciu różnych obcych styków wyeliminowano cztery. Zachowano ponad 99% poprawnych styków oraz ponad 99% ścinków w bezbłędnych grupach 4+ w każdym bloku. Nie spełniono warunku liczby różnych par z błędami. Na skanach i w nowych wypełnieniach wystąpiła tylko jedna para w każdej próbie, przy wymaganych pięciu. Nowe ubytki nie zapewniają niezależności dokumentów.

**Odtworzenie poza wynikiem głównym.** W 12 pulach odtworzono liczniki i współrzędne błędów S08e i S08f. Obce styki D2 spadły z 7 do 3, D3 pozostały 2, formularze spadły z 4 do 2. Błąd D2 między kartkami 6 i 10, błąd D3 oraz podmiana między kartkami 22 i 23 w formularzach przeszły przez filtry. Na pełnych siatkach pierwszy filtr wykrył 69/600 zewnętrznych boków w D2 i 112/3000 w D3. Na formularzach bez cienia nie rozpoznał żadnego.

[Podsumowanie](summary.csv) · [Pule i decyzje](pools.csv) · [Miejsca pomyłek](sites.csv) · [Brzegi](boundary.csv) · [Brzegi łącznie](boundary_summary.csv)

## Przyciemnienie względem tła

[Próba dodatkowa](relative_plan.md) wynikła z 35 fałszywych wskazań na jednej kartce D2. Odnieśliśmy jasność brzegu do mediany tła tego samego ścinka. Na tych samych 10 kartkach liczba mylnie wskazanych boków spadła z 39 do 2, ale wykrytych prawdziwych brzegów też ubyło (69 → 62 z 600).

Na 64 dalszych mieszankach D2 (232–263) pierwotny filtr zachował 72 268 z 72 426 poprawnych połączeń. [Wariant lokalny](../../relative_s08g.py) zachował wszystkie 72 426. Oba usunęły cztery obce styki. To dwukrotne powtórzenie tych samych dwóch miejsc na kartkach 1 i 4. Pozostało 68 pomyłek wewnątrz kartek. Warunek dalszego badania wariantu lokalnego został spełniony. Skuteczność na innych dokumentach pozostaje otwarta.

[Porównanie](relative_summary.csv) · [Szczegóły](relative_pools.csv) · [Boki ścinków](relative_boundary.csv)

## Co się stało w formularzu 17?

W losowaniu 219 kartka 18 zastąpiła brakujący ścinek kartki 17 w wierszu 7 i kolumnie 9 (od zera). Na odwrocie grupy to prawy dolny element. Ostatnia liczba zmieniła się z 6905 na 6907. Na właściwą pozycję wskazywała geometria obu stron. Sama geometria nie potwierdziła pochodzenia.

| Po rekonstrukcji | Oryginał do oceny |
|---|---|
| ![Wynik na odwrocie](actual_1.png) | ![Źródło na odwrocie](source_1.png) |
| ![Wynik z przodu](actual_0.png) | ![Źródło z przodu](source_0.png) |

[Odtworzenie](example.json) i [dodatkowy test dostępności](restoration_plan.md) dotyczą tylko tej grupy. Przywracamy właściwy ścinek do puli bez podpowiedzi położenia. Obce styki znikają, lecz dwa prawidłowe też przepadają. Nawet przy dostępnym wyłącznie właściwym kandydacie z tej pary algorytm nie łączy go z żadnym z dwóch sąsiadów. W trzech zmienionych wariantach pula ma 19 poprawnych połączeń wobec 21 w pierwotnym. Liczba elementów i dostępnych styków się zmienia. [Cztery układy](restoration.csv) służą diagnozie, bez doliczania do próby głównej.

**S08h.** Na innych wypełnieniach, przed poznaniem wyniku składania, wybrać pozycje i zbadać cztery układy dostępności właściwego i konkurencyjnego ścinka. Policzyć podmiany, pozostawione luki i utracone prawidłowe styki. Zachować rozdział między kluczem eksperymentu a algorytmem. S09 nadal wymaga próby fizycznej.

## Odtworzenie wyników

Linux z obsługą fork, Python 3.12.16, Pillow 13.0.0, NumPy 2.3.5, SciPy 1.17.0. Korzystamy z archiwum [S01c](../S01c/README.md) z kontrolą SHA-256. W katalogu głównym repozytorium uruchomić kolejno poniższe polecenia.

```bash
set -e
export OPENBLAS_NUM_THREADS=1
python -m unittest discover
python run_s08g.py ../datasets.zip ../run8g
python report_s08g.py ../run8g
python relative_s08g.py ../datasets.zip ../run8g
python example_s08g.py ../run8g
python restore_s08g.py ../run8g
for f in docs/S08g/*.csv docs/S08g/*.json docs/S08g/*.png; do
    cmp "$f" "../run8g/${f##*/}"
done
```
