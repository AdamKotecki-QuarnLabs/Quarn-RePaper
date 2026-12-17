# RePaper S09c • próba dwóch szyb

Użyj jednej niepoufnej, zadrukowanej dwustronnie kartki i małej partii 20–40 fizycznych ścinków. Przeczytaj także Stanowisko.md. Porównujemy dwa sposoby fotografowania, przy nieruchomym zestawie oraz po obrocie. Wynik dotyczy rozpoznawania przodu i tyłu tego samego fragmentu.

## Przed rozsypaniem

1. Zachowaj skany obu stron całej kartki i nazwę niszczarki. Zrób zdjęcia obu stron każdej sztuki osobno przy jej numerze (np. P017) albo w ponumerowanych, osobnych przegródkach. Numer jest obok ścinka, poza papierem. Sprawdź, czy obie fotografie referencyjne na pewno dotyczą tego samego kawałka. To niezależny klucz.
2. Jeśli dwa kawałki są nierozróżnialne, zaznacz to w notatkach. Nie używaj ich położenia między szybami do ustalenia tożsamości. Notuj liczbę sztuk, czas przygotowania, ujęć i weryfikacji.
3. Wydrukuj dwustronną ramkę z pakietu. Użyj jednej warstwy ścinków na przezroczystej płycie. Nie pozwól, aby się stykały. Zamknij zestaw. Instrukcja w Stanowisko.md opisuje ramkę, niebieskie tło i oświetlenie.
4. Najpierw wykonaj serię A.jpg, B.jpg, A2.jpg bez poruszania płyt. Potem dla tego samego zestawu powtórz serię z obrotem zamkniętych płyt. Użyj dwóch osobnych folderów o nazwach stale oraz obrot. Nie zmieniaj nazw zdjęć między seriami. Zwróć uwagę na odblaski.

## Przygotowanie

Wypakuj cały pakiet. Użyj terminala w tym katalogu i Pythona 3.11 lub 3.12. Nie otwieraj pairs.csv ani podglądów położeń przed opisaniem wycinków.

```sh
python -m pip install numpy Pillow "opencv-contrib-python-headless>=4.8"
python tray_s09b.py stale/A.jpg stale/B.jpg wynik1 --again stale/A2.jpg
python tray_s09c.py wynik1
python tray_s09b.py obrot/A.jpg obrot/B.jpg wynik2 --again obrot/A2.jpg
python tray_s09c.py wynik2
```

Otwórz wynik1/kontrola.html w przeglądarce. Program działa lokalnie. Porównaj każdy wycinek z własnymi zdjęciami referencyjnymi i przypisz numer sztuki. Użyj obu widoków referencyjnych, bo ścinki mogły upaść różnymi stronami do góry. Każdy numer może wystąpić raz na każdej stronie. Przycisk „Nie wiem” oznacza nierozpoznany obraz, „Błąd wycięcia” oznacza np. sklejenie dwóch fragmentów. Po przerwie wczytaj pobrany zapis. Pełny klucz zapisz jako klucz1.json w katalogu programu. Powtórz dla wynik2 i klucz2.json.

```sh
python tray_s09c.py wynik1 klucz1.json
python tray_s09c.py wynik2 klucz2.json
```

## Porównanie

W folderze audyt każdego wyniku powstaną wynik.json oraz pary.csv. Nowy audyt wymaga nowego folderu wyjściowego albo zmiany nazwy poprzedniego audytu. Zachowaj oryginalne fotografie i pobrane klucze.

- correct i wrong oznaczają zgodne oraz sprzeczne numery przy proponowanych parach. unverified zlicza propozycje bez pełnego potwierdzenia. Identyczność numerów zależy od jakości ręcznego opisu.
- verifiable_pairs zlicza numery odczytane na obu stronach. unrecovered oznacza, ile z nich nie ma poprawnej propozycji. Sprawdź również, ile sztuk z pierwotnej partii brakuje w verifiable_pairs. Komponenty to wycinki z obu zdjęć łącznie.
- unknown oraz segmentation zliczają pojedyncze wycinki bez rozpoznania i błędy wycinania. Żadna z tych kategorii nie wchodzi do poprawnych par.
- Przy porównaniu stanowisk podaj liczebność początkowej partii, liczbę dobrych, błędnych i niepotwierdzonych propozycji, nierozpoznane obrazy i czas. Nie licz drugiej serii tych samych ścinków jako niezależnej partii.

Plik kontrola.html zawiera obrazy ścinków. Przechowuj go tak samo jak zdjęcia. Brak wyniku przy pustym wykryciu lub wadliwych znacznikach też odnotuj jako nieudaną próbę. Nie używaj tych zdjęć do doboru progów i niezależnej walidacji jednocześnie.
