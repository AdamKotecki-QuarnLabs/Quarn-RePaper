# Odtworzenie oceny

Wymagane dane jak w [S08l.2](../S08l2/README.md) i [S09](../S09/README.md). Katalog darpa zawiera regions.csv i regions/*.png utworzone przez darpa_s03.py. Biblioteki z tych sprintów uzupełnić o scikit-learn i threadpoolctl. Użyto katalogu Inter jak w blind_s09c1.py. Skrypty uruchamiać w kopii repozytorium. Zapisane odpowiedzi odtwarzają pomiar jednej sesji. Nowa sesja modelu może dać inne odpowiedzi.

```sh
sha256sum -c docs/S09c2/locked.sha256
python -m unittest test_s09c2
mkdir trial work output
python plates_s09c2.py trial darpa archive8i.zip
python basket_s09c2.py trial/puzzle_c trial/basket_groups
python score_s09c2.py trial
python style_s09c2.py trial/puzzle_c
python compare_s09c2.py
python mass_s09c2.py archive8i.zip
python hole_s09c2.py archive8i.zip work
python maps_s09c2.py archive8i.zip work
python summary_s09c2.py work output
python report_s09c2.py work trial output
```

Skrypty testowe A, B i C oczekują tej samej wersji danych. Numery w odpowiedziach pochodzą z plansz, nie z korpusu. Znak minus wskazuje obrót o 180°. Oceniane są pary w wierszach X i Y. W CSV kolumna turns daje dwie cyfry odwrócenia lewej i prawej lub górnej i dolnej części. Pole in_key mówi tylko, że znamy położenia obu obiektów. Pole pair wymaga bezpośredniego sąsiedztwa we właściwym kierunku, a oriented także poprawnego obrotu obu fragmentów. Dla A pole far jest dodatkową diagnostyką dużej rozbieżności z ilustracją, bez roli w głównym wyniku. Nie przeliczamy niepełnego klucza A na precyzję wszystkich proponowanych par.

Plansze do niezależnego testu przekazywać bez kluczy, opisów, odpowiedzi ani innych prób. Dla grup C z nowej odpowiedzi wygenerować oddzielne plansze, zachowując znaki i numery. Przed etapem drugim nie podawać modelowi wyniku, liczby prawdziwych stron ani poprawionych grup. Przy replikacji użyć lokalnych ścieżek zamiast tych z zarejestrowanych poleceń.
