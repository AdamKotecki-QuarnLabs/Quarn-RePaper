# S09c.1 • Jedna ślepa próba z GPT-6.3 Astra

17 grudnia 2026. Świeży agent GPT-6.3 Astra (xhigh, bez historii rozmowy) dostał [jedno polecenie](prompt.txt) i sześć plansz zawierających fizyczne paski z D2/D002. Jedna odpowiedź, bez iteracji i ręcznej korekty. Ścieżki w zapisanym poleceniu odpowiadają sesji badawczej. Do ponownego użycia należy podstawić katalog samych plansz. W działaniu agenta instrukcja zezwalała wyłącznie na wyświetlanie sześciu plików. To oddzielny kontekst we wspólnym środowisku roboczym. Nie prowadziliśmy audytu wywołań narzędzi ani badania możliwej znajomości publicznego dokumentu z treningu.

## Wynik

| Metoda | Sąsiedztwa | Miejsca | Najdłuższy ciąg |
|---|---:|---:|---:|
| GPT-6.3 Astra | 27/27 | 28/28 | 28 |
| RePaper S08i | 27/27 | 28/28 | 28 |

Agent oznaczył wszystkie pary jako pewne. Ręczne sprawdzenie na skanie D002.TIF potwierdziło tytuł, datę, dwa pierwsze zdania treści i jedno wybrane przez model z dolnej połowy. Łącznie 41 słów, zgodna interpunkcja po pominięciu łamania wierszy i różnic w odstępach. Próbka nie daje wyniku odczytu całej strony.

Weryfikacja pozycji po odebraniu odpowiedzi korzystała z procedur match_s08i i assess_s08i. Każdy pasek w przetasowanej kolejności dopasowano do oryginału na podstawie nadruku w jego wnętrzu. Odtworzono pozycje wszystkich 28 pasków. Uporządkowanie według położenia na wzorcu zgadza się z numerami korpusu. RePaper otrzymał te same paski w identycznej permutacji jako skany i maski. Astra widziała je na szarym tle w trzech częściach wysokości, bez obrotu i przeskalowania obrazu źródłowego podczas przygotowania. Po odpowiedzi obu metod użyto tej samej procedury mosaic dla obu układów. Stąd identyczny obraz wyjściowy. Przesunięcia wierszy i przerwy pozostają widoczne.

## Wniosek projektowy

Gotowy model w tej próbie samodzielnie ustalił kolejność pasków. To punkt odniesienia przed decyzją o dalszym treningu własnej sieci. D002 wybrano świadomie z powodu wcześniejszego audytu S08l.1. To znany, rozwiązany przez S08i przykład z kompletem pasków, czytelnym tekstem i rysunkiem. Obie metody korzystały z gotowego wyodrębnienia ścinków i znanej orientacji. Na podstawie jednej strony nie można ustalić skuteczności dla innych formatów, pustych marginesów, niekompletnych zestawów, wielu kartek lub cięcia krzyżowego. Nie zmieniamy metody produkcyjnej ani zakresu walidacji. Osobną kwestią pozostają nakład obliczeń i poufność danych.

[Plan](protocol.md) · [Manifest i klucz](manifest.json) · [Odpowiedź](response.txt) · [Zapis do oceny](answer.json) · [Pozycje](positions.csv) · [Wyniki](results.json) · [Wzorzec tekstowy](transcript.json) · [Sumy kontrolne](locked.sha256)

## Powtórzenie pomiaru zapisanej odpowiedzi

Użyć [źródła DeepRec z S08i](../S08i/README.md), środowiska poprzedniego sprintu i czcionki Inter wskazanej w blind_s09c1.py. Skrypt tworzy katalog plansz oraz oddzielny plik key_s09c1.json w katalogu nadrzędnym. Skrypty odtwarzają pomiar zapisanej odpowiedzi. Nie uruchamiają ponownie modelu.

```sh
sha256sum -c docs/S09c1/locked.sha256
python -m unittest test_s09c1
mkdir trial work output
python blind_s09c1.py archive8i.zip trial/input
python compare_s09c1.py archive8i.zip trial/input work
python report_s09c1.py work trial/input output
```
