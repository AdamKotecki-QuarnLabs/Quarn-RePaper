# S06 • Protokół przed odczytem znaków

16.12.2026. Znane pomiary S05. Pozostawiamy predykcje poza treningiem, kierunki i geometrię. Dla każdej propozycji geo30 zestawiamy po ok. 80 pikseli z obu stron styku, na wysokości 164 pikseli. Nie używamy reszty strony, oryginału, współrzędnych ani etykiety do oceny. Tesseract 5, angielski, jeden blok tekstu. Wynik językowy jest dodatkową regułą słownikową. Sam Tesseract może już wykorzystywać kontekst. Żaden odczyt nie uzupełnia brakującej treści.

**Główne porównanie.** Na każdej stronie D3 spośród propozycji geo30 zachowujemy dokładnie tyle styków, ile wybrał geo4 w S05. Bazą jest ocena po premii za romb z S05 powiększona o 2 za uczestnictwo w domkniętym rombie geo4. Porównujemy tę samą regułę po dodaniu sygnału OCR. Raportujemy również oryginalny geo4 i wariant OCR z dodatkowym słownikiem. Stała liczba zaakceptowanych połączeń wyklucza zysk przez samą odmowę. Pokrycie liczymy oddzielnie. Puste listy pozostają puste.

- Sygnał OCR to średnia (pewność słowa − 50)/50 dla słów zawierających przynajmniej dwie litery albo cyfry i przechodzących co najmniej 4 piksele na obie strony szwu. Wynik ograniczony do [−1, 1]. Brak odczytu daje zero.
- Kontekst językowy to dodatkowe +0,5 za ciąg co najmniej czterech liter występujący wewnątrz słowa z angielskiego słownika Hunspell, −0,5 za brak. Dla długich ciągów sprawdzamy środkowe osiem liter. Średnia dla kwalifikujących się słów, zero przy braku obserwacji. Pomijamy słowa z cyframi.
- Sukces OCR wymaga dodatniej dolnej granicy 95% przedziału spadku liczby błędów na 100 zaakceptowanych względem identycznej bazy bez OCR na D3 oraz spadku liczby błędów na D2. Sprzężone losowanie całych stron 5000 razy, ziarno 20261216. Aby zastąpić geo4, metoda musi również pokonać geo4 na obu zbiorach. Kontrolnie przetasujemy sygnał wewnątrz stron.
- Uzupełniająco badamy budżet 90% liczby styków geo4, wpływ dodatkowego słownika oraz liczbę błędów po uzyskaniu identycznej liczby trafień jak geo4 na każdej stronie. Ten ostatni pomiar wykorzystuje klucz wyłącznie do odczytu krzywej jakości i nie jest dostępnym algorytmem wyboru. Nie dostrajamy wag do zbiorów.

Próba ocenia przydatność odczytu przy weryfikacji połączeń. Nie mierzy dokładności transkrypcji ani skuteczności kontekstowego odtwarzania całych zdań.
