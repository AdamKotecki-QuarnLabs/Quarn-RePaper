# S10a — przygotowanie fizycznej próby (2026-12-18)
Status: protokół i narzędzia gotowe, **brak rzeczywistych skanów**, bez promocji S09i.
Cztery odrębne strony A4, środkowy obszar 180 × 240 mm, siatka 6 × 6, nominalnie 30 × 40 mm. A pełna (36), B z czterema brakami (32), C kosz z dwóch podobnych stron z czterema brakami każda (64). Pilot A+B: 68, 6 tac; pełna próba 132, 12 tac. Obrót 0/180. Kontrolowana siatka to nie niszczarka krzyżowa.
Klucz prywatny generuje `physical_s10a.py plan`. Materiały operatora (oryginały, zapieczętowany klucz, pozycje tac) poza repo. Skan PNG A4 600 dpi, czarne tło, maks. 12 ścinków na tacę. `prepare` tworzy anonimowe PNG i maski; manifest solvera zawiera tylko kosz, identyfikator, ścieżki obrazów. Program nie normalizuje obrotu z klucza. Oceniający bez dostępu do klucza, tej rozmowy i oryginałów.
## Pomiar
Predykcje CSV group,from_id,direction,to_id,rank,accepted; kierunki względem oryginalnego tekstu. Top1/3/12 to pokrycie skierowanych styków w propozycjach; decyzje zaakceptowane liczone symetrycznie, ze sprawdzeniem konfliktów. Raport osobno dla koszy: precision, recall, fałszywe akceptacje, w tym brak fizycznego sąsiada lub wyjście poza stronę. Odmowa to brak zaakceptowanego połączenia. Nie zastępuje oceny globalnego układu ani pomiaru czasu.
## Następny krok (S10b)
Po uzyskaniu fizycznych skanów zamrozić anonimowy zestaw i uruchomić S09i oraz challenger 8+3+1 / Terra top3 / niezależny weryfikator. Ten sam budżet kosztu i wejście, zapisać predykcje przed otwarciem klucza. Brak automatycznej promocji. Znane pary DARPA pozostały diagnostyką S09i (13/39), nie wykonano nowego pomiaru DARPA.
## Weryfikacja
5/5 testów jednostkowych harnessu: liczność, doskonały/pusty wynik, błędy zewnętrzne i brakujące, syntetyczny import wraz z odrzuceniem brakującego ścinka, konflikt. Nie jest to dowód fizycznej skuteczności.
