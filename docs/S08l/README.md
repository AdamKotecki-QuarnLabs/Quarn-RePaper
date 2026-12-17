# S08l · Propozycje uzupełniania szczelin przez AI

> **Wynik wycofany.** Stwierdzono wybór błędnych fragmentów oryginału. Poniższe wyniki i procedura pozostają wyłącznie do odtworzenia historycznego eksperymentu. [Audyt S08l.1](../S08l1/README.md).

**17 grudnia 2026 · v0.9.11.** Na 20 stronach D2 zwykła sieć uzyskała F1 68,36%, dyfuzja 60,79%, a interpolacja 37,72%. Kolejność metod była taka sama na każdej stronie. Dyfuzja nie spełniła warunku dalszej próby z [protokołu](protocol.md). Dodała 28 499 ciemnych pikseli bez potwierdzenia wobec 3652 przy interpolacji. Zachowujemy S08i i oddzielne warstwy hipotez. Wynik nie świadczy o poprawności odczytu słów.

[Wyniki zbiorcze](summary.csv) · [Strony](pages.csv) · [Pokrycie](coverage.csv) · [Test masek](masks.csv) · [Porównania](bootstrap.csv) · [Dodatkowe progi](selective.csv) · [Wagi](weights.npz) · [Trening](training.json) · [Sumy predykcji](lock.json)

## Co faktycznie uzupełnialiśmy

Materiał to 2799 fizycznych pasków z [S08i](../S08i/README.md), znany pion i oddzielny komplet dla każdej strony. Po złożeniu pozostają wąskie szczeliny. Część może być skutkiem geometrii skanu, ułożenia papieru lub jakości dostarczonych masek. Nie wycinaliśmy materiału do treningu ani do testu. Wynik dotyczy przerw między paskami w gotowej mozaice. Nie badano brakujących pasków, rozległych ubytków ani poprawności całych znaków.

Z sum kontrolnych i przekształceń S08i odtworzyliśmy pokrycie. Sprawdziliśmy je też po ponownym wyznaczeniu obrotów bez zaokrąglania. Na wszystkich 120 stronach zgadzają się pole i nakładanie, a żaden piksel docelowy nie należy do zachowanego papieru. W oknach 32 × 32 z co najmniej 16 ciemnymi pikselami wybieramy wiersze z pojedynczą wewnętrzną przerwą 1–8 px. Wymagamy po 7 pikseli kontekstu z każdej strony i przynajmniej jednej wartości poniżej 180 w ich obrębie. Pomijamy krańce pasków. Maska ustala zakres możliwych zmian przed poznaniem wzorca.

## Model

D3 to 100 stron treningowych i 49 222 okna kandydujące. Do nauki wykorzystano 21 315 dopasowanych okien, 185 746 wierszy i 547 317 pikseli celu. Celem jest binarny nadruk ze skanu oryginału D3. D2 to 20 odrębnych stron do testu. Oba zbiory były znane z poprzednich badań. Ponowne uruchomienie predykcji D2 w katalogu z samymi danymi wejściowymi i wagami dało identyczne pliki.

Każda sieć ma 81 608 parametrów. Wejście zawiera jasność i maskę z otoczenia 7 × 20 pikseli, osiem flag długości, wektor ośmiu zmiennych i dwie współrzędne czasu. Warstwy 298 → 160 → 128 → 96 → 8 z aktywacją SiLU i funkcją straty entropii krzyżowej dla rzeczywistych luk. Obie sieci mają identyczne inicjalizacje i kolejność przykładów, 2400 kroków AdamW po 512 wierszy. Model bez dyfuzji dostaje stały czas i zerowy wektor.

W modelu warunkowym zaszumiamy wyłącznie wektor celu przy nauce. Stosujemy kosinusowy harmonogram szumu, przewidywanie czystego nadruku oraz 12 kroków odszumiania DDIM dla każdego z 8 losowych startów. Próg średniego wyniku to 0,5. Model działa wierszami z lokalnym kontekstem. Nie uwzględnia znaczenia tekstu i nie wytwarza całej strony. Interpolacja łączy liniowo jasność ostatniego i pierwszego zachowanego piksela po obu stronach przerwy.

## Pomiar i ograniczenia

Dopasowanie wzorców zaczyna się od globalnego przekształcenia z S08i. Lokalnie szukamy przesunięcia w zakresie ±24 px przez znormalizowane porównanie rozmytego nadruku wyłącznie na zachowanej części mozaiki. Przyjmujemy wynik ≥ 0,66, na obu połowach ≥ 0,52 i po co najmniej 12 ciemnych pikseli, wykluczamy maksimum na granicy poszukiwań. To przybliżony wzorzec. Lokalne przesunięcie, ziarnistość, ilustracje i różnice skanów wpływają na wynik. Pomiar obejmuje również elementy graficzne. Nie ma ręcznej transkrypcji.

Na D2 oceniono 5755 z 9542 okien i 215 178 z 352 263 możliwych pikseli. Odrzucono 3787 okien. W eksporcie warstwy zawierają także nieocenione propozycje, wyraźnie odróżnione od papieru. Pomiar w tabeli obejmuje tylko piksele ocenione.

| Metoda | Trafienia | Błędne dodatki | Pominięcia | Precyzja | Czułość | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Interpolacja | 25 123 | 3652 | 79 301 | 87,31% | 24,06% | 37,72% |
| Sieć bez dyfuzji | 74 869 | 39 751 | 29 555 | 65,32% | 71,70% | 68,36% |
| Dyfuzja | 58 047 | 28 499 | 46 377 | 67,07% | 55,59% | 60,79% |

Różnica F1 dyfuzji względem zwykłej sieci wynosi −7,57 p.p. Przedział 95% z 10 000 losowań całych stron ze zwracaniem wynosi od −8,74 do −6,45 p.p. To niepewność dla tych 20 stron przy ustalonych wagach. Na stykach zgodnych w S08i z numeracją i nadrukiem oraz z wynikiem obu połówek ≥ 0,70 pozostaje 156 920 pikseli. F1 wynosi odpowiednio 39,53%, 71,27% i 63,93% w kolejności tabeli.

Dodatkowa analiza po wynikach wymagała jednoczesnego wyniku ≥ 0,90 obu sieci. 137 z 139 ciemnych pikseli pasuje do wzorca, lecz pokrycie to tylko 0,13% z 104 424 ciemnych pikseli. Wartości sieci nie są skalibrowanymi poziomami pewności. Nie przyjmujemy tego progu jako rozwiązania. Następna próba ma ocenić całe połączenia kresek i odróżnić je od linii tabel przy możliwości pozostawienia luki.

## Odtworzenie

Środowisko S08i z torch 2.16.0+cpu. Dla atlasu potrzeba ReportLab i Inter z katalogu podanego w report_s08l.py. Pliki graficzne, oryginały, katalog roboczy i zawierający skany eksport pozostają lokalne. Szablon review.html wypełnia skrypt eksportujący. Użyj świeżego katalogu roboczego i zweryfikuj sumy przed oceną. Można pominąć trening, aby użyć wag z wydania. Inna wersja biblioteki obliczeniowej może dać inne sumy.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c docs/S08l/code.sha256
python freeze_s08i.py ../archive8i.zip ../raw8i 5
python gaps_s08l.py extract D3 ../archive8i.zip ../raw8i ../ai8l
python gaps_s08l.py extract D2 ../archive8i.zip ../raw8i ../ai8l
python gaps_s08l.py align D3 ../archive8i.zip ../raw8i ../ai8l
python diffusion_s08l.py train ../ai8l
python diffusion_s08l.py predict ../ai8l
sha256sum docs/S08l/lock.json
python gaps_s08l.py align D2 ../archive8i.zip ../raw8i ../ai8l
python audit_s08l.py ../ai8l
python check_s08l.py ../archive8i.zip ../ai8l
python -m unittest discover
mkdir -p ../final8l
python export_s08l.py ../ai8l ../raw8i ../final8l
python report_s08l.py ../ai8l ../final8l
```

Suma SHA-256 lock.json przed dopasowaniem D2 wynosi `0a4face1ae2c27348a4ebb680686f4e0a8ec5eb13ecdd98a1218e95e6781f0b6`.
