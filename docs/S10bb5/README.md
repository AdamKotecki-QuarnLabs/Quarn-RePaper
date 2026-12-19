# S10bb5 — niepewność rejestracji geometrii

19.12.2026 · v0.10.86 · wynik negatywny dla głównego rankingu; brak promocji.

## Protokół i materiał
Zamrożono [protokół](protocol.json) przed pomiarami. 15 par potwierdzonych wizualnie w S10bb4: 9 P2/P3 rozwojowych, 6 P4 odłożonych w tym doświadczeniu. Wszystkie są archiwalne, P4 było już używane w projekcie; nie jest świeżym niezależnym testem transferu. Dla każdej pary 24 podstawienia innych fizycznych ID w nominalnej pozycji docelowej: 12 z tej samej zagadki dopasowanych rozmiarowo i 12 z innej zagadki (inny dokument). Łącznie 360 podstawień, 273 różnych ID, zero wspólnych ID negatywnych między podziałami. 216 podstawień rozwojowych i 144 kontrolne. Próbki z tej samej zagadki są błędnym ID w zadanej pozycji, a nie dowodem, że nigdy nie są sąsiadami. Nie są niezależnymi obserwacjami. Ujemne kandydatury dostały najlepszą z dwóch orientacji; pozytywy — orientację referencyjną. Mediana odległości logarytmicznej rozmiaru: ten sam dokument 0,0187/0,0123 (rozwój/P4); inne dokumenty 1,405/0,521, zatem porównanie między dokumentami jest zakłócone przez rozmiar.

Rzeczywiste maski alpha obu widoków, przybliżona wspólna skala natywnych pikseli; bez nadruku, koloru i semantyki. Porównano nominalne położenie z lokalną optymalizacją maksimum lub średniej wiarygodności przy promieniach 3 i 6 px, krok 3 px i karze za przesunięcie. Strata: profil szczeliny, kolizje masek i erodowanych rdzeni oraz pokrycie styku. Warianty wybierane tylko według rozwojowego MRR (średnia odwrotność pozycji prawdziwego sąsiada; więcej = lepiej). Wybrano max6 jako najlepszy challenger, choć gorszy od nominalnego w MRR rozwojowym. Brak optymalizacji progów i predykcji P5.

## Wyniki
| Podział | Metoda | Top1 | Top3 | MRR | Średnia pozycja (mniej = lepiej) |
|---|---|---:|---:|---:|---:|
| P2/P3 | nominal | 3/9 | 3/9 | 0,39727 | 8,89 |
| P2/P3 | max6 | 2/9 | 4/9 | 0,35796 | 7,89 |
| P4 | nominal | 0/6 | 0/6 | 0,10984 | 13,17 |
| P4 | max6 | 0/6 | 0/6 | 0,10454 | 11,17 |

P4 pozycje nominalne: 4,13,7,21,10,24; max6: 7,10,11,23,8,8. W podgrupie podstawień tego samego dokumentu MRR 0,17842→0,21785, top3 1→2/6; w podgrupie innych dokumentów MRR 0,34491→0,35007, top3 2→2/6. W pełnym zestawie brak trafień top3. Nie jest to pomiar wyszukiwania w całym koszu ani precyzji automatycznej akceptacji. Wynik nie uzasadnia zastąpienia obecnej geometrii. Szczegóły: [summary.json](summary.json); surowe pomiary i wejście w paczce pomiarowej S10bb5.

## Kontrola
Powtórzenie z wejściem zawierającym wyłącznie P2–P4 dało identyczne bajtowo rows.json oraz summary.json. Pierwsze uruchomienie czytało tylko sekcję controls z archiwalnego pliku audytu; powtórzenie nie zawierało sekcji P5. Zachowano zamrożone model, runner, protokół P5 (kontrole SHA256); klucz P5 bez zmian, nie uruchamiano predykcji P5. 8 nowych testów; pełna regresja 666/666. Brak nowej niezależnej oceny wizualnej, wykorzystano wynik audytu S10bb4.

## Następny krok i kontrola odchylenia
S10bb6: pozyskać nowe, rozłączne ścinki z referencjami prawdziwych sąsiadów i błędnych ID. Przed pomiarem zapisać protokół, zbadać dodatkowy, niezależny od obrysu sygnał nadruku i papieru, porównać z geometrią oraz zamrożonymi metodami. Nie stroić kolejnych promieni na tych samych 15 parach. Jeśli brak nowych danych — jawny blok walidacji, bez promocji. Nie zmieniamy celu, zakresu, bramek i architektury produkcyjnej; priorytet danych przed rankingiem i pętlą top3/AI pozostaje zgodny z zatwierdzonym planem.
