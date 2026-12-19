# S10bb3 · ukierunkowane przeszukiwanie referencyjne P5 · v0.10.84
19 grudnia 2026. Adam zatwierdził zmianę priorytetów: dane, generator sąsiadów i dowody przed dalszym strojeniem i semantyką. Roadmapa uzupełniona o bramki S10bb3–S14. Nie rozszerzamy zakresu produktu.

## Metoda
54 robocze lokalizacje S10bb2, 108 okien (górna i dolna krótka krawędź). Dla każdego z 6233 nieoznaczonych regionów odczytano obraz, sprawdzono SHA256 i maskę, obie orientacje, skale .3025/.3275/.3525, wymiary w referencji grupowane z krokiem 4 px. Znormalizowane szablony 14×32 piksele; 5 położeń poprzecznych uwzględniających overlap .60 i 3 położenia wzdłużne w zakresie ±6 px referencji. Dla każdej strony/okna policzono maskowany NCC w obu widokach oddzielnie i min obu wartości w tym samym wariancie położenia. Pokrycie papierem >=82%, NCC >=.45 wyłącznie jako propozycja. Do ośmiu różnych ID na okno i metodę (original, reconstructed, joint). Przybliżone przeszukanie, nie dowód zupełności; nie pobierano predykcji modelu rekonstrukcji.

## Wynik
- 6233 regiony przeskanowane, 6206 porównywalne informacyjnie, 27 bez dostatecznego sygnału do normalizacji; 88 koszy rozmiaru.
- 324 listy dla 108 okien, 2484 wystąpienia kandydatów, 583 różne ID w 17.74 s.
- Po wyłączeniu 5 ID już istniejących kotwic: 578 unikalnych propozycji, 85 wcześniej przetestowanych globalnie, 493 nowe. Ponowne globalne sprawdzenie nowych S10bb2, wszystkie strony, orientacje, skale i oba widoki, 29.81 s (8 procesów).
- 7 nowych zgodnych położeń, wszystkie w obszarach grup. Razem 61/1733 roboczych lokalizacji (39/5/17 na stronach 1/2/3). Nie jest to recall ani precyzja.
- Weryfikacja wszystkich par S10ax po łącznej rejestracji: **0 par w zamrożonym kluczu**, 0 strict, 0 potwierdzonych. Pusty klucz nadal nie umożliwia transferu. Nie uruchomiono predykcji, progi i model bez zmian.

## Ważna obserwacja diagnostyczna
Po negatywnym wyniku sprawdzono odrębnie, eksploracyjnie, przypadki 20 < max(abs(gap prostokątów)) <=35 px natywnych, przy zachowaniu dy >0, overlap >=.60, różnicy dx <=12 i tej samej grupy. 5 takich fizycznych par kandydujących, z czego 4 spełniają dotychczasowe progi maski (median, q10, q90) w obu widokach; 3 na stronie 1 i 1 na stronie 3. Jedna z czterech wykorzystuje nową lokalizację, trzy istniały już w rejestracji S10bb2. Na planszach mają wizualnie prawdopodobne dopasowanie pisma i poszarpanych obrysów, ALE sprawdzenie przez autora metody nie jest niezależnym przeglądem i nie potwierdza fizycznego styku. Ich prostokąty zachodzą na siebie, chociaż kształty mogą się uzupełniać. Test syntetyczny potwierdza, że idealnie zazębiające się maski mogą mieć gap prostokąta -30 px, mimo zerowej szczeliny maski. Odkryty może być błąd konstrukcji klucza, a nie generatora. Nie należy po obejrzeniu wyników zmieniać zamrożonej bramki P5: wszystkie 5 przypadków pozostają poza kluczem, wyłącznie diagnostyka. Pakiet 5 anonimowych plansz bez statusu i ID z losową kolejnością i pustym CSV przygotowany do niezależnego audytu.

## Decyzja i następna praca
S10bb4: niezależny przegląd 5 przypadków bez statusu, porównać w osobnym eksperymencie kryterium prostokątne z kontrolą rzeczywistych masek na niezależnych fizycznych parach (pozytywy i trudne negatywy), w tym kolizje masek. Ewentualna nowa definicja klucza musi być zamrożona przed nową, odłożoną walidacją i zatwierdzona; istniejącego P5 nie przedstawiamy jako niezależnego potwierdzenia zmienionego progu. Równolegle szukać prawdziwych sąsiadów z pierwotnym kryterium. Bramka S10ba niezaliczona, S10bc nadal wstrzymany. Audyt dryfu: cel dowodowej rekonstrukcji bez zmian, bez tworzenia brakującego tekstu; priorytety zmieniono zgodnie z akceptacją Adama.

## Reprodukcja
```bash
PYTHONPATH=/tmp/repaper-deps OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=1 python current/target_s10bb3.py ba/p5 ba/ref ba/reference_calibration.json bb3 bb2/registration.json bb2/expanded/registration.json --workers 8
PYTHONPATH=/tmp/repaper-deps python current/key_s10bb2.py ba/p5 ba/ref bb ba/reference_calibration.json bb3/key bb2/registration.json bb2/expanded/registration.json bb3/verification.json
PYTHONPATH=/tmp/repaper-deps python current/diagnose_s10bb3.py ba/p5 ba/ref bb ba/reference_calibration.json bb3/diagnostic bb2/registration.json bb2/expanded/registration.json bb3/verification.json
```

## Regresja
654/654 w 13.865 s (7 nowych testów; PyTorch 2.6.0+cpu, OpenCV 5.1.0.95). Pierwsza wersja testu okna poza obrazem wymagała korekty pozycji, ponieważ interpolacja na samej granicy może uwzględnić ułamek piksela; test poprawiono bez zmiany metody. Zamrożony model, runner i protokół przeszły kontrolę skrótów. Ostrzeżenia nie spowodowały błędów.
