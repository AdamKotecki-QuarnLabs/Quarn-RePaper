# S09d · Sąsiedzi na fizycznie zniszczonych dokumentach

17 grudnia 2026 · v0.10.8 · [Plan D3](protocol.md) · [Plan DARPA](darpa_plan.md)

## DARPA Puzzle 1 · cięcie krzyżowe

Przetworzyliśmy 189 wyodrębnionych fragmentów jednej kartki. Program dostaje ścinki ustawione długą osią pionowo. Sam rozstrzyga zwrot, bok i przesunięcie wzdłuż długiego boku. Dla każdej pary porównuje kształt, ciągłość pisma i linie papieru we wspólnym obszarze. Uwzględnia pozycję kandydata na listach obu fragmentów. Po jednym miejscu przypada na każdy dostępny bok, kolejne miejsca zależą od rangi i wyniku. Pięć numerów na ścinek to główny limit.

Zapisaliśmy [listy](soft.csv) i [sumy kontrolne](darpa_frozen.sha256) przed oceną. Przybliżony klucz z ilustracji S08l.2 obejmuje 66 znanych styków między 64 fragmentami. Każdy styk sprawdzamy w obie strony. Wymagamy poprawnego numeru, boku i względnego obrotu. Oba kierunki są zależne. Na podstawie niekompletnego klucza nie da się ustalić odsetka prawdziwych par wśród wszystkich propozycji.

| Limit i metoda | Długi bok / 78 | Krótki bok / 54 | Razem / 132 | Różne styki / 66 |
|---|---:|---:|---:|---:|
| 5 łącznie, wariant tolerancyjny S09c.4 |  |  | 3 | |
| 5 łącznie, pion z obrysu S09d | 6 | 2 | 8 | 4 |
| 5 łącznie, S09d z pismem i liniami | 17 | 1 | 18 | 10 |
| 5 na bok, wariant tolerancyjny S09c.4 | 10 | 11 | 21 | |
| 5 na bok, S09d z pismem i liniami | 21 | 8 | 29 | 16 |

Na pierwszym miejscu są 4 trafienia. Wszystkie 17 trafień na długim boku w głównej piątce mieści się w tolerancji 6 pikseli na ilustracji, czyli ok. 29 pikseli skanu. To za mało, by potwierdzić ciągłość konkretnej litery. Wariant ograniczony do obrysu zmienia wyłącznie sposób wyznaczania pionu długich styków. Zmienia to także podział pięciu miejsc między boki. Przy osobnych listach dla boków krótki bok spadł z 11 do 8 trafień. S09e ma sprawdzić, czy połączenia poprzeczne można potwierdzać z pomocą długich styków.

Przykład 75–121–145–127–78 wybrano po ocenie. Program wskazał cztery styki w obie strony. Na ilustracji pion wynika z pomiaru, odstęp w poziomie służy wyłącznie do prezentacji. Pełny układ strony pozostaje nieznany. [Pomiary](darpa.csv) · [Pary](darpa_pairs.csv) · [Kontrola](outline.csv)

## DeepRec D3 · paski

Porównaliśmy 23 171 kombinacji w 1045 wcześniej wybranych pytaniach z 86 stron. Znamy stronę i orientację. Każde pytanie ma 14–27 kandydatów. Oryginały służyły we wcześniejszych pracach do kwalifikacji pytań. Adres lewego punktu z S08i służy odtworzeniu miejsca pomiaru. Program ocenia anonimowe profile, bez klucza, dotychczasowej kolejności i pozycji prawych pasków. Trzy sieci z S09b zachowują wagi wyuczone na D2.

| Wyrównanie | Badany nadruk | Pierwsze miejsce | W piątce |
|---|---|---:|---:|
| Środki pasków | 25 mm | 726 | 936 |
| Dawne S08i | 25 mm | 928 | 1028 |
| Dawne S08i po ujednoliceniu pikseli | 25 mm | 929 | 1028 |
| Lokalny obrys | 25 mm | 828 | 957 |
| Obrys całej pary | 5 mm | 684 | 976 |
| Obrys całej pary | 25 mm | 953 | 1027 |
| Obrys całej pary z korektą ±3 px | 25 mm | 954 | 1029 |

Dłuższy odcinek przy niezależnym pionie daje 299 zysków i 30 strat, czyli +25,74 p.p. na pierwszym miejscu. Przedział 95% z 5000 losowań całych stron to +22,02 do +29,37 p.p. Na 70 stronach wynik się poprawił, na 3 pogorszył, na 13 pozostał taki sam. Przy niezmienionej długości sam sposób ustalenia pionu daje +24 pierwsze miejsca względem ujednoliconego S08i (+2,30 p.p., przedział +0,48 do +4,07). W piątce ubyło jedno trafienie. Ujednolicenie usuwa wpływ zaokrąglenia poziomu o pół piksela. Przy tej samej wysokości różniło się 29 profili lewych i 686 prawych. Ograniczenie do lokalnego obrysu kosztuje 125 pierwszych miejsc względem całej pary.

Progi odmowy ustalaliśmy poza ocenianą grupą dokumentów w pięciu podziałach. Przy obecnym sąsiedzie model przyjął 512 propozycji, w tym 511 prawidłowych. W D053 po pasku 2 wybrał 18 zamiast 3. Prawidłowy był drugi. Dwa dopasowania do skanu oryginału różnią się o 8 pikseli w poziomie, więc nie oceniamy tu pojedynczej litery. Po usunięciu prawdziwego sąsiada z gotowych wyników model przyjął 12/1045 błędnych połączeń (1,15%). Cel do 1% pozostaje niespełniony. Ta kontrola nie odtwarza ponownie doboru okien z okrojonym zbiorem.

[Wyniki](metrics.csv) · [Porównania](changes.csv) · [Kontrola pikseli](control.json) · [Progi](thresholds.csv) · [Decyzje](decisions.csv) · [Audyt](audit.csv)

## Odtworzenie

Z katalogu repozytorium. Potrzebne są dane z S08i, S08k, S08l.1, S08l.2 i S09b. Katalog tmp09b zawiera D3.npz i D3_truth.npy. Katalog workL2 zawiera regions.csv i regions/. Wykonać na kopii roboczej, ponieważ ocena nadpisuje tabele. Przed uruchomieniem oceny porównać skróty z zapisanymi. Kopia pomiarów zawiera również run/scores.npz i key.csv.

```bash
mkdir -p tmp09d/run out09d
sha256sum -c docs/S09d/pre.sha256
python prepare_s09d.py archive8i.zip tmp09d
cp rank_s09d.py docs/S09b/weights.npz tmp09d/run/
(cd tmp09d/run && python rank_s09d.py ../anonymous weights.npz scores.npz && sha256sum scores.npz)
cat docs/S09d/predictions.sha256
python score_s09d.py tmp09d tmp09b
python control_s09d.py tmp09d tmp09b
python audit_s09d.py check tmp09d tmp09b
python audit_s09d.py render archive8i.zip raw8k ai8l tmp09d
sha256sum -c docs/S09d/darpa_pre.sha256
python paper_s09d.py workL2
sha256sum -c docs/S09d/darpa_frozen.sha256
python eval_paper_s09d.py workL2
python evidence_s09d.py workL2 tmp09d
python report_s09d.py tmp09d out09d
sha256sum -c docs/S09d/locked.sha256
python -m unittest discover
```

Obie próby są rozwojowe. Walidacja S10 na fizycznym koszu wielu stron z pełnym kluczem oraz zdjęcia A–B–A pozostają otwarte. Zachowujemy ręczne zatwierdzanie.
