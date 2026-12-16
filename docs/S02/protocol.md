# S02 • Plan przed uruchomieniem

- D2 (20 stron) stanowi próbę techniczną. D3 (100 stron) to ocena na osobnych dokumentach. Zamrażamy reguły przed obliczeniem wyników D3. Bez uczenia i bez wyboru stron na podstawie zawartości.
- Zachowujemy także puste paski. Strona i kierunek pionowy są znane. Paski mieszamy niezależnie dla każdej strony. Algorytm nie dostaje nazw, kolejności plików, oryginału ani indeksów. D1 nie ma masek.
- Jedna permutacja na stronę. Łączymy od najwyższej zgodności prawej i lewej krawędzi bez rozwidleń i cykli. Miara główna to suma poprawnych skierowanych połączeń podzielona przez sumę (liczba pasków − 1). Dla losowej permutacji n pasków wartość oczekiwana to 1/n. Osobno raportujemy całe strony.
- Porównujemy korelację położenia krawędzi z masek, korelację ciemności nadruku w pasie blisko krawędzi i średnią obu ocen. W każdym wariancie usuwamy wolne zmiany i szukamy najlepszego przesunięcia pionowego do 160 px. Kontrola kierunku liczy trafienia odwrócone. Niepewność różnic szacujemy przez losowanie całych stron ze zwracaniem.
- Sygnał w masce może wynikać z obróbki obrazu. Nie identyfikujemy urządzenia. Ani jeden parametr nie będzie dobierany na wynikach D3.
