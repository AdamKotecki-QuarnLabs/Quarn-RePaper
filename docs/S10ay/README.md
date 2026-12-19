# S10ay · nowy generator krótkich krawędzi · v0.10.79
19 grudnia 2026. Pilot, bez promocji.

## Protokół
3 realne zbiory DARPA, 369/1105/2315 fizycznych ścinków, 7578 orientacji. 19 par roboczych (38 zależnych kierunków), 9 par ostrzejszych (18 kierunków). Zachowano oryginalny zamrożony klucz S10ax. P2 ten sam BOX .5, P3/P4 skala 1. Porównanie z utrwalonym S10ax, identyczny budżet 32/200 orientacji dostarczonych do zamrożonego rankera S10aw; wyjście maks. 4/50 różnych ID, Top12/50 z tego samego budżetu 200. Równy budżet rankera, **nie równy koszt całkowity**: nowe metody sprawdzają przesunięcia w całej puli. Protokół zapisano przed uruchomieniem.

Trzy warianty: (1) shape: reszta różnicy współrzędnej brzegów po odjęciu średniego przesunięcia, gradient, lokalne głosy w tolerancji 3 px, informacja o zróżnicowaniu obrysu, pokrycie, szerokość; (2) paper: podobieństwo mediany RGB jasnych pikseli papieru i sygnał atramentu przy brzegu, pokrycie i szerokość; (3) fused: 0.70 shape + 0.30 paper, bez strojenia. Szukanie przesunięcia wokół środka ±24 px, stosunek ważnych szerokości .55–1.8 i wspólny obszar >=60% mniejszej szerokości, minimum 8 px. Wynik wstępny służy wyłącznie do wyboru krótkiej listy. Kontrola: ranking bezpośrednio na podstawie tych samych ocen zamiast zamrożonego rankera. Bez rejestracji, etykiet, partnerów albo współrzędnych klucza w scorerze. Korzenie odczytane z klucza; ocena po zapisaniu predykcji i SHA. Pomiar poprawności XY wg S10ax (10/15 px natywnych + orientacja).

## Wyniki
Format ID / ID+orientacja / ID+orientacja+XY.

| Klucz | Metoda (zamrożony ranker) | Top4 | Top12 | Top50 | Prawidłowa orientacja w puli 32/200 |
|---|---|---|---|---|---|
| 18 | S10ax | 1/0/0 | 1/0/0 | 4/2/2 | 0/3 |
| 18 | shape | 2/1/1 | 3/1/1 | 4/2/2 | 2/3 |
| 18 | paper | 0/0/0 | 3/3/3 | 6/5/5 | 1/7 |
| 18 | fused | 2/1/1 | 4/3/3 | 9/8/8 | 3/9 |
| 38 | S10ax | 1/0/0 | 2/1/0 | 7/5/2 | 2/9 |
| 38 | shape | 2/1/1 | 4/2/1 | 9/7/3 | 4/11 |
| 38 | paper | 0/0/0 | 4/4/4 | 8/6/6 | 1/12 |
| 38 | fused | 2/1/1 | 5/4/3 | 15/14/10 | 3/18 |

Bez zamrożonego rankera Top50 fused: 4/2/2 (18) i 7/3/2 (38); paper 2/1/0 (18), 4/2/1 (38); shape 4/2/2 (18), 9/5/2 (38). Korzyść pochodzi z kombinacji generowania i oceny lokalnej. Liczba wywołań 38 korzeni, 37.8 s end-to-end w tym I/O. Nie mierzono czasu bazowego w tym samym przebiegu.

| Zbiór | N ostrzejszy | S10ax Top50 XY | Fused Top50 XY | N wszystkie | S10ax XY | Fused XY |
|---|---:|---:|---:|---:|---:|---:|
| P2 | 2 | 0 | 1 | 12 | 0 | 2 |
| P3 | 10 | 1 | 6 | 12 | 1 | 6 |
| P4 | 6 | 1 | 1 | 14 | 1 | 2 |
| Razem | 18 | 2 | 8 | 38 | 2 | 10 |

W ostrzejszym kluczu 7 nowo trafionych kierunków, 1 utracony (P4 #7, kierunek odwrotny); w całym 9 nowych, 1 utracony. P4 1/6 poprawnych pozostaje problemem; największa poprawa P3. To wyniki częściowego klucza, nie pomiar precyzji, całej strony ani niezależnego transferu; kierunki nie są niezależnymi próbami.

## Kontrola referencji
Odzyskano oba brakujące pliki P2 i PDF Winning Teams; SHA256 zgodne z wcześniejszymi manifestami. Z PDF wyodrębniono jedynie stronę 5 (P4); P5 nie odczytano. Wygenerowano 19 plansz z dwoma obrazami odniesienia i fragmentami bez predykcji. Ten sam agent obejrzał wszystkie 9 ostrzejszych par: obie referencje zgodne wizualnie z pozycjami, z zastrzeżeniem rozdzielczości P2 i P4. Klucza nie zmieniono. To nie jest niezależna weryfikacja (recenzent zna wyniki; dwa obrazy tego samego dokumentu). Pozostałe 10 par dalej robocze. Zapisano źródłowe obrazy P2/P3/P4, skróty i plansze w paczce pomiarowej, aby uniknąć utraty danych w kolejnej sesji.

## Decyzja i następny krok
Nie promować; S10az: w równym 200-orientacyjnym budżecie połączyć stary i fused generator z ochroną dotychczasowych poprawnych hipotez oraz kontrolą P4, zmierzyć retencję i nowo pozyskane kierunki. Następnie dopiero pętla top3 i domykanie układów. P5 nieużyty, niezależna ocena i bramka S10d bez zmian. Audyt dryfu: cel/scope bez zmian, rekonstrukcja oparta na obrazie, nie generujemy brakującej treści.

## Reprodukcja
```bash
python generator_s10ay.py ../ay ../p2 ../p3 ../p4
# audit_s10ay.py uruchamiany z nadrzędnego katalogu (ścieżki wejściowe w skrypcie)
python current/audit_s10ay.py ay
python -m unittest test_s10ay test_s10ax -v
```
6/6 nowych, 11/11 nowych i poprzedniego sprintu; pełna próba 375 pozycji, 50 błędów importu (42 cv2, 8 torch), 325 pozycji bez błędów. Nie potwierdzono pełnej regresji 617. Nie zmieniano poprzednich algorytmów.
