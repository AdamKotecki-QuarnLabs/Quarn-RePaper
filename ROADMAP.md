# Plan badań • v0.2.2

| Etap | Pytanie rozstrzygające | Oczekiwany rezultat |
|---|---|---|
| S00 · zamknięty | Co już opublikowano i jakie porównania są konieczne? | Przegląd, lista zastrzeżeń i wniosek o potrzebie próby fizycznej. |
| S01 · część cyfrowa gotowa | Czy możemy zmierzyć efekt na prawdziwych ścinkach? | Generator ze znanym ułożeniem, protokół małej próby fizycznej i kontrola przecieków informacji. |
| S01b · próba odłożona | Czy zakodowany rewers pozwala odzyskać położenie po fizycznym cięciu? | [Próby cyfrowe](docs/S01b/README.md) wykonano. Do sprawdzenia pozostaje pierwszy skan i powtarzalność po obrocie. |
| S01c · zamknięty | Czy istnieją dane do pracy bez własnej niszczarki? | [Paski, skany i maski](docs/S01c/README.md) z kontrolą integralności. |
| S02 · gotowy do startu | Jak skuteczna jest prosta metoda na paskach? | Pomiar prawidłowych sąsiedztw i czasu pracy. |
| S03 | Jak zmieni się wynik po cięciu w dwóch kierunkach? | Porównanie regularnej siatki z przesuniętymi cięciami. |
| S04 | Czy model uczony poprawia wybór sąsiadów? | Porównanie z najsilniejszą prostą metodą na tych samych skanach. |
| S05 | Czy dopasowanie całej strony usuwa lokalne błędy? | Odsetek właściwych oraz błędnie zaakceptowanych połączeń. |
| S06 | Ile daje odczyt znaków i kontekst językowy? | Oddzielna ocena odczytu i propozycji modelu. |
| S07 | Kiedy pomaga druga strona kartki? | Porównanie na tych samych ścinkach z rewersem i bez. |
| S08 | Co dzieje się po wymieszaniu stron i usunięciu części ścinków? | Błędy między stronami, poprawne odmowy i pokrycie. |
| S09 | Czy wyniki utrzymują się w niezależnej próbie fizycznej? | Wynik końcowy, czas od przygotowania do weryfikacji, decyzja produktowa. |

W S01 przygotowano generator oraz sprawdzono etykiety i pomiar. Próba kalibracyjna S01b może poczekać. W S02 wykorzystamy publiczne paski z ukrytą kolejnością. Dane DARPA posłużą do kontroli segmentacji w S03. Sam generator pozwala sprawdzić poprawność oceny, lecz nie potwierdzi istnienia sygnału fizycznego. S09 pozostaje niezależną walidacją. Etapy S02–S09 nie zostały uruchomione.

## Kontrola zakresu S00

Cel pozostaje bez zmian. Ocena technologii i konkurencji dotyczy rekonstrukcji, a budowa urządzenia i audyt skuteczności niszczenia pozostają osobnymi decyzjami. Kolejne wersje zachowują wcześniejsze raporty, konfiguracje doświadczeń i wyniki.
