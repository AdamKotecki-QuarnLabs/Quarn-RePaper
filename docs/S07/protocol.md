# S07 • Protokół przed oceną dopasowań

16.12.2026. Znane są wymiary, przykład pierwszych 24 par i zgodność dwóch rozwiązań konkursowych po jednej korekcie. Jeden dokument CUMCM 2013 B z załącznika 5, 11 × 19 fragmentów po 72 × 180 pikseli. Obrazy w pionie, bez dodatkowych obrotów. Nazwy a i b podają parę, nie gwarantują wspólnego awersu. Przy zmianie strony odwracamy kolejność kolumn, kierunek pionowy pozostaje. Awersem nazywamy stronę z tablicy 3 pracy B-814. Nie uczymy parametrów na tej kartce.

## Pytanie główne

Czy średnia dwóch kosztów dopasowania poprawia trafność pierwszego wyboru względem lepszej strony na tych samych fizycznych stykach? Główny wariant zakłada podaną przynależność obrazów do stron, bez położenia. Badamy wszystkie 198 prawych i 190 dolnych sąsiedztw na awersie, odpowiednio lewe i dolne na rewersie. Dla każdego pytania jest 208 kandydatów. Liczymy trafienia pierwszego miejsca, pierwszej piątki i liczbę remisów minimum, osobno według osi i łącznie, przy stałej anonimowej kolejności. Rozliczamy naprawione i utracone trafienia względem lepszej strony w sumie. Kryterium dodatniego wyniku na tej kartce to więcej trafień pierwszego miejsca niż na każdej stronie osobno, bez spadku względem lepszej z nich na którejkolwiek osi. Brak wnioskowania populacyjnego z jednej kartki.

## Reguły i kontrole

- Koszt to średni błąd bezwzględny na stykających się liniach pikseli, intensywności w [0,1]. Wynik wspólny to średnia obu kosztów z równą wagą. Dla identycznych wartości obowiązuje porządek po przetasowaniu z ziarnem 20261216. Klucz służy wyłącznie do przygotowania strony w próbie warunkowej i do pomiaru.
- W trudniejszym wariancie wejście zawiera anonimowe pary, z losową kolejnością stron w każdej parze. Liczymy koszty dla wszystkich 418 obrazów, bez znajomości przypisania do awersu. Wykluczamy oba obrazy bieżącego fragmentu. Oceniamy te same 388 pytań, wymagając właściwego fragmentu i właściwej strony wśród 416 kandydatów. Sprawdzamy też odsetek poprawnych identyfikatorów bez wymagania strony.
- Przetasowanie rewersów między ścinkami, 500 prób. Dodatkowo oceniamy styki, na których na jednej stronie obie skrajne linie nie zawierają ciemnego piksela poniżej 128, i styki puste na obu stronach. Informacji o pustym prawdziwym styku nie podajemy algorytmowi.
- Weryfikujemy pełny zestaw, spójność plików z drugą kopią, lustrzane ułożenie, parę 001 i przydatność klucza. Rozróżniamy wynik lokalny od wspólnego składania. Ewentualne dalsze warianty na tym samym dokumencie pozostają eksploracyjne. Test dotyczy informacji obrazu i parowania stron. Nie zakłada fizycznego cięcia ani identyfikacji maszyny.
