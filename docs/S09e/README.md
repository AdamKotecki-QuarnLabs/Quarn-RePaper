# S09e • Wyszukiwanie sąsiada na krótkich bokach

17 grudnia 2026 · v0.10.9 · [Plan główny](protocol.md) · [Dodatkowe warianty po ocenie](extra.md) · [Kontrole](checks.md)

## Co sprawdziliśmy

Jedna fizycznie pocięta kartka w linie, DARPA Puzzle 1. Te same 189 obiektów co w [S09d](../S09d/README.md). Po wyprostowaniu długiej osi pozostaje nieznany zwrot. Program porównuje każdy z 378 końców ze wszystkimi 376 końcami innych obiektów. Używa wyłącznie obrazów. Program oceniający otwiera klucz po zapisaniu list. Pierwsze uruchomienie odtworzyło plik S09d soft.csv identycznie co do bajtu. Po zmianie numeracji i odwróceniu losowych ścinków na poziomie macierzy zachowano wszystkie 3660 pozycji na listach boków, wraz z ich rangami.

Wtórna ilustracja z [S08l.2](../S08l2/README.md) daje 64 przybliżone pozycje, z czego 61 należy do co najmniej jednej znanej pary. Dla 37, 107 i 168 nie mamy takiej pary. Klucz dotyczy głównie czytelnych fragmentów. Liczymy trafienie tylko przy prawidłowym numerze, boku i względnym obrocie. 39 styków na długich bokach oraz 27 na krótkich daje 132 kierunki wyszukiwania. Kierunki tego samego styku są zależne. Na tej podstawie nie wolno oceniać wszystkich nieznanych połączeń jako błędnych.

## Wynik

| Wariant | Krótki / 54 | Długi / 78 | Razem / 132 | Różne styki / 66 | Krótki przy 5 na bok / 54 |
|---|---:|---:|---:|---:|---:|
| S09d | 1 | 17 | 18 | 10 | 8 |
| Czwórki, główny test | 3 | 15 | 18 | 11 | 9 |
| Bez wzajemnego pierwszeństwa | 3 | 14 | 17 | 11 | 6 |
| Jeden wspólny sąsiad z boku | 1 | 17 | 18 | 10 | 10 |
| Czwórki i ochrona długich boków | 3 | 17 | 20 | 11 | 9 |
| Nowy pomiar papieru i ochrona | 8 | 17 | 25 | 14 | 20 |
| Pomiar papieru, ochrona i czwórki | 11 | 17 | 28 | 16 | 22 |

**Pierwotna próba nie osiągnęła celu.** Dwa dodatkowe trafienia krótkie wyparły dwa długie. W dalszej analizie pozostawiliśmy propozycje długich boków w dotychczasowych miejscach. Dodatkowo wykryliśmy zmianę sygnału po odróżnieniu tła od papieru i dokładniejszym pomiarze odległości między liniami kartki.

Wariant łączony uzyskał co najmniej jedno trafienie dla 25 z 61 ścinków wobec 15 z 61 w S09d. Każda lista zawiera pięć różnych numerów. Osiem ze 132 kierunków trafiło na pierwsze miejsce. Dwanaście z 16 odzyskanych styków wskazano w obie strony. Na krótkich bokach znaleziono siedem par, w tym cztery w obu kierunkach. Po wyłączeniu dwóch krótkich styków ze znanego przykładu z S08l.2 zostaje 9/50 wobec 1/50. Przy osobnych piątkach na cztery boki budżet rośnie do 20 propozycji, wynik to 43/132 kierunki i 24/66 różnych styków.

[Wyniki](metrics.csv) · [Kierunki](pairs.csv) · [Ścinki](pieces.csv) · [Wyjście wariantu automatycznego](auto.csv)

## Co wnosi kontekst

Dwa fragmenty A i B mogą do siebie pasować, jeżeli sąsiedzi C i D z tej samej strony również tworzą parę. Sumujemy przesunięcia w pionie, uwzględniając długość i zwrot. Błąd domknięcia ponad 32 piksele odrzuca tę podpowiedź. Obie pary boczne muszą być w pierwszej ósemce danego kierunku, jedna na pierwszym miejscu wzajemnie. Sprawdzamy po 32 najlepsze ustawienia krótkich końców z obu stron. Wsparcie daje premię do wyniku. Nie dokładamy fragmentów do strony.

Wariant łączony zyskał cztery kierunki i utracił jeden względem samego nowego pomiaru. Na 100 przetasowań bocznych dopasowań w dziesięciu grupach długości uzyskaliśmy 5–10 na 54. W rzeczywistym układzie 11. To kontrola rozwojowa po wyborze wariantu na tych danych. Nie jest niezależnym potwierdzeniem. W kluczu istnieje osiem możliwych czwórek i sześć trójek ze wspólnym bocznym sąsiadem. Żadna czwórka wspierająca trafienia krótkie na finalnej liście nie ma w całości potwierdzenia. Przykładowo 79 i 22 są zgodne z ilustracją, ale wsparcie zakłada 165 i 155 po prawej. Numeru 165 nie ma w kluczu, a 155 leży po lewej od 79. Takiej podpowiedzi nie można automatycznie zaakceptować.

[Wsparcie](support.csv) · [Kontrole](controls.csv) · [Szczegóły](combined_evidence.csv). W tabelach evidence indeksy a, b, c, d liczą skierowane końce od zera. Numer ścinka to dzielenie całkowite indeksu przez dwa plus jeden. Kolumny a i b opisują końce skierowane w dół przed złożeniem. Przy złożeniu odwracamy b. W support podano zwykłe numery w orientacji ilustracji.

## Odstęp linii papieru

Program szuka okresu w zakresie 80–165 pikseli z krokiem 0,25. Sumuje amplitudy sygnału barwy w środku ścinków. Wynik 123 px z całego skanu odtwarza listy wariantu łączonego. W pierwotnym pomiarze użyliśmy zakresu 111–132 px. Dla 100 losowań po 94 fragmenty okres wyniósł 122,25–123,75. W zależności od okresu na całym skanie odzyskano 5–13 kierunków krótkich. Nie wybieramy okresu według trafień. Wariant bez kontekstu z okresem 121 uzyskał 0/54, po wyłączeniu linii 6/54, z pełną maską zamiast krawędzi koloru 7/54. To kontrole pojedynczych elementów nowego pomiaru, a nie odtworzenie S09d.

[Okresy](periods.csv) · [Wrażliwość](sensitivity.csv). Wynik wymaga kontroli na papierze bez linii oraz nowym skanie. Nadal otwarte są zdjęcia A–B–A i niezależna walidacja S10. Automatyczne zatwierdzanie wyłączone.

## Powtórzenie

Na kopii repozytorium z danymi workL2 według S08l.2 (regions.csv oraz regions/). Wymagane NumPy, SciPy, Pillow, OpenCV, ReportLab i czcionki jak w S09d. Do testów regresji wystarczają dane repozytorium. Tabele są nadpisywane przez ponowny przebieg. Wersje bibliotek mogą zmienić zaokrąglenia.

```bash
mkdir -p tmp09e out09e
python context_s09e.py workL2 tmp09e
cmp tmp09e/replay.csv docs/S09d/soft.csv
python null_s09e.py tmp09e
python guard_s09e.py tmp09e
python color_s09e.py workL2 tmp09e
python check_s09e.py workL2 tmp09e
python pitch_s09e.py workL2 tmp09e
python sensitivity_s09e.py workL2 tmp09e
python eval_s09e.py
python evidence_s09e.py workL2 out09e
python report_s09e.py tmp09e out09e
cat docs/S09e/*.sha256 | sha256sum -c
python -m unittest discover
```
