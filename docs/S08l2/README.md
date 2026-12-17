# S08l.2 • Co wynika z położenia papieru?

17 grudnia 2026 · v0.9.13. Bez cyfrowego cięcia, generowania, uczenia ani zmiany rekonstrukcji S08i. [Plan](protocol.md) i [sumy kontrolne](locked.sha256).

## Fizyczne paski i oryginały DeepRec D2

Przesuwamy prawy pasek do pierwszego kontaktu obrysów. Każde miejsce sprawdzamy osobno. [Decyzje dla 9542 okien](moves.csv.gz) zapisano przed oceną, SHA-256 512ecf4492b4524d3170ca529eaab68085fba1c76ccf4adf62fa2be29d018b2c. Wykorzystano pozycje okien S08l bez dawnych etykiet. Pozycję każdego paska względem oryginału oszacowano niezależnie z otoczenia powyżej i poniżej badanego miejsca w S08l.1. Do pomiaru różnicy w poziomie dopuszczamy rozbieżności poziome, które wykluczały użycie wycinka do nauki znaku. Obie lokalizacje muszą przejść kontrolę wiarygodności i zgadzać się w pionie do 2 px. Dodatkowo wymagana zgodność sąsiedztwa według nadruku i numeracji w S08i.

| Wysokość odcinka | Oceniono | Przesunięto | Lepiej | Gorzej | Remis po ruchu | Średni błąd przed → po, px |
|---|---:|---:|---:|---:|---:|---:|
| 224 px, główny | 3457 | 662 | 660 | 2 | 0 | 2,602 → 2,176 |
| 32 px | 3457 | 1477 | 1433 | 23 | 21 | 2,602 → 1,588 |
| 512 px | 3417 | 300 | 300 | 0 | 0 | 2,576 → 2,413 |

Wynik główny poprawił się na każdej z 19 stron. Na przesuniętych miejscach błąd spadł z 5,103 do 2,879 px. Pogorszenia na D003/7 i D003/9 po 1 px. D002 posłużył do wyboru metody i jest poza tabelą. Okna mogą się nakładać. Krótszy odcinek pozwala na większe przesunięcie, lecz rośnie ryzyko kolizji poza nim. Nie można stosować tych ruchów niezależnie do całej strony. Pozostały odstęp nie dowodzi utraty papieru. [Wyniki stron](seat.csv) i [okien](cases.csv.gz).

## Fizyczne ścinki krzyżowe DARPA Puzzle 1

[Skan](https://raw.githubusercontent.com/mlepage/shredder-challenge/045ac1a519ecdcf320d416ed92019f2206a0716f/unshred/puzzle1/puzzle1_%281%20of%201%29_400dpi.png) jak w S01c. Z 219 obszarów odjęto 6 do kontroli i 24 nietypowe. Zostało 189. Autorzy publikacji podają 227 ścinków, więc segmentacja wymaga kontroli. [Rysunek 2, Zhang, Lai i Bächer 2012](https://cdn.aaai.org/ocs/ws/ws0889/5310-22738-1-PB.pdf) przedstawia wtórne złożenie. Spośród 100 obiektów z pismem 66 przekroczyło progi, 2 wykluczono przez konflikt. Pozostałe 64 lokalizacje dają przybliżony i niepełny punkt odniesienia. [Kryteria](validation.md), [pozycje](anchors.csv). Ocenę ogranicza wybór czytelnych obiektów i wykorzystanie pisma także w pomiarze pozycji.

| Sygnał | Wskazane pary w obu kierunkach | Pierwsze miejsce | W piątce | W dziesiątce |
|---|---:|---:|---:|---:|
| Krótki bok, obrys | 2 × 27 | 1 | 5 | 10 |
| Krótki bok, obrys i linie | 2 × 27 | 0 | 10 | 17 |
| Długi bok, z kontrolą wysokości | 2 × 39 | 2 | 9 | 12 |

Każdy krótki koniec ma 376 możliwych partnerów. Przy długich bokach 179 obiektów spełnia minimum długości 160 px. W 25/39 wskazanych parach przesunięcie mieści się w tolerancji 6 px ilustracji niezależnie od miejsca w rankingu. Zachowano pierwszą wersję i wyniki z oznaczeniem precheck. Po wykryciu braku wykluczenia obiektów krótszych niż 160 px poprawiono filtr. Liczby trafień w tabeli pozostały takie same. [Krótkie](pairs.csv) · [długie](lateral.csv) · [kryteria](long_plan.md).

### Cztery ścinki

[Hipoteza po obejrzeniu wyników](cycle_plan.md). Spośród 56 wzajemnych pierwszych wyborów w obu orientacjach (28 par fizycznych) tylko R064U–R015U można bezpośrednio odnaleźć w wykazie 39 układów w orientacji ilustracji. U oznacza pozycję po wyprostowaniu, D obrót o 180°. Oceniono [5151 wariantów](options.csv), po jednym [wyborze](cycles.csv) na każdy początek. Dla tej czwórki sprawdzenie dolnego styku zmienia wybór z R077D i R080U na R156D i R091U. Zajmowały miejsca 5 i 2 pod górnymi sąsiadami. Wynik zwycięzcy 0,4974, drugi 0,4856. Różnica nie jest miarą prawdopodobieństwa. Przewidywane przesunięcie dolnej pary −36 px, wybrane −40 px wobec −274 px bez ograniczenia. Po przeliczeniu −8,4 px na ilustracji wobec −10 px. Układ zgodny z ilustracją, jedna obserwacja wykorzystana do opracowania metody. Nie można na tej podstawie wyliczyć trafności. Wizualizacja dodatkowo dosuwa sztywne maski bez nakładania. Niezapełnione obszary pozostają widoczne.

## Dane do dalszych prac

[CCSD](http://web.archive.org/web/20170829205631/http://www.recod.ic.unicamp.br/~psaboia/CCSD.html) zawiera odnośnik do [CCSD_dataset.zip](http://www.recod.ic.unicamp.br/~psaboia/CCSD_dataset.zip). Ponowna kontrola 17 grudnia dała HTTP 404 po przekierowaniu na recod.ai, a API Wayback nie wykazało migawki ZIP. [Publikacja](https://www.ic.unicamp.br/~siome/papers/Saboia-CIARP-2014.pdf) opisuje 12 dokumentów. Brak danych do weryfikacji. Nie zaliczamy do wyników. Następny krok to niezależna weryfikacja układów i odrzucania niepewnych połączeń przed treningiem.

## Powtórzenie

Testy zapisanych wyników bez pobierania danych przez python -m unittest test_s08l2. Pełne przeliczenie w roboczej kopii wymaga archiwum DeepRec S08i, skanów rekonstrukcji i okien S08l oraz katalogu darpa z plikami darpa.png i hall.pdf z powyższych źródeł. Wykorzystane narzędzia to NumPy, OpenCV, SciPy, Pillow, Poppler i ReportLab z fontami Inter.

```sh
python seat_s08l2.py freeze archive8i.zip ai8l
python seat_s08l2.py assess
python -c "from check_s01c import split_sheet; from pathlib import Path; p=Path('darpa'); split_sheet(p/'darpa.png',p)"
python ends_s08l2.py darpa
pdfimages -f 3 -l 3 -png darpa/hall.pdf darpa/fig
python review_s08l2.py darpa
python sides_s08l2.py freeze darpa
python sides_s08l2.py assess
python cycle_s08l2.py darpa
mkdir -p output
python report_s08l2.py darpa archive8i.zip raw8k ai8l output
```
