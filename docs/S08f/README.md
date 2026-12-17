# S08f • Czy łatwiej pomylić podobne kartki?

**17 grudnia 2026 • v0.9.5.** W 280 pulach z cyfrowo pociętych skanów DeepRec nie znaleźliśmy połączeń między kartkami. Nie osiągnęliśmy progu potwierdzenia hipotezy z [planu](protocol.md). Na sztucznych formularzach tego samego wzoru powstały dwie grupy z obcymi ścinkami. Odtworzenie znanego błędu D2 wskazało problem z rozpoznawaniem dolnego brzegu kartki. Utrzymujemy ręczną kontrolę. Nie zmieniamy reguł składania.

## Porównanie na skanach

Ze 120 znanych skanów utworzyliśmy 60 umownych dwustronnych kartek. W każdym losowaniu z siatki 11 × 19 usuwaliśmy 21 ścinków na kartkę. Te same ścinki z zachowaniem stron i kolejności względnej dzieliliśmy na pule po pięć kartek. Podział losowy porównaliśmy z najlepszym pod względem średniego podobieństwa nadruku z 512 innych podziałów. Obrazy całych stron służyły tylko do wyboru pul. D2 obejmuje losowania 100–119, D3a i D3b po 10 losowań od 100. D3b oceniono po ustaleniu metody. Te skany były używane we wcześniejszych etapach.

Styk oznacza parę sąsiadujących ścinków. Wynik to odsetek prawdziwych styków odzyskanych spośród tych, których oba ścinki pozostały w puli. Błędy wewnętrzne to połączenia niewłaściwych sąsiadów z jednej kartki.

| Blok | Pule na wariant | Dostępne styki | Losowo | Podobne | Błędy wewnętrzne losowo → podobne |
|---|---:|---:|---:|---:|---:|
| D2, skala szarości | 40 | 62 789 | 44 934 (71,56%) | 44 215 (70,42%) | 45 → 69 |
| D3a, skany 1–50 | 50 | 78 385 | 14 659 (18,70%) | 14 538 (18,55%) | 4 → 2 |
| D3b, skany 51–100 | 50 | 78 403 | 17 892 (22,82%) | 17 901 (22,83%) | 0 → 3 |

Średnie podobieństwo wzrosło we wszystkich 40 porównaniach. D2 wypadło słabiej w 16 z 20 losowań, łącznie o 1,15 punktu procentowego przed zaokrągleniem. W D3 zmiany miały przeciwne znaki. Powtórzenia na tych samych dokumentach są zależne. W D2 wariant podobny objął zaledwie 20 z 45 możliwych par kartek, a losowy wszystkie 45. Kartki 1 i 4 z błędu S08e wystąpiły razem odpowiednio zero i cztery razy. Brak obcych styków nie wystarcza do oceny bezpieczeństwa.

Kolejka vote z S08e łączy głosy obu stron z podobieństwem. Przy kontroli pierwszych 10% grup liczących co najmniej cztery ścinki, zaokrąglając w górę w każdej puli, objęła 3/17 i 4/19 grup z dowolnym błędem w D2, 0/2 i 0/1 w D3a. W D3b wariant losowy nie miał błędnych grup, a w podobnym kolejka pominęła jedyną. Skuteczności dla obcych styków w tej próbie nie da się wyznaczyć.

## Powtarzalne formularze

Dla pięciu wzorów wygenerowaliśmy po pięć niezależnych wypełnień, każde z dwiema stronami. Przy trzech losowaniach uzyskaliśmy po 15 pul na wariant i po 23 553 dostępne styki. Gdy w każdej puli znalazły się różne wzory, odzyskaliśmy 1028 styków (4,36%), przy 44 błędach wewnętrznych i bez obcych. Przy jednym wzorze odzyskaliśmy 341 (1,45%), bez błędów wewnętrznych, z czterema obcymi stykami. Wszystkie cztery powstały już w S08 w losowaniu 100. Kolejka vote wychwyciła jedną z dwóch mieszanych grup.

| Grupa | Strona 1 | Strona 2 |
|---|---|---|
| A, kartki 3 i 4, obcy styk w połowie wysokości | ![A przód](figures/form_same_100_1_5_0.png) | ![A tył](figures/form_same_100_1_5_1.png) |
| B, kartki 22 i 23, obcy styk w połowie szerokości | ![B przód](figures/form_same_100_5_5_0.png) | ![B tył](figures/form_same_100_5_5_1.png) |

[Kontrola po pomiarze](ambiguity_plan.md) wykazała, że liczba ścinków z identyczną kopią na innej kartce wzrosła z 264 do 4840 na 14 100. Przy jednym wzorze 10 151 prawdziwych styków obejmowało taki ścinek, a 7705 kolejnych miało na innej kartce identyczne skrajne linie brzegu z obu stron. Łącznie to 75,8%. Żaden z czterech obcych styków nie spełniał tych warunków.

Dla tych samych 5697 styków bez obu rodzajów kopii w obu wariantach wynik spadł z 802 do 341 (względnie o 57,5%). W siedmiu z ośmiu kierunków przy błędnych połączeniach prawidłowy sąsiad był dostępny. W każdym z siedmiu porównań suma bezwzględnych różnic jasności skrajnych linii obu stron była mniejsza dla obcego ścinka. Przykładowo w grupie A błędny styk uzyskał 608 wobec 19 588 i 1403 dla dwóch właściwych sąsiedztw. Ósmy prawidłowy sąsiad był usunięty. To wynik dla generatora formularzy.

## Osobne odtworzenie S08e

Po [odtworzeniu wyniku S08e](replay_plan.md) dla losowania 21 zachowaliśmy kartki 1 i 4 oraz ich braki. Sprawdziliśmy wszystkie 56 trójek z pozostałych ośmiu kartek. Za każdym razem te same dwa ścinki z dolnego brzegu kartki 1 (wiersz 10, kolumny 11 i 12, od zera) połączyły się z kartką 4. Grupa trafiła do kontroli 34 razy przy 115 miejscach w kolejce. W 22 wariantach była poza limitem. To 56 powtórzeń jednego błędu, liczonych osobno od 280 pul.

**S08g.** Sprawdzić możliwość pozostawienia brzegu bez sąsiada oraz ciągłość tabeli po obu stronach. Użyć znanych przypadków do diagnozy, a następnie ocenić na innych ubytkach liczbę wyeliminowanych błędów i utraconych poprawnych połączeń. Próba fizyczna S09 pozostaje otwarta.

## Odtworzenie

Python 3.12.16, Pillow 13.0.0, NumPy 2.3.5, SciPy 1.17.0. Generator korzysta z domyślnej czcionki Pillow, dlatego do odtworzenia pikseli należy użyć tej samej wersji. Potrzebne jest [archiwum DeepRec z S01c](../S01c/README.md). Skrypt sprawdza jego SHA-256. Uruchomić z katalogu repozytorium.

```bash
set -e
export OPENBLAS_NUM_THREADS=1
python -m unittest discover
for name in D2 D3a D3b forms; do
    python run_s08f.py ../datasets.zip ../raw8f "$name"
done
python report_s08f.py ../raw8f ../rep8f
python ambiguity_s08f.py ../raw8f ../rep8f ../rep8f/figures
python trace_s08f.py ../rep8f
python replay_s08f.py ../datasets.zip ../rep8f
for f in ../rep8f/*.csv ../rep8f/*.json ../rep8f/figures/*.png; do
    cmp "$f" "docs/S08f/${f#../rep8f/}"
done
```

[Podsumowanie](summary.csv) · [Pule](pools.csv) · [Różnice](paired.csv) · [Pary kartek](exposures.csv) · [Zdarzenia](events.csv) · [Miejsca błędów](sites.csv) · [Kopie](ambiguity.csv) · [Wspólne styki](common.csv) · [Grupy](examples.json) · [Sąsiedzi](neighbours.csv) · [Odtworzenia](replay.csv)
