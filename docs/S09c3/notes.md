# Jak czytać pomiar

Wejście E jest symulacją wspólnego cięcia dziesięciu kartek wirtualną niszczarką S09 4 × 38 mm, z kątem 0,35°. Dla każdego arkusza odrzucono 10 okruszków mniejszych niż 140 pikseli i niezależnie losowano dalsze braki z prawdopodobieństwem 5%. Z 4530 fragmentów wyjściowych pozostało 4312, w tym 2782 z co najmniej setką pikseli poniżej poziomu 150 w skali szarości. Numeracja i obrót 0° lub 180° są losowe. Elementy na planszach mają 57% rozmiaru liniowego. Dla każdej strony użyto tego samego wzoru cięcia. Symulacja nie zawiera szumu skanera ani cieni, nie wymaga segmentacji, nie ma rewersu, ma jeden format papieru.

E dotyczy całego kosza. Zmieniło się więcej niż podobieństwo druku względem C. Wzrosła liczba stron i fragmentów, zmieniła się skala obrazu, język, typ materiału oraz forma polecenia. Nie przypisujemy różnicy wyniku wyłącznie krojowi pisma. Procent trafności jest niezdefiniowany, kiedy model nie wskazał niczego. Wyniku dla kilku powiązanych fragmentów nie ekstrapolujemy na wszystkie ścinki.

W F algorytm zna prawdziwe miejsce cięcia, stronę i orientację każdego fragmentu. To ułatwienie służy wyłącznie wyizolowaniu oceny lokalnej. Do pytań wybrano 40 różnych, niepowtarzających się par pozycji z poziomym sąsiedztwem, po cztery dla każdej strony. Wymagano m.in. odpowiednio długiego styku, co najmniej pięciu ciemnych pikseli na samym brzegu lewego ścinka, ponad 100 ciemnych pikseli w prawym wycinku i co najmniej pięciu dostępnych zamienników ze złych stron. Algorytm wycina ze źródła obszar 78 × 168 pikseli przy styku i pokazuje go w dwukrotnym powiększeniu. Każdy wariant pokazuje ten sam lewy fragment oraz prawy wycięty z właściwej pozycji przestrzennej. Brakująca w 10 pytaniach odpowiedź to celowe wyłączenie z piątki. Prawdziwy ścinek nadal znajduje się w dużym koszu. W pozostałych 30 pytaniach właściwe połączenie odtwarza piksele oryginalnego PDF dokładnie.

W F model musi wybrać literę A–E i osobno podjąć decyzję o akceptacji. Właściwa decyzja to przyjęcie prawidłowej pary albo odmowa, gdy nie ma kandydatury prawidłowej. Sama trafność litery w obecności sąsiada nie sprawdza odporności na brak. Kontrola pikselowa liczy minimum średniej bezwzględnej różnicy szarości po obu stronach znanej granicy w 168 wierszach na oryginalnej rozdzielczości. Nie ma mechanizmu odmowy i porównujemy tylko wymuszony wybór. Wymaganie dodatkowej zgodności modelu z tą metodą odrzuca poprawne odpowiedzi 12 i 32. Warianty łączone są dodatkową analizą po próbie. Nie dopasowywano progu na odpowiedziach.

Audyt 200 wariantów po odczycie wynikowych plansz PNG odtworzył ich pochodzenie z PDF i masek ścinków. Każde z 30 poprawnych połączeń jest pikselowo identyczne z odpowiednim wycinkiem, a żadne z pozostałych 170 nie jest identyczne. Odpowiedzi pochodzą z pojedynczych sesji, bez wielokrotnych losowań modeli. Te same strony uczestniczą w wielu pytaniach, więc wyniki są powiązane. Nie szacujemy na tej podstawie niezawodności ani opłacalności w pracy produkcyjnej.

## Dodatkowa kontrola na wszystkich połączeniach poziomych

Po próbach wykonano [pomiar](slots.json) na wszystkich 7553 poziomych stykach z obecnym sąsiadem. Położenie, orientacja i kształt są znane, strona prawego ścinka jest ukryta przy wyborze. Kandydatami są obecne fragmenty z tej samej pozycji ze wszystkich stron. Algorytm oblicza bezwzględną różnicę jasności wzdłuż całej wspólnej granicy. Za trafienie uznaje wyłącznie jednoznaczne minimum. Pierwsza piątka wymaga, by najwyżej pięciu kandydatów osiągnęło wynik co najmniej tak dobry jak prawdziwy. Są to bezpośrednio sąsiadujące piksele PDF. W praktyce nie znamy tak dokładnego położenia.

| Ciemne piksele lewej krawędzi styku | Wszystkie styki | Jednoznaczne minimum | Trafione minimum | W pierwszej piątce |
|---|---:|---:|---:|---:|
| ≥5 | 4123 | 4094 | 3922 | 4104 |
| <5 | 3430 | 526 | 444 | 976 |
| Ogółem | 7553 | 4620 | 4366 | 5080 |

Przez lewą stronę styku rozumiemy ostatni piksel lewego ścinka. Gdy przynajmniej pięć takich pikseli miało jasność poniżej 150, trafień było 95,1%. Przy słabszym sygnale było ich 12,9%. Katalog pytań F celowo preferuje styki z drukiem. W tej dodatkowej kontroli zmieniają się też długość styku i liczba kandydatów. Nie porównujemy jej wyniku bezpośrednio z wynikami modeli. Odmowa przy braku sąsiada nie jest tu mierzona.
