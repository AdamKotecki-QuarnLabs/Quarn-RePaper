# RePaper S09b • zdjęcia obu stron ścinka

Cel pierwszej próby to odnalezienie tego samego kawałka w dwóch ujęciach. Dopiero później można szukać jego sąsiadów na kartce. Strona A ramki może zawierać zarówno przody, jak i tyły różnych kawałków.

## Zdjęcia

1. Na próbę wybierz jeden dokument bez poufnych danych. Przed zniszczeniem zeskanuj osobno obie strony i zachowaj oryginały do niezależnego sprawdzenia. Użyj znanej niszczarki, zanotuj model i sposób podania kartki. Do pierwszej próby odłóż 20–40 ścinków. Zachowaj też pozostałe.
2. Wydrukuj RePaper_S09b_ramka_A4.pdf na jednej kartce A4 dwustronnie z obrotem po długiej krawędzi, skala 100%. Zmierz odcinek 100 mm i sprawdź pod światło pokrycie krzyżyków. Widoczne przesunięcie wydruku może zdyskwalifikować prawidłowe pary. Wytnij okno 160 × 237 mm.
3. Połóż ramkę na czystej przezroczystej płycie. Ułóż ścinki w jednej warstwie, zachowując odstępy między nimi i 5 mm od ramki. Nie odwracaj pojedynczych kawałków w trakcie fotografowania. Opuść drugą płytę pionowo, zabezpiecz krawędzie poza znacznikami. Sprawdź, czy grubość ramki pozwala unieruchomić papier.
4. Najlepiej zostaw zestaw nieruchomy w podparciu dostępnym z obu stron. Fotografuj prostopadle, z rozproszonym światłem po bokach, bez lampy błyskowej. Na zewnątrz, za płytą przeciwną do aparatu, umieść matowe, jednolicie niebieskie tło. Przenoś tło razem ze zmianą strony fotografowania. Jeśli konieczny jest obrót, obróć zamknięty zestaw jako całość.
5. Zrób A.jpg, B.jpg, ponownie A2.jpg. Zachowaj pełne kadry w JPEG lub PNG z ośmioma znacznikami. Celuj w co najmniej 2520 × 3564 px na samą ramkę. Unikaj odblasków, cieni, trybu skanowania dokumentów i ręcznego odbijania zdjęć. Dla każdej partii użyj osobnego katalogu.

## Uruchomienie lokalne

Wypakuj pakiet i otwórz terminal w katalogu z programem i trzema zdjęciami. Użyj Pythona 3.11 lub 3.12 w osobnym środowisku.

```sh
python -m pip install numpy Pillow "opencv-contrib-python-headless>=4.8"
python tray_s09b.py A.jpg B.jpg wynik --again A2.jpg
```

Katalog wynik musi być nowy. Do pracy z dwoma zdjęciami pomiń ostatnie dwa argumenty. Tracisz wtedy kontrolę przesunięcia po powrocie na A. Program nie wysyła zdjęć. Wymaga czterech znaczników narożnych i dwóch dodatkowych na każdej stronie. Błąd dopasowania powyżej 0,6 mm zatrzymuje analizę. Przy błędzie sprawdź kolejność zdjęć, kadr, odblaski, ostrość i płaskość ramki.

## Kontrola wyniku

- Porównaj A_positions.png i B_positions.png. Drugi obraz jest odbity do układu A. Sprawdź liczbę fragmentów, ich kształty i położenie. Dwa złączone ścinki mogą wyglądać jak jeden. Prześwity, ciemnoniebieski nadruk i refleksy mogą powodować błędne wycięcia.
- Odczytaj kolumny a i b w pairs.csv. Numery są lokalne. Przykładowo 3 i 8 oznaczają A_0003.png oraz B_0008.png. Do odczytu pisma używaj tych wycinków lub A.png i B.png. Odbicie B_overlay_only.png służy wyłącznie do porównania pozycji.
- Każde candidate wymaga sprawdzenia. Obrysy muszą pokrywać się w co najmniej 90% według ilorazu pola przecięcia i sumy zbiorów, środki mogą się różnić o maksymalnie 0,25 mm. Progi są robocze. Inne statusy oznaczają brak potwierdzenia. W razie ruchu lub stykania się fragmentów rozsuń je i ponów całą serię.
- W repeat.csv są porównania A z A2. Powrót do tej samej pozycji nie dowodzi bezruchu między ujęciami. W tray.json sprawdź liczbę obiektów, błąd znaczników i rozdzielczość. Program pomija 2 mm przy obramowaniu, obiekty mniejsze niż 1 mm² liczy osobno.
- Zachowaj surowe zdjęcia, wyniki i ręczne uwagi. Program nie ustala kolejności fragmentów na stronie ani nie dopisuje brakujących liter. Dotychczas sprawdziliśmy geometrię na obrazach cyfrowych. Potrzebne są zdjęcia z fizycznego stanowiska.
