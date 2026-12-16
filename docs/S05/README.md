# S05 • Wspólne dopasowanie ścinków

16.12.2026 · v0.6.0 · [Plan testu](protocol.md) · [Wyniki](results.json) · [Kontrole dodatkowe](control.json)

**Wniosek.** Na 100 stronach D3 uzgodnienie połączeń dla 30 kandydatów dało 3219/4384 trafień (73,43%). To wzrost o 12,84 punktu procentowego względem S04. Przedział 95% dla przyrostu wyniósł 11,76–13,90 punktu. Poprawa wystąpiła na 97 stronach, dwie dały remis, jedna spadek. Liczba błędnych połączeń spadła z 1728 do 770. Kryterium z planu spełnione. W żadnej z 120 prób nie odzyskaliśmy kompletu połączeń strony bez błędu i bez luk.

## Te same pytania co w S04

Bierzemy środkowy badany rząd, po dwa styki w prawo na ścinek. 2192 ścinki D3, 487 ścinków D2. Odmowa liczy się do mianownika. W tabeli „oba” oznacza liczbę ścinków z dwoma poprawnymi odpowiedziami.

| D3 • metoda | Poprawne | Błędne | Luki | Oba | Poprawne / wszystkie |
|---|---:|---:|---:|---:|---:|
| Lokalnie S04 | 2656 | 1728 | 0 | 956 | 60,58% |
| Jednokrotne użycie brzegu, 5 | 2715 | 1198 | 471 | 998 | 61,93% |
| Jednokrotne użycie brzegu, 30 | 2719 | 1196 | 469 | 1000 | 62,02% |
| Z premią za romby, 5 | 3110 | 852 | 422 | 1316 | 70,94% |
| **Z premią za romby, 30** | **3219** | **770** | **395** | **1393** | **73,43%** |
| Po sprawdzeniu geometrii, 30 | 3074 | 266 | 1044 | 1308 | 70,12% |

W wariancie głównym naprawiliśmy 645 błędów. Z poprawnych wskazań S04 utraciliśmy 82, w tym 58 zastąpiły błędy, a 24 odmowy. Bilans to 563 dodatkowe trafienia. Oba połączenia naraz udało się wskazać w 63,55% przypadków, wcześniej w 43,61%. Wśród 5 kandydatów znajdowały się 3534 prawidłowe odpowiedzi, wśród 30 było ich 4167. Dodatkowe porównanie obu list pokazało wzrost o 2,49 punktu (95% od 1,69 do 3,25).

**D2, model wyuczony wyłącznie na D3.** Na 20 stronach i 974 stykach przeszliśmy z 582 (59,75%) do 680 (69,82%) dla 5 i 692 (71,05%) dla 30 kandydatów. Ostatni wariant dał 210 błędów, 72 luki, przyrost 11,29 punktu (95% od 7,38 do 14,57). Przewaga 30 nad 5 na D2 ma dolną granicę przedziału równą zero. Dokumenty pochodzą ze zbliżonej procedury skanowania.

## Jak powstaje wynik

1. Korzystamy z [danych](../S01c/README.md), okien i modeli [S04](../S04/README.md). Podłużne krawędzie pochodzą ze skanów fizycznych pasków. Poprzeczne cięcia co około 28 mm symulujemy, przesuwając co drugą kolumnę o połowę wysokości. Generator wykorzystuje znaną kolejność przy kalibracji na osobnym odcinku. Każda strona D3 była wyłączona z treningu swojego modelu. Poszerzamy ocenę par na wszystkie cztery rzędy bez dodatkowego treningu.
2. Model nadaje oceny wszystkim parom w obrębie jednej strony. Algorytm dostaje dwie macierze anonimowych ocen, rozmiar i reguły siatki. Nie zna pozycji ścinków ani wyboru rzędu do porównania. Każdy brzeg dzielimy na połowy. Górna prawa łączy się z dolną lewą, dolna prawa z górną lewą. Znamy orientację i kompletność.
3. Wariant plain maksymalizuje sumę ocen osobno dla dwóch typów styku. Każdej połówki można użyć raz. Dla C kolumn istnieje 7(C−1) styków. Liczbę pustych miejsc wyznaczamy z rozmiaru siatki, położenie tych miejsc wynika z dopasowania. Gdy za krótka lista uniemożliwia przypisanie, dozwolone są dodatkowe luki.
4. Wariant joint premiuje układ czterech ścinków. Od lewego do prawego można dojść przez górnego lub dolnego sąsiada. Wsparcie dla każdej krawędzi zależy od trzech pozostałych ocen według [planu](protocol.md). To jednorazowa korekta ocen przed przypisaniem. Optymalizacja sumy nie gwarantuje spójności całej strony.
5. Wariant geo rozpatruje propozycje od najsilniejszej. Odrzuca sprzeczne przesunięcia, kolizje i grupy niemieszczące się na siatce. Nie ustala wspólnego położenia odrębnych grup. Wariant strict dodatkowo wymaga nieujemnej pierwotnej oceny i pierwszego miejsca przy wyborze wstecz. Oceny nie są skalibrowanymi prawdopodobieństwami.

## Cały badany wycinek, w tym skraje

Tu uwzględniamy także błędy na brzegach, gdzie sąsiad nie istnieje. Precyzja to udział prawdziwych połączeń w zaakceptowanych. Pokrycie oznacza udział odzyskanych połączeń we wszystkich rzeczywistych stykach. Jedno błędne połączenie dyskwalifikuje całą grupę w ostatniej kolumnie. Pomijamy pojedyncze ścinki przy liczeniu grup. Wszystkie poniższe warianty mają listę 30.

| D3 • 9168 ścinków, 15 344 styki | Trafienia | Błędy | Precyzja | Pokrycie | Grupy bez błędu / wszystkie |
|---|---:|---:|---:|---:|---:|
| geo | 10 530 | 1409 | 88,20% | 68,63% | 40/359 |
| strict | 8354 | 717 | 92,10% | 54,44% | 247/657 |
| geo4 | 8778 | 250 | 97,23% | 57,21% | 224/322 |
| strict4 | 3867 | 12 | 99,69% | 25,20% | 404/410 |

**Analiza dodatkowa, zaprojektowana po głównym teście.** Warianty geo4 i strict4 zostawiają tylko połączenia należące do zamkniętego rombu po filtracji. W strict4 3102 z 9168 ścinków znalazły się w grupach bez żadnego błędu. Na D2 geo4 zachował 2040 trafień i 57 błędów (97,28% precyzji, 59,84% pokrycia), strict4 zachował 1063 trafienia i 2 błędy (99,81%, 31,18%). W strict4 poprawnych było 78 z 79 grup na D2. Bliskie 100% wartości dotyczą wybranych połączeń. Dalsza niezależna weryfikacja jest konieczna.

## Kontrole i powtarzalność

- Wyniki pierwszego miejsca, pierwszej piątki i obu styków odtworzyliśmy na każdej stronie S04 w głównych próbach D3 i D2. Losowa zmiana numerów ścinków z odwróceniem permutacji zachowała wszystkie decyzje joint30 na 120 stronach. Po podstawieniu losowego klucza liczba trafień spadła do 45/4384 na D3 i 5/974 na D2.
- Przedziały to percentyle z 5000 powtórzeń losowania całych stron ze zwracaniem, wspólnych dla obu metod. Nie obejmują zmian urządzenia ani ponownego uczenia. Dane S04 były znane przed S05. Wynik nie dowodzi istnienia odcisku konkretnej niszczarki ani skuteczności na rzeczywistych cięciach poprzecznych.
- Powtórzenie od archiwum dało identyczne 120 macierzy, liczniki, podsumowania i kontrole. 48 testów przeszło. [Kod punktacji](../../scores_s05.py) · [Dopasowanie](../../solve_s05.py) · [Ocena](../../run_s05.py) · [Dodatkowe kontrole](../../control_s05.py) · [Testy](../../test_s05.py).
- Liczniki stron D3 dla [S04](D3_local.csv), [5](D3_5.csv), [30](D3_30.csv). D2 dla [S04](D2_local.csv), [5](D2_5.csv), [30](D2_30.csv). Pola all_hits, all_false i all_skipped obejmują całą siatkę. border_false jest częścią all_false. Pole perfect wymaga całego układu bez błędów i luk.

### Odtworzenie

Środowisko, archiwum i sposób wytrenowania sześciu modeli full opisano w [S04](../S04/README.md). W kopii Drive są one w katalogu private/S04_models. Przy dopasowaniu sprawdzamy skróty archiwum i wag. Uruchom z katalogu repo po przygotowaniu danych.

```bash
export OPENBLAS_NUM_THREADS=1
python -m unittest discover
python scores_s05.py ../datasets.zip ../private/S04_models ../s05scores
python run_s05.py ../s05scores ../s05reports
python control_s05.py ../s05scores > ../s05reports/control.json
for file in ../s05reports/*; do cmp "$file" "docs/S05/${file##*/}" || exit 1; done
```

## Zmiany i kontrola zakresu

Zachowano S00–S04. Dodano wspólne przypisanie, ocenę błędów i częściowych grup. Cel, zakres i kolejność etapów pozostają bez zmian. Do S06 przyjmujemy joint30 do generowania propozycji oraz geo4 i strict4 jako warianty porównawcze. Sprawdzimy, czy odczyt znaków pomaga odrzucać błędne styki przy porównywalnym pokryciu. Treść sugerowaną przez model językowy ocenimy osobno.
