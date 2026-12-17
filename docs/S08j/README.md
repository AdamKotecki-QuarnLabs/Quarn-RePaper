# S08j · Początek strony z szerokości fizycznych pasków

17 grudnia 2026 · v0.9.9

**Odrzucamy automatyczne przesuwanie początku według szerokości.** Gdyby zastosować regułę, liczba stron zgodnych z numeracją spadłaby ze 104 do 95. Zachowujemy wszystkie rekonstrukcje S08i. Wyniki poniżej są oceną propozycji zmiany kolejności.

[Plan](protocol.md) · [Wyniki](summary.csv) · [Ocena 120 stron](pages.csv) · [Proponowane zmiany](changes.csv) · [Pozycje prawidłowych odpowiedzi](rank.csv) · [Program](../../run_s08j.mjs)

## Dane i rozdzielenie etapów

Korzystamy z pomiarów 2799 fizycznych pasków z 20 stron D2 i 100 stron D3. Nie wygenerowano dokumentów, pasków ani braków. Z powodu niedostępności środowiska z surowymi skanami wykonaliśmy obliczenia bezpośrednio na [zamrożonym zapisie S08i](../S08i/frozen.json.gz). Nie renderowaliśmy nowych stron. To ponowne wykorzystanie znanego zbioru.

Do metody głównej trafiają wyłącznie listy szerokości w pikselach w kolejności nadanej przez S08i. Szerokość to mediana pomiarów z maski danego paska. Paski są przypisane do stron, pion jest znany. Dla każdej strony pomijamy ją samą w zbiorze porównawczym. Sprawdzamy wyłącznie przesuwanie całego ciągu bez odwracania kolejności. Reguła nie potrafi naprawić wewnętrznych zamian. Wynik nie dowodzi rozpoznawania noży ani konkretnej niszczarki.

Decyzje zapisano przed oceną według klucza. Kryterium główne to liczba naprawionych przesunięć i utraconych poprawnych stron. Dodatkowo odtwarzamy ocenę połączeń z zamrożonych współrzędnych nadruku w [oryginałach](../S08i/strips.csv). Wysokości służą wyłącznie ocenie odstępu. Dla nowego początku znika jeden styk i pojawia się połączenie dawnego końca z dawnym początkiem. Reguła S08i ocenia też odwróconą kolejność rozpoznanych pasków, nawet gdy pomiędzy nimi są paski nierozpoznane.

## Wynik główny

| Zbiór | Wcześniej zgodne | Propozycje zmian | Naprawione | Pogorszone | Zgodne po zmianie |
|---|---:|---:|---:|---:|---:|
| D2 | 19/20 | 6 | 0 | 6 | 13/20 |
| D3 | 85/100 | 3 | 0 | 3 | 82/100 |
| Łącznie | 104/120 | 9 | 0 | 9 | 95/120 |

Wszystkie osiem przesunięć występuje w D3. Pozostałe osiem stron niezgodnych z numeracją ma bardziej złożone różnice. Strona D3/D049 zachowuje status niezgodności z numeracją pomimo lokalnego wsparcia przez nadruk.

Łącznie zgodne z numeracją sąsiedztwa spadłyby z 2644 do 2635 na 2679. Według nadruku liczba zgodnych styków spadłaby z 1910 do 1906, rozbieżnych wzrosłaby z 14 do 16, nierozstrzygniętych z 755 do 757. Rozbieżności na poziomie całej strony wzrosłyby z 7 do 11. Nadruk wskazuje nowe odwrócenia na D2/D002, D003, D012 i D013. Na pozostałych pięciu zmienionych stronach zabrakło potwierdzenia błędu na podstawie nadruku. Wszystkie dziewięć regresji liczymy względem numeracji.

## Czy wystarczyłoby zmienić próg?

Po ujawnieniu klucza sprawdziliśmy pozycję prawidłowego początku w rankingu. Wygrywa tylko na D3/D074 i D096. Na D3/D035 paski 15–21 poprzedzają 1–14. Prawidłowy początek wymaga przeniesienia siedmiu pasków na koniec. Metoda ocenia jednak obecną granicę wyżej niż prawdziwą. Zmiana progu akceptacji nie naprawi pozostałych sześciu przypadków przy wyborze pierwszego kandydata.

| Wariant | Zmienione | Naprawione | Pogorszone | Zgodne z numeracją |
|---|---:|---:|---:|---:|
| S08i, bez zmian | 0 | 0 | 0 | 104 |
| Oba brzegi, główny | 9 | 0 | 9 | 95 |
| Oba brzegi, bez progów | 84 | 2 | 73 | 33 |
| Tylko początek | 1 | 0 | 1 | 103 |
| Tylko koniec | 8 | 0 | 8 | 96 |
| Granica względem wnętrza | 28 | 1 | 23 | 82 |
| Mało nadruku, ostrożnie | 3 | 0 | 3 | 101 |
| Mało nadruku, bez progów | 39 | 1 | 34 | 71 |

Ostatnie trzy warianty są eksploracyjne. [Typowość połączenia](joint.md) naprawia D3/D029. [Dostępność przedziałów nadruku](occupancy.md) bez progów naprawia D3/D028. Pomocnicza miara nadruku wykorzystuje obecność wpisów w dawnym raporcie dopasowań. Nie stanowi niezależnego pomiaru na samych skanach. Nie wprowadzamy żadnej z propozycji.

## Powtarzalność

Z katalogu głównego repozytorium polecenie `node run_s08j.mjs` (Node.js 18 lub nowszy) przelicza wyniki, uruchamia kontrole i porównuje cztery tabele z zapisanymi. Opcjonalny argument to katalog nowych wyników. Odtworzenie etapu nie wymaga pobierania obrazów. Kody metod w tabelach to kolejno base, main, free, head, tail, joint, sparse i loose. shift oznacza liczbę początkowych pasków przeniesionych na koniec, zero oznacza pozostawienie kolejności. W rank.csv kolumna better liczy kandydatów lepszych od poprawnego, a tied liczy kandydatów z identycznym wynikiem łącznie z poprawnym.

Obliczenia i kontrole wykonano w silniku JavaScript V8. Kontrole obejmują kompletność 120 stron, 2799 pasków, 2679 połączeń, zgodność z oceną S08i, wykluczenie strony ze zbioru odniesienia, odwracalność przesunięcia, niezależność od kolejności stron i bilans każdej propozycji. W tej sesji nie uruchomiono lokalnego polecenia Node.js ani wcześniejszej pełnej serii testów Pythona.

## S08k

Po odzyskaniu dostępu do skanów sprawdzimy ciągłość wierszy tekstu na obu końcach proponowanego połączenia i po wewnętrznych stronach pasków. Użyjemy wyłącznie fizycznych pasków D2 i D3. Przed otwarciem wzorców zapiszemy decyzje. Raport ma rozliczać również regresje. Pełne porównanie obrazów pozostaje wymagane dla zmienionych stron.
