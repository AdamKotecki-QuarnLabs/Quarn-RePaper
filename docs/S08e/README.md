# S08e • W jakiej kolejności sprawdzać grupy?

17 grudnia 2026 · v0.9.4 · [Plan główny](protocol.md) · [Kontrast](contrast_plan.md) · [Zmiana par](remix_plan.md)

**Decyzja.** Nie wprowadzamy automatycznego priorytetu. W 588 nowych mieszankach metoda główna pominęła wszystkie sześć mieszanych grup. Pominięcie wagi nadruku pozwoliło wybrać cztery, ale wszystkie sześć powtarzało tę samą parę błędnych połączeń. Nie ma podstaw do ograniczenia kontroli ręcznej. S08c nadal tworzy częściowe układy, a eksperyment S08e nie zmienia żadnego styku.

## Co trafia do kolejki

Badamy grupy od czterech fragmentów, tak jak w eksporcie S08c. Każdy styk przechodzi ocenę, również wewnątrz części S08. Każda strona osobno daje głos, gdy brzegi wzajemnie wskazują się jako jedyne najlepsze dopasowanie. Dwa białe brzegi nie głosują. Mierzymy podobieństwo nadruku na skrajnych liniach (Dice) i liczbę pozycji, na których oba sąsiadujące piksele są ciemniejsze niż 128 w skali 0–255.

[Algorytm](../../review_s08e.py) wybiera w grupie najmocniejsze styki wystarczające do połączenia wszystkich fragmentów. O kolejności decyduje najsłabszy z tego zestawu. Dzięki temu słaby styk, który można ominąć przez mocniejsze połączenia, nie przesądza o wyniku. Wariant główny **combined** uwzględnia podobieństwo, głosy i ilość nadruku. **vote** pomija ilość nadruku. **ink** pomija głosy. **similarity** używa samego podobieństwa. Wariant **largest** zaczyna od największych grup.

Wszystkie metody mają jednakowy limit liczby grup w danej mieszance. Pierwsze 10% zaokrąglamy w górę, dlatego w praktyce wybrano 853 z 5982 grup (14,3%). Liczba wybranych ścinków różni się między metodami. Wartość losowa jest dokładnym oczekiwaniem przy losowaniu bez zwracania. Mierzymy, które grupy trafiłyby do człowieka. Nie badaliśmy jego decyzji ani czasu pracy.

## Próba główna

Ten sam materiał DeepRec i cyfrowe cięcie co w [S08d](../S08d/README.md), 21 ubytków na 209 pól. D2 to 20 skanów w skali szarości, D3 to 100 skanów czarno-białych. Losowania 20–43 dla D2 i 20–31 dla D3. Pule po dwie i pięć kartek powtarzają identyczne braki. Przed podsumowaniem porównano 21 znanych wejść S08d z zapisanymi pomiarami. Nie wliczamy ich do wyniku.

| Dane i liczba kartek | Mieszanki | Sprawdzane / grupy | Mieszane | Z dowolnym błędem | Wybrane błędne przez combined | Wybrane błędne przez vote |
|---|---:|---:|---:|---:|---:|---:|
| D2 × 2 | 120 | 123 / 532 | 0 | 25 | 7 | 2 |
| D2 × 5 | 48 | 78 / 599 | 6 | 36 | 4 | 6 |
| D3 × 2 | 300 | 361 / 2491 | 0 | 5 | 1 | 0 |
| D3 × 5 | 120 | 291 / 2360 | 0 | 3 | 0 | 0 |

**D2, po pięć kartek.** Tylko tutaj powstały grupy zawierające ścinki z różnych kartek. W jednej z sześciu pomieszanie wystąpiło już w S08. Wariant vote skierował również ją do kontroli. Pięć grup miało po dwa obce styki. Szósta miała te same dwa i jeszcze jeden. To dwa zestawy styków w jednym miejscu na tych samych dokumentach. Minimum pięciu odrębnych przypadków nie zostało osiągnięte.

| Priorytet | Mieszane wśród 78 | Grupy z błędem wśród 78 | Ścinki w wybranych grupach |
|---|---:|---:|---:|
| combined | 0 / 6 | 4 / 36 | 6052 |
| vote | 4 / 6 | 6 / 36 | 7054 |
| ink | 0 / 6 | 4 / 36 | 6052 |
| similarity | 0 / 6 | 2 / 36 | 5952 |
| Największe | 0 / 6 | 3 / 36 | 12 194 |
| Losowanie, średnia | 0,77 / 6 | 4,74 / 36 | 4439 |

Wariant vote dał wynik 4/6 już przy jednej grupie na mieszankę, a przy 20% wybrał 6/6 kosztem 139 kontroli. Wariant combined wskazał obcy styk w dwóch z sześciu grup, gdy sprawdzaliśmy lokalizację we wszystkich grupach poza limitem kolejki. Przy 10% żadna z tych grup nie zmieściła się w limicie.

**Skąd tyle remisów?** W D2 × 5 aż 435 z 599 grup otrzymało zero w combined. Wystarczył brak wspólnego ciemnego piksela na słabym połączeniu, choć na obu brzegach mogły być szare znaki. Przy losowym rozstrzyganiu remisów oczekiwany wynik combined to 0,96 mieszanej grupy. Z góry ustalona kolejność oparta na skrócie identyfikatorów dała zero.

## Dwie próby dodatkowe

1. **Kontrast zamiast progu.** D2, losowania 44–63, 140 mieszanek, 921 grup. Odjęcie mediany jasności linii i uwzględnienie odcieni szarości zmniejszyło liczbę zer z 689 do 0. Wariant ten pominął jedyną mieszaną grupę, ponownie z tymi samymi błędnymi stykami. Przy kontroli 165 grup dał 6 trafień na 34 grupy z dowolnym błędem, wobec 5 dla combined. Różnica nie wystarcza do zmiany metody.
2. **Zmiana par stron.** W kolejnych 245 mieszankach (2083 grupy) żaden skan nie zachował dawnego partnera. Nie powstała żadna grupa mieszana. Spośród 49 grup z pomyłkami wewnątrz kartek vote wybrał 10 wśród 325 skierowanych do kontroli. Oczekiwanie przy losowaniu wyniosło 10,21. Brak mieszanych grup nie rozstrzyga głównego pytania.

| Nowe pary | Wybrane / wszystkie | Grupy błędne | Trafienia vote | Oczekiwanie losowe |
|---|---:|---:|---:|---:|
| D2 × 2 | 104 / 429 | 24 | 7 | 6,72 |
| D2 × 5 | 63 / 466 | 22 | 2 | 3,06 |
| D3 × 2 | 90 / 612 | 2 | 1 | 0,32 |
| D3 × 5 | 68 / 576 | 1 | 0 | 0,11 |

## Dane i odtworzenie

[Podsumowanie](summary.csv) · [Liczba przypadków i zer](checks.csv) · [Grupy błędne](events.csv) · [Kontrola obrazów](export.json)

W summary.csv kolumna mixed_found liczy mieszane grupy w kolejce, bad_found obejmuje wszystkie grupy z co najmniej jedną pomyłką. Pola base_mixed i base_bad dotyczą błędów odziedziczonych po S08. Końcówka expected oznacza średnią po losowym rozstrzyganiu remisów. Wiersze known i control są oddzielnymi kontrolami, częściowo powtarzającymi te same dane. Pliki *_batches.csv zawierają wyniki pełnych mieszanek, a *_queues.csv.gz wszystkie oceny grup, pozycje i styki wytypowane przez combined. W remix pole first jest pozycją w przetasowanym bloku. Numery rzeczywistych skanów są w sources. Parametry i podziały opisują trzy plany powyżej.

Z katalogu głównego po instalacji requirements.txt, z [archiwum S01c](../S01c/README.md) w katalogu nadrzędnym:

```bash
set -e
export OPENBLAS_NUM_THREADS=1
python -m unittest discover
python run_s08e.py ../datasets.zip ../raw8e
python run_s08e.py ../datasets.zip ../contrast8e contrast
python remix_s08e.py ../datasets.zip ../remix8e
python report_s08e.py ../raw8e ../contrast8e ../remix8e ../rep8e
python verify_s08e.py ../datasets.zip ../raw8e ../export8e > ../rep8e/export.json
for f in ../rep8e/*.csv ../rep8e/*.json; do cmp "$f" "docs/S08e/${f##*/}"; done
for f in ../rep8e/*.gz; do cmp <(gzip -dc "$f") <(gzip -dc "docs/S08e/${f##*/}"); done
```

[Podgląd eksperymentalny](../../export_s08e.py) uruchamia się przez `python export_s08e.py paired.npy nowy_folder` z wejściem S08c. Otwórz review.html obok obrazów PNG, audit.json i queue.json. Czerwona linia wskazuje jeden styk do obejrzenia z obu stron. Można ją wyłączyć. Przy remisie wybór może być umowny. Numeracja ścinków zaczyna się od zera. W znanej próbie D2 porównaliśmy położenia 10 grup w kolejce i wszystkie piksele 20 obrazów z układami źródłowymi. Nie publikujemy skanów.

**Kontrola zakresu.** Zachowujemy mapę źródeł i luki. Nie potwierdziliśmy przenoszenia wyniku na inne dokumenty ani na fizyczne cięcie krzyżowe. S08f ma porównać mieszanki wizualnie podobnych skanów z losowymi przy tych samych brakach. Celem jest zebranie różnych przyczyn pomyłek bez ręcznego wstawiania błędów. S09 nadal wymaga niezależnie opisanych ścinków fizycznych.
