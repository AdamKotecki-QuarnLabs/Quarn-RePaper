# S10bb · pilotaż absolutnej rejestracji P5 · v0.10.82
19 grudnia 2026. Wynik przygotowawczy, bez promocji i bez predykcji P5.

## Metoda
Niezmienione hashe protokołu, modelu i runnera S10ba; CSV puli, 80/80 użytych PNG i 6/6 obrazów odniesienia zgodne z manifestami. Z losowej permutacji 6233 nieoznaczonych regionów (seed 51082) wybrano pierwszych 80 o energii pisma >=100 i wysokości >=50 px. Przed obliczeniem wybrano szeroką siatkę skali .240–.440 co .025, 2 orientacje i wszystkie trzy strony; obraz referencyjny zmniejszony do .60. Każdy częściowy obraz rekonstrukcji sprowadzony do współrzędnych oryginału zamrożoną transformacją S10ba (strona 2 ma odwróconą orientację). Dopasowania wykonywane osobno, maskowane NCC pisma i wewnętrzna maska ścinka (erozja 5 px); minimalne pokrycie papierem 82%. Maksima przestrzenne z deduplikacją (10/18 px); akceptacja wymaga dwóch kandydatów na widok, best >=.62, margines >=.035, zgodną stronę i orientację oraz odległość <=12 px. Nie użyto generatora par ani żadnych danych z jego predykcji. Próg pokrycia, próba oraz raster są decyzjami pilotażu, nie parametrami modelu. Położenia są siatką z krokiem 1/.60 px; błąd zero nie oznacza idealnej lokalizacji.
 
## Wynik
| Etap | Ścinki |
|---|---:|
| Próba |80|
| Zgodność najlepszej strony i orientacji |15|
| Ponadto pozycja <=12 px|6|
| Ponadto progi wyniku i marginesu|3|
Wszystkie trzy na stronie 1: uzyskano skale .340, .340, .315 w obu widokach; NCC oryginał .895–.937, rekonstrukcja .921–.952. Przesunięcie pomiędzy oszacowaniami obu referencji 0 px w siatce pilotażu. Na planszy kontrolnej pismo wygląda spójnie we wszystkich trzech pozycjach; sprawdzenie własne, nie niezależny recenzent. Położenia nie są sąsiednimi stykami. Rozkład najlepszych skal dla całej próby jest silnie obciążony ku małym skalom (52/80 oryginał .240/.265), zatem maksimum pojedynczego dopasowania nie jest wiarygodnym estymatorem skali. Brak wyniku kalibracji dla stron 2/3. Nie jest to precyzja, recall, ani wynik modelu rekonstrukcji.
 
## Decyzja
NIE zatwierdzono absolutnej skali wszystkich stron, nie powstał klucz par ani predykcje. Nie uruchamiamy S10bc. Następny S10bb2: niezależny od predykcji kalibrator na większej próbie oraz pełna rozdzielczość wokół orientacyjnego przedziału .315–.340, przy utrzymaniu szerokiej kontroli alternatywnych skal i osobna kalibracja każdej strony. Przyspieszyć przez filtrowanie obszarów pisma i dwustopniowe dopasowanie, z kontrolą utraty prawdziwych lokalizacji na próbie kalibracyjnej; sprawdzić maski papieru i ograniczenie geometrii grup. Potem budowa klucza S10ax i niezależna weryfikacja. Bramka S10ba: >=20 ścisłych par z >=2 grup, bez zmian. Brak uprawnionej promocji.
 
## Testy
PyTorch 2.6.0+cpu zainstalowany w środowisku użytkownika (import, tensor i gradient sprawdzone). OpenCV 5.1.0.95 w /tmp/repaper-deps. Pełna regresja przed sprintem 632/632, teraz 641/641 w 12.380 s, 9 nowych. Ostrzeżenia ResourceWarning i fork nie powodują błędów. Różnica względem wcześniejszej liczby odkrytych testów obejmuje moduły uprzednio niedostępne bez torch. Audyt dryfu: zakres rekonstrukcji z dowodami, brak generowania brakującego tekstu, model i progi transferu bez zmian.

## Reprodukcja
```bash
PYTHONPATH=/tmp/repaper-deps python current/register_s10bb.py ba/p5 ba/ref ba/reference_calibration.json bb --n 80
python current/report_s10bb.py bb ba/p5 ba/ref bb/summary.json output/RePaper_S10bb_kalibracja.png
cd current && PYTHONPATH=/tmp/repaper-deps OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 python -m unittest discover
```
