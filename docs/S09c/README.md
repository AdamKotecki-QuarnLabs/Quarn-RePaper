# S09c • Długość krawędzi i odmowa połączenia

## Wynik

Na fizycznych paskach D3 sprawdziliśmy 1045 styków z 86 stron wybranych w S09a po kontroli względem oryginałów. Każdy pasek oceniano lokalnie wśród 14–27 kandydatów z tej samej strony po wyrównaniu S08i. Bez dodatkowego treningu. Dla każdej pary uśredniono surowe oceny trzech sieci S09b uczonych na fizycznych paskach D2. Stąd 56,65% przy jednym oknie, podczas gdy w S09b średnia z trzech osobnych wyników wyniosła 55,92%.

| Wariant bez zakłóceń | Pierwszy wybór | Poprawny w piątce | Przyjęte | Błędne wśród przyjętych | Przyjęte po ukryciu sąsiada |
|---|---:|---:|---:|---:|---:|
| 1 okno | 592 (56,65%) | 928 | 56 | 1 | 11 |
| 5 okien | 928 (88,80%) | 1028 | 370 | 1 | 9 |
| 5 okien i korekta pionu | 919 (87,94%) | 1029 | 321 | 0 | 10 |

W każdym wierszu jest 1045 pytań. Poszerzenie badanego odcinka z 59 do 295 rzędów zwiększyło wynik o 32,15 punktu procentowego (przedział 95% od 28,54 do 35,49 przy losowaniu stron). Poprawa na 77 stronach, pogorszenie na 4, bez zmiany na 5. W jednym pytaniu dostępne były cztery okna. Wariant pięciu okien przyjął 35,41% propozycji, z czego 369/370 poprawnie. Wstrzymał się w 675 przypadkach.

Brakujące sąsiedztwo sprawdzono w kontroli przez ukrycie poprawnej odpowiedzi po obliczeniu ocen. Nie symulowano nowej geometrii skanu. Przy przesunięciu odczytu o −3 albo +3 rzędy korekta pionu poprawiła pierwszy wybór odpowiednio o 7,08 i 3,16 punktu. Przy +3 i braku sąsiada po korekcie 11/1045 prób dało błędne wskazanie (1,05%). Próg kalibracyjny 1% nie jest gwarancją dla nowej strony. We wszystkich wariantach wymagamy ręcznego zatwierdzenia.

## Kontrola błędu

Jedyny błędny wybór po odmowach przy pięciu oknach bez korekty to D3/D077 na wysokości 2160. Z 22 kandydatów po pasku 7 wybrano 12, a prawidłowy pasek 8 był drugi. Kontrola S08l.1, okno 228, pozycja (622,2160). Niezależne dopasowanie otoczenia z lewej daje przesunięcie (22,9), z prawej (21,11). Oryginał pokazujemy po przesunięciu (22,10). Skrypt audit_s09c.py sprawdza adres, numerację i układ kandydatów. Szare pola poza papierem i separator są oznaczeniami podglądu. Obrazów nie uzupełniamy.

## Granice wniosku

Podział do kalibracji wykonano według dokumentów, w pięciu grupach. D3 znamy z wcześniejszych sprintów. Pionowe wyrównanie pochodzi z wcześniejszego składania całych pasków, co może pomagać prawdziwemu sąsiadowi. Wynik warunkowy nie mierzy zdolności samodzielnego odnalezienia położenia. Krótsze krawędzie ścinków krzyżowych mogą nie dostarczyć 25 mm sygnału. S09d ma sprawdzić, ile zysku zostaje przy niezależnym ustalaniu pionu. Pozostają otwarte S08l.3, próba fizyczna A–B–A oraz niezależna ocena S10.

[Plan](protocol.md) · [Wyniki](metrics.csv) · [Różnice](changes.csv) · [Progi](thresholds.csv) · [Decyzje](decisions.csv) · [Kontrola zdjęć](START.md)

W decisions.csv pred i key to indeksy w przetasowanym zbiorze od zera. Pozycja paska pos i miejsce rank są liczone od jednego. confidence to mniejsza z oceny zwycięzcy i przewagi nad drugim kandydatem. no_mate_confidence obliczamy po ukryciu sąsiada. Żadna z tych liczb nie jest prawdopodobieństwem.

## Odtworzenie

Pracować w nowej kopii repozytorium z materiałami i środowiskiem [S09b](../S09b/README.md). work09b zawiera pliki z extract_s09b.py oraz model_s09b.py rank. Do ilustracji potrzebne są również obrazy rekonstrukcji S08i (raw8k). Skrypt raportu odtwarza opis opublikowanego przebiegu, a dane liczbowe do ponownej analizy są w CSV. Archiwum kodu nie zawiera surowego korpusu. Ścieżki przykładowe.

```sh
sha256sum -c docs/S09c/locked.sha256
python -m unittest discover
mkdir work09c output09c
python profiles_s09c.py archive8i.zip ai8l work09c
python rank_s09c.py work09c work09b
python score_s09c.py work09c work09b
python audit_s09c.py archive8i.zip raw8k ai8l work09c/D077.png
python report_s09c.py archive8i.zip raw8k ai8l output09c
```

Dla kontroli zdjęć użyj [START.md](START.md) i [Stanowisko.md](../S09b/Stanowisko.md). Formularz grupuje wycinki w przemieszanej kolejności, bez pokazywania proponowanych par. Poprawność klucza zależy od niezależnego rozpoznania ścinków przez osobę opisującą. Program sprawdziliśmy cyfrowo. Wciąż brakuje serii zdjęć fizycznej partii i niezależnego klucza.
