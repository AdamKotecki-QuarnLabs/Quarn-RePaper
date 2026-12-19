# S10bb9 — kontrola klucza położeń
19.12.2026 · v0.10.90 · kontrola techniczna, blok walidacji fizycznej pozostaje.

## Cel
W S10bb8 powstała kontrola strukturalna nowych zbiorów. Dodano oddzielny audyt prywatnego klucza: zgodność obrazu ścinka z oryginałem w zadanej transformacji, pokrycie maski, kolizje masek i obustronne wsparcie kontaktu. Nie jest to algorytm predykcyjny. Raport nie może być dostępny dla predykcji, nie zmienia klucza automatycznie. Żadna etykieta nie powstaje wyłącznie na podstawie tych metryk.

## Próba i pomiary
Przed próbą zapisano [protokół](protocol.json). Źródło: Saboia i in., CCSD, publiczny [PDF](https://www.ic.unicamp.br/~siome/papers/Saboia-CIARP-2014.pdf), SHA256 27a2d2f8359f9c5c6a803d416af89d646e2d4476fc6b2951fa6ccd827f7cb529. Dwa osadzone obrazy z PDF str. 3: binarna maska i RGB, oba 351×244. Osiem komponentów fizycznych ścinków pokazanych w publikacji. Kontrola techniczna polega na porównaniu wyciętego regionu z tym samym rastrem, nie z niezależnym skanem oryginału. Nie ma klucza sąsiadów. Dla każdej maski erozja 1 px, porównanie RGB w pikselach wewnętrznych w obrębie referencji, MAE w zakresie [0,1] (średni bezwzględny błąd koloru); dodatkowo korelacja jasności NCC i udział próbek wewnątrz referencji.

| Rodzaj | Liczba | MAE > 0 | MAE mediana | MAE min–max | Mediana NCC | Niepełne pokrycie |
|---|---:|---:|---:|---:|---:|---:|
| Dokładne wklejenie | 8 | 0 | 0 | 0–0 | 1 | 0 |
| Przesunięcia ±6, ±12 px w obu osiach | 64 | 64 | .1608 | .0269–.2417 | .1213 | 9 |
| Obrót 180° | 8 | 8 | .1636 | .0616–.2397 | −.0734 | 0 |
| Podstawienie innego ID | 56 | 56 | .1692 | .0367–.2278 | −.0195 | 8 |

Wszystkie 128 kontrolowanych modyfikacji zmieniło MAE z zera. To oczekiwany wynik techniczny na tym samym obrazie, nie czułość audytu w realnych skanach. Nie kalibrowano progu, nie liczono 128 jako niezależnych próbek: pochodzą z ośmiu fragmentów, jednej ilustracji. Wynik powtórzony bajt w bajt. Surowe wyniki: [results.json](results.json), skrypt [run_montage.py](run_montage.py), źródłowe obrazy nie są redystrybuowane. Uruchomienie z katalogu repo: PYTHONPATH=. python docs/S10bb9/run_montage.py MASK.png RGB.png wyniki.json.

## Audyt nowego zbioru
python audit_intake_s10bb9.py PRIVATE_ROOT MANIFEST.json KEY.json PRIVATE_REPORT.json

Bramka S10bb8 poprzedza audyt. Przekształcenia z klucza mapują maski do układu strony; sweep po prostokątach ogranicza porównania par do lokalnie bliskich masek. Raport wskazuje udział maski poza stroną, liczbę wspólnych pikseli i kolizję względem mniejszej maski, liczbę pikseli konturów każdego fragmentu oddalonych od drugiego konturu o maks. 2 piksele strony. Sugestia kontaktu wymaga min. 5 pikseli wsparcia po każdej stronie (diagnostyczne domyślne wartości, nie progi akceptacji). Odrębnie brak bliskości deklarowanych par. Parametry zależą od rozdzielczości, szerokości cięcia, skanera; biel bez tekstury może nie dostarczyć informacji, NCC wówczas null. Audyt nie gwarantuje kompletności grafu i nie zastępuje niezależnego przeglądu obrazów. Dane i klucz muszą pozostać w środowisku prywatnym. Nie testowano jeszcze na rzeczywistym nowym komplecie.

## Pozyskanie materiału
Dodatkowa kwerenda DARPA wskazała publiczną [planszę rozwiązania P2](https://commons.wikimedia.org/wiki/File:Puzzle2_Solution_DARPA.png) oraz [opis uczestnika](https://www.johnculp.net/sc/sc.html); brak nowego kompletnego niezależnie zweryfikowanego klucza fragmentów w tych źródłach. Nie traktujemy ich jako nowych danych. Kontakt CCSD i LSU pozostaje w przygotowanych draftach S10bb8; wiadomości nie zostały wysłane. **0 nowych dopuszczonych fizycznych stron, 0 nowych par.**

## Regresja i dryf
11 nowych testów (w tym syntetyczne kontrole kontaktu, kolizji, narożnika i integracji z bramką strukturalną). Pełna regresja: 704/704. Wszystkie SHA zamrożonego modelu, runnera i protokołu P5 zgodne. P5 bez predykcji, bez zmian klucza; brak strojenia P2–P4, brak promocji. Cel/architektura/bramki S10bc/S10d niezmienione. Następny krok: dostęp do CCSD/LSU albo fizyczna kontrolowana próba, pełny klucz i audyt na rozłącznym materiale. Nie zwiększać liczby sprintów strojenia na starych danych bez nowej informacji.
