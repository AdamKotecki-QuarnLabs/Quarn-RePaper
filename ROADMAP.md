# Plan badań • v0.3.1

| Etap | Pytanie rozstrzygające | Oczekiwany rezultat |
|---|---|---|
| S00 · zamknięty | Co już opublikowano i jakie porównania są konieczne? | Przegląd, lista zastrzeżeń i wniosek o potrzebie próby fizycznej. |
| S01 · część cyfrowa gotowa | Czy możemy zmierzyć efekt na prawdziwych ścinkach? | Generator ze znanym ułożeniem, protokół małej próby fizycznej i kontrola przecieków informacji. |
| S01b · próba odłożona | Czy zakodowany rewers pozwala odzyskać położenie po fizycznym cięciu? | [Próby cyfrowe](docs/S01b/README.md) wykonano. Do sprawdzenia pozostaje pierwszy skan i powtarzalność po obrocie. |
| S01c · zamknięty | Czy istnieją dane do pracy bez własnej niszczarki? | [Paski, skany i maski](docs/S01c/README.md) z kontrolą integralności. |
| S02 · zamknięty | Jak skuteczna jest prosta metoda na paskach? | [Wyniki i kontrole](docs/S02/README.md). Pełna kolejność na 69/100 stron D3 z samych obrysów. |
| S02b · zamknięty | Czy zgodność obrysów powtarza się na różnych kartkach? | [Wyniki](docs/S02b/README.md). Główna próba nie potwierdziła przewagi. Nie znamy numerów noży. |
| S03 · następny test | Jak zmieni się wynik po cięciu w dwóch kierunkach? | Pomiar spadku trafności w zależności od długości wspólnej krawędzi. Porównanie siatki regularnej i przesuniętej na danych ze znanym układem. |
| S04 | Czy model uczony poprawia wybór sąsiadów? | Porównanie z najsilniejszą prostą metodą na tych samych skanach. |
| S05 | Czy dopasowanie całej strony usuwa lokalne błędy? | Odsetek właściwych oraz błędnie zaakceptowanych połączeń. |
| S06 | Ile daje odczyt znaków i kontekst językowy? | Oddzielna ocena odczytu i propozycji modelu. |
| S07 | Kiedy pomaga druga strona kartki? | Porównanie na tych samych ścinkach z rewersem i bez. |
| S08 | Co dzieje się po wymieszaniu stron i usunięciu części ścinków? | Błędy między stronami, poprawne odmowy i pokrycie. |
| S09 | Czy wyniki utrzymują się w niezależnej próbie fizycznej? | Wynik końcowy, czas od przygotowania do weryfikacji, decyzja produktowa. |

W S01 przygotowano generator oraz sprawdzono etykiety i pomiar. Próba kalibracyjna S01b może poczekać. W S02 wykorzystano publiczne paski z ukrytą kolejnością. W S02b dodatkowo zmierzono ranking pojedynczych sąsiadów z puli wielu stron. Pełne składanie pomieszanych stron z brakami i odmową połączenia pozostaje w S08. Dane DARPA posłużą do kontroli segmentacji w S03. Sam generator pozwala sprawdzić poprawność oceny, lecz nie potwierdzi istnienia sygnału fizycznego. S09 pozostaje niezależną walidacją. Etapy S03–S09 nie zostały uruchomione.

## Kontrola zakresu S00

Cel pozostaje bez zmian. Ocena technologii i konkurencji dotyczy rekonstrukcji, a budowa urządzenia i audyt skuteczności niszczenia pozostają osobnymi decyzjami. Kolejne wersje zachowują wcześniejsze raporty, konfiguracje doświadczeń i wyniki.
