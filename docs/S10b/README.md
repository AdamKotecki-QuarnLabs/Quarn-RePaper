# S10b — ślepa próba cyfrowa (2026-12-18)
W związku z brakiem drukarki wykonano próbę **cyfrową**, zamknięta siatka S10a; nie jest to dowód fizyczny. Cztery strony, 132 obecne fragmenty, 12 wirtualnych tac A4 (300 dpi), obroty 0/180, rozmycie 0,25–0,65 px, szum, zmienność jasności i przesunięcie na tacach. Bez nieregularności cięcia ani fizycznego uszkodzenia. `simulate_s10b.py` odtwarza proces z prywatnego zestawu S10a (PDF + klucz).
Świeży agent, bez historii rozmowy, otrzymał wyłącznie katalog blind. Instruowany nie czytać źródeł i klucza; wspólne środowisko nie zapewniało izolacji uprawnień systemowych, nie odnotowano dostępu do klucza. Pliki zamrożono przed oceną, hash w frozen.sha256. Szczegóły metody: [solver/methodology.md](solver/methodology.md). 
Punkt odniesienia to **słaby ranking po wymiarze krawędzi**, nie S09i (adaptacja DARPA nie została wykonana). Tesseract PSM6 dla obu orientacji, angielski dostępny; tekst OCR nie uczestniczy w porównaniu styków. Metoda: 12 perturbacji wag lokalnych miar (piksele, faza linii, rozmycie krawędzi), każda zachowuje top3 sąsiadów; agregacja rang, akceptacja z wzajemnością i zgodą co najmniej 10/12. Uwaga: to nie 12 pełnych układów stron, bez pętli 8+3+1, Terra, niezależnej bramki semantycznej. Z maski odtworzono ciemny atrament połączony z krawędzią; może to nie działać na realistycznym nieregularnym obrysie.
## Wynik
- 404 skierowane styki (202 pary); 132/132 poprawnych orientacji.
- Baseline top1/3/12: 18/58/230; agent: 247/323/396.
- Akceptacja: 76/76 trafnych skierowanych styków (38/38 par), 0 błędnych, odzysk 18,8%. A: 22/120, B: 16/94, C: 38/190. Nie mylić z kompletną rekonstrukcją.
- Poziomo top3 187/198, pionowo 136/206; top12 odpowiednio 198/198 i 198/206. Pozioma/pionowa akceptacja 52/24.
- Graf: brak kolizji i sprzecznych cykli. Największe komponenty A=7, B=3, C=4 fragmenty. 94 komponenty łącznie, w tym samotne fragmenty.
- Pełna regresja: 381 odkrytych, 378 zaliczonych, 3 importy torch niedostępne. 6/6 nowych i S10a.
## Decyzja
Bez promocji. Nie ma jeszcze porównania z S09i na tej domenie. S10c: zamrozić nową partię cyfrową (nie stroić progu na tej samej), wykorzystać top12 jako generator, globalna wiązka trzech układów 2D i perturbacja, weryfikacja semantyczna odrębna od generatora; mierzyć odzysk, błędne akceptacje, pokrycie stron, koszt i spójność. Walidacja fizyczna nadal otwarta.
Dane zamrożone i anonimowe obrazy dostępne osobno w prywatnym pakiecie pomiarowym. Oryginały i klucz nie są publikowane w repo.
