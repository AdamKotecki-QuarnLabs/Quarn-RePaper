# S10au · adaptacyjny przydział kandydatów
18 grudnia 2026 · v0.10.75 · pilot rozwojowy, bez promocji.

## Protokół
Każdy fizyczny partner ma jedną orientację i najwyżej trzy przesunięcia z gałęzi, która jako pierwsza go zgłosiła. Maks. 200 partnerów, 600 hipotez. Dwie gałęzie (color S10as, surowe vote S10at) wyliczone na wszystkich fizycznych kandydatach, korzenie wybrane wcześniej na potrzeby częściowej referencji. Zrównujemy koszt dalszej oceny, nie koszt obliczenia obu generatorów. Udziały vote: 0/25/50/75/100%. Przeplatamy listy proporcjonalnie, deduplikujemy fizyczne ID, bez ponownego użycia obu zestawów przesunięć. 

12 cech obserwowalnych: średni atrament, liczba zdarzeń na rząd, względny kolor, nachylenie, zmienność odstępów, autokorelacja (zakres od 8 do 99 px i ograniczenie długości), średnia waga zdarzeń, względne spadki punktacji top1→10 i top1→50 dla każdej gałęzi oraz przecięcie top50. Bez ID zbioru. Cechy zamrożone przed oceną, bez klucza partnerów. Regresja grzbietowa alpha=20 przewiduje użyteczność każdego udziału (średnia w top50/100/200: trafny ID pół punktu, z rzeczywiście wybraną orientacją i poprawnym przesunięciem pełny punkt); uśredniono etykiety dla wspólnych korzeni. Każdy fold trenuje na dwóch zbiorach i ocenia trzeci. Baseline stały udział wybrany na dwóch zbiorach treningowych. Wszystkie P2/P3/P4 pozostają rozwojowe w kontekście całego projektu; nie deklarujemy niezależnego testu końcowego. P5 nie został odczytany ani oceniony, bo bramka rozwojowa nie została spełniona.

## Wynik przy 200 ID
Komórki ID / wybrana orientacja + dowolny z trzech lagów / wybrana orientacja i pierwszy lag. Liczby kierunków 42/30/44.

| Udział vote | P2 | P3 | P4 |
|---|---|---|---|
| 0% | 41/30/26 | 27/24/20 | 9/5/3 |
| 25% | 40/29/25 | 27/22/18 | 12/5/3 |
| 50% | 39/25/21 | 26/19/15 | 13/5/3 |
| 75% | 37/21/18 | 26/18/11 | 14/5/3 |
| 100% | 35/15/12 | 23/8/2 | 17/6/4 |
| Stały z treningu | 41/30/26 | 27/22/18 | 9/5/3 |
| Adaptacyjny | 38/25/23 | 25/20/15 | 10/5/3 |
| Oracle udziału (retrospektywny) | 41/31/26 | 27/24/19 | 20/8/6 |

Rzeczywiste ID+orientacja+lag wśród 200: color 59/116, adaptacyjny 50/116, stały treningowy 57/116; top12 odpowiednio 25/116 i 21/116. Oracle udziału optymalizuje ustaloną użyteczność (nie sam wynik top200), 63/116. Rozkład wybranych udziałów P2 [6,24,0,7,4], P3 [9,0,16,0,4], P4 [42,1,0,0,0]. Model nauczony tylko na P2/P3 praktycznie nie wybiera vote na P4. 

Diagnostyka rozbieżności: w S10at metryka aligned_pool sprawdzała poprawną orientację znanej pary, nawet gdy inna orientacja wygrała ranking ID. S10au mierzy rzeczywiście wybraną orientację. P4 color: 9 ID → 7 przy znanej orientacji → 5 realnie wybranych; vote: 17 → 13 → 6. Dodatkowe propozycje ID są dostępne, ale orientacja/lag to osobny problem. P2 color 41→36→30, P3 27→27→24. 

Decyzja: nie promować routera. Następny S10av: porównać alokację maks. 3 hipotez między obiema orientacjami i przesunięciami oraz sprawdzanie lokalnego obrysu/atramentu; wciąż identyczny budżet 600 hipotez i osobna miara ID. P5 tylko po spełnieniu bramki rozwojowej. Audyt dryfu: zakres zgodny (weryfikowalna rekonstrukcja fizycznych styków); nie przypisujemy brakującego tekstu.

## Reprodukcja
```bash
python router_s10au.py p2 ../al ../as/p2 ../at/p2 ../au/p2
python router_s10au.py p3 ../am/p3 ../as/p3 ../at/p3 ../au/p3
python router_s10au.py p4 ../aq/p4 ../as/p4 ../at/p4 ../au/p4
python evaluate_s10au.py .. ../au
python -m unittest discover
```
596/596 testów, 6 nowych. Pełne wyniki, wektory cech, modele foldów oraz zamrożone skróty w paczce pomiarowej. 
