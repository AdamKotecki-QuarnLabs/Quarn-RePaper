# S10o — podział stron przed układaniem
18.12.2026 · v0.10.43. Nowe podobne strony C (64 ścinki, 8 braków, seed 20261230); A/B powtórzone teksty z nową symulacją, nie są pomiarem S10o.
## Protokół
Wejście: ranking kierunkowy S10b i OCR fragmentów, identyczne H/V w obu ramionach. Graf 1: krawędź wzajemnie w top3 kierunku/oponenta, waga maks. 2/(suma rang). Graf 2 rozszerza go o miękkie więzi łańcuchów cautious S10h (1.2/odległość na łańcuchu, także niebezpośredni sąsiedzi); graf 3 dodatkowo .35 podobieństwa trigramów OCR. Dla każdej wersji 8 startów zbalansowanego min-cut (1 spektralny, 7 losowych) oraz 2500 zamian na start, annealing; wybieramy najlepszą hipotezę rozłączną od wcześniejszych o ≥4 fragmenty modulo zamiana etykiet, fallback odmienna lub najlepsza jeśli brak. Znamy liczności 32+32 z protokołu, nie znamy przynależności. Trzy partycje zamrożone przed układaniem; ramię split (92) 4 niezależne starty w każdej, zamiany wyłącznie w obrębie strony; joint (91) 12 startów od losowych zbalansowanych układów, zamiany także między stronami (tylko rzeczywisty ścinek za ścinek). Obie 960 000 propozycji położenia (12×80 000), wspólny harmonogram temperatur i H/V. Liczba dopuszczonych zamian, koszt podziału, rzeczywisty czas różnią się; nie jest to porównanie całkowitego czasu CPU. Deduplikacja, do 12 układów OCR i identyczna reguła top3 S10l (93/94); dwaj świeży agenci oceniają tylko obrazy, losowe etykiety, brak klucza (95/96), izolacja proceduralna nie systemowa, nie konkretny Terra. Żadna pełna rekonstrukcja nie jest automatycznie akceptowana.
Osobna diagnostyka (97) po zamrożeniu układów i obu decyzji: zastosowanie prawdziwych etykiet stron z klucza, bez prawdziwych pozycji, 12 startów z tym samym budżetem układania. Nie jest konkurentem ślepym ani dowodem wyniku osiągalnego bez klucza. Pliki z przypisaniami klucza nie wchodzą do GitHub i pakietu pomiarów.

## Wynik C
Automatyczne partycje przed układaniem: 38/64, 34/64, 34/64 przypisań (po optymalnym przemianowaniu etykiet). 60 łańcuchów, tylko 3 wieloelementowe, zatem mało wsparcia dla grupowania. W każdym ramieniu 12 unikalnych układów, 12 OCR, 960 000 propozycji położeń; dopuszczonych zamian 840 816 (joint) i 924 155 (split).
| etap | liczba | max par/93 | max pozycji/64 | max przypisań stron/64 |
|---|---:|---:|---:|---:|
| Wspólne układanie (91) | 12 | 31 | 7 | 46 |
| Automatyczny podział (92) | 12 | 33 | 5 | 38 |
| Wspólne top3 (93) | 3 | 31 | 1 | 36 |
| Podział top3 (94) | 3 | 33 | 5 | 38 |
| Rzeczywisty podział, diagnostyka (97) | 12 | 53 | 21 | 64 |

Maksima względem klucza (oracle) osobne; mogą pochodzić z różnych układów. Diagnostyka 97 top1 wg geometrii: 50 par, 0 pozycji, 64 przypisań. Prawidłowa przynależność stron pomaga generacji, ale nie rozwiązuje automatycznej selekcji prawidłowych pozycji.
| wybór | pary/93 | poz./64 | przypisania stron/64 |
|---|---:|---:|---:|
| Joint top1 automatyczny | 30 | 1 | 34 |
| Split top1 automatyczny | 30 | 1 | 38 |
| Joint + agent (95) | 30 | 1 | 34 |
| Split + agent (96) | 31 | 0 | 34 |

Joint V>W>U, split U>W>V, oba niska do umiarkowanej pewność; wszystkie niekompletne. Oddzielny podział nie poprawił końcowego przypisania, traci 8 przypisań w maksimum generacji vs joint. Prawdziwy podział z klucza daje istotnie wyższe pokrycie na tej próbie (53 vs 33 pary), choć nie jest wynikiem osiągalnym samodzielnie. Pojedyncza cyfrowa grupa, osobni agenci, nie kalibracja statystyczna. Testy 451/451, PyTorch CPU.
## Decyzja
Bez promocji. S09i nadal referencja; S10d czeka na skany. S10p: osobno zmierzyć jakość predykcji przynależności do tej samej strony w rankingu styków (rozróżnić ten sam dokument od prawdziwego sąsiada); wyszukiwanie sygnału na oddzielnych syntetycznych zestawach treningowych, zamrożona ocena na nowych podobnych stronach i kontrola losowa. Zbadać klasyfikator PyTorch wykorzystujący wyłącznie cechy ścinków, styków i kontekstu, bez numerów/klucza/tekstów źródłowych jako wejścia; używać klucza wyłącznie do treningowych etykiet i finalnego pomiaru testowego. Wrócić do optymalizacji pozycji po poprawie podziału, nie porzucać dotychczasowego baseline. Cel i architektura nadrzędna bez zmian.
