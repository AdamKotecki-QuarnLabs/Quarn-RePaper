# Plan badań • v0.8.0

| Etap | Pytanie rozstrzygające | Oczekiwany rezultat |
|---|---|---|
| S00 · zamknięty | Co już opublikowano i jakie porównania są konieczne? | Przegląd, lista zastrzeżeń i wniosek o potrzebie próby fizycznej. |
| S01 · część cyfrowa gotowa | Czy możemy zmierzyć efekt na prawdziwych ścinkach? | Generator ze znanym ułożeniem, protokół małej próby fizycznej i kontrola przecieków informacji. |
| S01b · próba odłożona | Czy zakodowany rewers pozwala odzyskać położenie po fizycznym cięciu? | [Próby cyfrowe](docs/S01b/README.md) wykonano. Do sprawdzenia pozostaje pierwszy skan i powtarzalność po obrocie. |
| S01c · zamknięty | Czy istnieją dane do pracy bez własnej niszczarki? | [Paski, skany i maski](docs/S01c/README.md) z kontrolą integralności. |
| S02 · zamknięty | Jak skuteczna jest prosta metoda na paskach? | [Wyniki i kontrole](docs/S02/README.md). Pełna kolejność na 69/100 stron D3 z samych obrysów. |
| S02b · zamknięty | Czy zgodność obrysów powtarza się na różnych kartkach? | [Wyniki](docs/S02b/README.md). Główna próba nie potwierdziła przewagi. Nie znamy numerów noży. |
| S03 · zamknięty | Jak zmieni się wynik po cięciu w dwóch kierunkach? | [Symulacja i kontrola DARPA](docs/S03/README.md). Oceniono styki boczne dla 10 długości ścinków. |
| S04 · zamknięty | Czy model uczony poprawia wybór sąsiadów? | [Wyniki](docs/S04/README.md). Na D3 model poprawił wynik z 42,95% do 60,58% dla przesuniętych cięć 28 mm. |
| S05 · zamknięty | Czy dopasowanie całej strony usuwa lokalne błędy? | [Wyniki](docs/S05/README.md). Uzgadnianie połączeń podniosło wynik na D3 o 12,84 punktu procentowego. Brak kompletnych stron bez błędów. |
| S06 · zamknięty | Ile daje odczyt znaków i kontekst językowy? | [Wyniki](docs/S06/README.md). Lokalny OCR i reguła słownikowa nie poprawiły selekcji względem rankingu bez odczytu. Nie badano całych zdań. |
| S07 · zamknięty | Kiedy pomaga druga strona kartki? | [Wyniki](docs/S07/README.md). Pełny układ 209/209 na kartce konkursowej. Lepsze dopasowanie na 10 dodatkowych parach D2, lecz bez pełnej rekonstrukcji. |
| S07b · następny test | Czy można cofać sprzeczne połączenia? | Porównać odzyskane grupy i całe układy na 10 parach D2 z metodą S07. Osobno raportować błędy i odmowy. Zachować kontrolę CUMCM. |
| S08 | Co dzieje się po wymieszaniu stron i usunięciu części ścinków? | Błędy między stronami, poprawne odmowy i pokrycie. |
| S09 | Czy wyniki utrzymują się w niezależnej próbie fizycznej? | Wynik końcowy, czas od przygotowania do weryfikacji, decyzja produktowa. |

W S01 przygotowano generator oraz sprawdzono etykiety i pomiar. Próba kalibracyjna S01b może poczekać. W S02 wykorzystano publiczne paski z ukrytą kolejnością. W S02b dodatkowo zmierzono ranking pojedynczych sąsiadów z puli wielu stron. Pełne składanie pomieszanych stron z brakami i odmową połączenia pozostaje w S08. W S03 dane DARPA posłużyły do kontroli segmentacji. Przed S09 potrzebne są fizyczne cięcia krzyżowe z potwierdzonymi pozycjami. Sam generator pozwala sprawdzić poprawność oceny, lecz nie potwierdzi istnienia sygnału fizycznego. S09 pozostaje niezależną walidacją. Etapy S07b–S09 nie zostały uruchomione.

## Kontrola zakresu S00

Cel pozostaje bez zmian. Ocena technologii i konkurencji dotyczy rekonstrukcji, a budowa urządzenia i audyt skuteczności niszczenia pozostają osobnymi decyzjami. Kolejne wersje zachowują wcześniejsze raporty, konfiguracje doświadczeń i wyniki.
