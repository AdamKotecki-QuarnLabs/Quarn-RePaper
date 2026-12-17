# S09c.3 • Astra i Terra na jednym polskim dokumencie

17 grudnia 2026. Zadaliśmy dwa osobne pytania. Czy z wymieszanych ścinków da się wyodrębnić strony i złożyć dokument? Czy mając pięć wyrównanych propozycji, model wybierze prawidłowe połączenie lub wykryje brak? Drugi pomiar zakłada znajomość pozycji, której nie mamy w rzeczywistym koszu.

[Plan](protocol.md) · [Dane i ograniczenia](notes.md) · [Powtórzenie](replay.md) · [Wyniki](results.json) · [Sumy kontrolne](locked.sha256)

## E • 4312 ścinków dziesięciu stron

[Prompt](e_prompt.txt) · [Astra](astra_e.txt) · [Terra](terra_e.txt) · [Klucz do oceny](key.csv)

Astra oszacowała liczbę stron na około 11. W czterech grupach wskazała 64 z 4312 ścinków (1,48%). Grupa A to wyłącznie strona 1 (25 sztuk). Grupy B, C i D to wyłącznie strona 8 (18, 18 i 3 sztuki). To spójne fragmenty dwóch stron, które model rozdzielił na cztery grupy. Agent sam zaznaczył, że grupy mogą należeć do tej samej strony. Po wymaganym dopasowaniu jednej grupy do jednej odrębnej strony uzyskujemy 43/64. Pozostałe 21 to skutek rozbicia jednej strony. Nie ma ścinka z obcej strony wewnątrz żadnej z czterech grup. Dopasowanie pustych pozycji w macierzy jest arbitralne. Mediana 5000 losowych przetasowań etykiet wśród 64 ścinków to 25, środkowe 95% wyników mieści się w przedziale od 22 do 29. Pozostałych ośmiu stron agent nie wyodrębnił w żadnej grupie.

[Ocena połączeń](astra_pairs.csv). Astra wskazała 10 styków, z których 7 było poprawnych z obrotem i kierunkiem. Wszystkie cztery ocenione przez nią jako najpewniejsze były poprawne. Wśród sześciu mniej pewnych prawidłowe były trzy. Siedem trafień to 0,063% z 11 159 dostępnych styków. Wszystkie poprawne pary są pionowe. Model rozpoznał charakter dokumentu. Terra nie podała liczby stron, grup ani par. Żaden model nie odtworzył pełnej strony. Oba modele zadeklarowały obejrzenie 31 plansz. W trakcie pracy przypomniano Astrze o zwróceniu również wyniku częściowego po przeglądzie, bez podawania wskazówek.

## F • 40 ocen lokalnych

[Prompt](f_prompt.txt) · [Astra](astra_f.txt) · [Terra](terra_f.txt) · [Decyzje w każdym pytaniu](comparison.csv) · [Klucz z identyfikatorami](choices.csv) · [Kontrola obrazów](audit.json)

| Metoda | Przyjęte poprawne z 30 | Przyjęte błędne | Wykryte braki z 10 | Decyzje poprawne z 40 |
|---|---:|---:|---:|---:|
| GPT-6.3 Astra | 30 | 0 | 10 | 40 |
| GPT-6.1 Terra | 30 | 1 | 9 | 39 |
| Akceptacja przez oba modele | 30 | 0 | 10 | 40 |
| Terra i minimum różnicy jasności | 28 | 0 | 10 | 38 |

Oba modele wskazały właściwą literę w każdym z 30 pytań z prawdziwym sąsiadem. Prosta minimalizacja różnicy jasności po obu stronach znanej granicy trafiła 28 razy. Nie ma mechanizmu odmowy. W zadaniu 10 ścinek 3996 ze strony 3 miał właściwego sąsiada 4234, którego nie pokazano w piątce. Oba modele wybrały E (3623 ze strony 6) jako najbardziej prawdopodobne. Astra odmówiła połączenia, Terra zaakceptowała. W oryginale cięcie przechodzi przez wyraz „uporządkowania”. Jedna rozbieżność na 40 przykładów nie pozwala rozstrzygnąć przewagi. Nie mierzono ceny i czasu.

## C • kontrola z poprzedniego sprintu

Ten sam [prompt](../S09c2/c_prompt.txt) i 13 plansz, zweryfikowane sumy kontrolne. [Wynik Astry w S09c.2](../S09c2/README.md) to 787 prawidłowych decyzji na 801 przydziałów z 1231 możliwych. [Terra](terra_c.txt) nie określiła liczby stron ani nie przekazała podziału, więc nie wyliczamy trafności przypisań. Wskazała siedem fragmentów o podobnej grafice. Wszystkie pochodziły z D002. Nie wykonano drugiego etapu C dla Terry, ponieważ zabrakło przydziałów.

## Decyzja dla RePaper

Sprawdzić generowanie kandydatów i wyrównywanie bez klucza. Model może weryfikować krótką listę i odmówić połączenia. Nie zamykać ścinków w raz ustalonych grupach. Ważna miara kolejnej próby to częstość obecności prawdziwego sąsiada w pierwszej piątce wyszukanej bez oryginału, a następnie liczba błędnych połączeń po weryfikacji. Wcześniejszy priorytet S09d pozostaje w mocy. Do decyzji produktowej potrzeba również próby na rzeczywistych zdjęciach kosza z zachowanym oryginałem.
