# S08g • Plan przed oceną nowych ubytków

17 grudnia 2026. Punktem odniesienia jest niezmieniony S08c. Stosujemy kontrolę gotowych grup. Nie zmieniamy składu puli, położenia pozostałych ścinków ani orientacji. Reguła dostaje wyłącznie obrazy oraz wynik złożenia. Źródła i prawidłowe położenia służą ocenie po decyzji.

## Reguły wybrane na znanych przypadkach

- Brzeg. Po pominięciu czterech skrajnych linii co najmniej połowa głębokości ścinka od strony styku powinna być prawie pusta po obu stronach (mniej niż 0,1% pikseli ciemniejszych niż 160). Na co najmniej jednej stronie minimum 70% ostatniej linii ma jasność poniżej 239. To poszlaka zacienienia brzegu na białym tle. Osobno mierzymy zdolność rozpoznania zewnętrznych krawędzi wśród wszystkich boków ścinków, również poza połączeniami.
- Tabela. Szukamy równoległych do styku linii zajmujących przynajmniej 75% szerokości, ciemniejszych niż 128. Wymagamy po obu stronach styku co najmniej dwóch linii i łącznie przynajmniej pięciu. Odległości wewnętrzne muszą być zgodne z medianą w granicach 10% lub dwóch pikseli. Odrzucamy odstęp na styku wykraczający poza tę tolerancję na dowolnej stronie. Pomijamy linie dochodzące do samego cięcia, gdzie jedna gruba kreska mogłaby być policzona podwójnie.
- Wariant główny łączy oba sygnały. Porównujemy też każdy osobno. Po usunięciu wskazanych styków grupę rozdzielamy na spójne części. Jeśli zostaje droga okrężna, kontakt pozostaje widoczny i liczymy go jako zachowany. Rejestrujemy rzeczywiste zmiany, także liczbę ścinków w bezbłędnych grupach liczących co najmniej cztery elementy.

## Dane i kryteria

Kontrola odtworzenia obejmuje obie pule D2 w losowaniach 1, 11 i 21 z S08e, parę D3 od skanu 97 w losowaniu 10 oraz pięć pul jednego wzoru z S08f w losowaniu 100. Weryfikujemy liczniki i współrzędne obcych styków. Do wyboru sygnałów oglądaliśmy błąd D2 z próby 21 oraz obie grupy formularzy. Wyniki kontroli raportujemy oddzielnie.

Właściwy test obejmuje nowe losowania usunięcia 21 z 209 ścinków na każdej kartce. W D2 bierzemy obie stałe pule po pięć kartek, losowania 200–231. W D3 wszystkie 100 skanów w kolejnych pulach po pięć kartek, losowania 200–204. Na znanych formularzach używamy pięciu pul tego samego wzoru w losowaniach 200–209. Na 25 nowych wypełnieniach tych samych wzorów (numery kopii 5–9) używamy pięciu pul i losowań 210–219. Powtórzenie błędu na tej samej parze w tym samym miejscu liczymy również jako jedną lokalizację. Nowe ubytki nie tworzą nowych dokumentów.

Warunkiem rekomendacji do dalszego użycia jest usunięcie co najmniej połowy różnych obcych styków (bez pozostawienia powtórzeń danego styku) przy zachowaniu co najmniej 99% poprawnych styków oraz 99% ścinków w czystych grupach 4+ w każdym bloku. Wymagamy co najmniej pięciu różnych błędnie połączonych par kartek zarówno na skanach łącznie, jak i w nowych wypełnieniach. Mniejsza liczba par daje wynik opisowy. Próg dotyczy dalszej walidacji, bez automatycznego zatwierdzania rekonstrukcji.
