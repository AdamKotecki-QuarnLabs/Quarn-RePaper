# S10bb4 · ślepy audyt geometrii · v0.10.85
19 grudnia 2026. Użytkownik poprosił o świeżego agenta. Uruchomiono DWÓCH odseparowanych kontekstowo recenzentów (nowe sesje bez historii), P5 i osobno P2–P4. Każdy dostał wyłącznie losowo uporządkowane anonimowe plansze, instrukcję i ścieżkę zapisu CSV. Nie przekazano predykcji, statusu klucza, progów, mapowania ani hipotez. Recenzenci zadeklarowali, że nie otwierali innych plików. Jest to niezależność proceduralna wizualnego audytu, nie niezależny fizyczny eksperyment ani dowód, że wspólny system plików technicznie uniemożliwiał dostęp. CSV zapisano i obliczono skróty przed połączeniem z mapowaniem.

## Ślepa kontrola fizycznych kandydatów
| Materiał | Potwierdzone wizualnie | Niejednoznaczne | Odrzucone |
|---|---:|---:|---:|
| P5, tylko diagnostyka poza bbox |2|3|0|
| P2–P4, archiwalny S10ax |15|4|0|

P5: P001/D03 i P003/D02 potwierdzone wizualnie przez agenta, oba poza zamrożonym kluczem P5. Z trzech pozostałych wszystkie spełniają progi maski, ale recenzent nie zdecydował się potwierdzić styku ze względu na brak rozstrzygającej kreski lub nieostrość obrysu. Z 2 wizualnie potwierdzonych tylko 1 spełnia progi maski; pozostały D02 q10 drugiego widoku -14.65 vs próg -14.00. Obie mają oszacowane nakładanie masek ok. 3.0–4.3% pola mniejszego ścinka (raster najbliższego sąsiada, rejestracja i maski nie są idealne). Limit 2% odrzuca obie, a przepuszcza jedną niejednoznaczną D05. Nie interpretować niejednoznacznych jako negatywów. Przegląd dotyczył specjalnie dobranych kandydatów, nie precyzji modelu. Żadna para P5 nie została dopisana do zamrożonego klucza; 0 nadal uprawnionych do transferu.

P2–P4: 15/19 wizualnie potwierdzone; spośród 9 ścisłych klucza 8 potwierdzonych, 1 niejednoznaczna; spośród 10 nieścisłych 7 potwierdzonych, 3 niejednoznaczne. Ponieważ wszystkie 19 wstępnie wybrano z progiem prostokąta, nie są testem odzysku poza tym progiem. Dodatkowy limit 2% przy przybliżeniu wspólnej skali zachowuje tylko 4/15 potwierdzonych. To historyczny materiał rozwojowy, nie nowy holdout. Dla 15 potwierdzonych przeprowadzono 60 sztucznych pionowych przesunięć ±30/45 px; sam bbox zaakceptował 6, pozostałe trzy reguły 0. To test położenia, nie odróżniania różnych fizycznych sąsiadów.

## Kontrola znanej geometrii (osobny materiał)
Przed uruchomieniem zapisano protocol.json: 12 masek z każdego P2/P3/P4 (36 źródeł, seed 51085); cyfrowy podział każdej na dwie połówki komplementarne po trójkątnej krawędzi amplitudy 0,10,20,30,40 px. 180 dokładnych pozycji i 1080 błędnych położeń z tymi samymi maskami: ±30/45 px pionowo, ±20 px poziomo. Znamy prawidłowe położenie z konstrukcji. To cyfrowe podziały fizycznych masek, nie nowe fizycznie pocięte podwójne ścinki. Powtórzenia tej samej maski nie są niezależnymi próbami. Reguła maska+kolizja używa limitu 2% rzeczywistej powierzchni mniejszej maski; wybrano go przed wykonaniem kontroli, nie stroimy wg wyniku.

| Reguła | Dokładne położenia zaakceptowane /180 | Błędne przesunięcia zaakceptowane /1080 |
|---|---:|---:|
| Tylko prostokąt |108|333|
| Prostokąt + maska (stara) |99|117|
| Maska bez prostokąta |165|118|
| Maska + kolizja <=2% |165|80|

Wzrost odzysku cyfrowego 66/180 (+36.7 p.p.), 37 mniej błędnych przesunięć dla maska+kolizja w porównaniu ze starą. Wszystkie 80 pozostałych błędów nowej reguły to przesunięcia poziome (33/180 w lewo i 47/180 w prawo; pionowe 0/720). Kształt sam nie rozstrzyga pozycji, a nawet idealne maski mogą dać niejednoznaczność poziomą. Dla amplitudy 30/40 stary próg odrzuca 72/72 dokładnych położeń, sama maska akceptuje 66/72. 15 dokładnych przypadków odrzuconych także przez maskę (w tym ograniczenia overlap lub niska wspólna powierzchnia); nie zmieniano kryteriów. Wyniki nie są trafnością na rzeczywistych dokumentach.

## Decyzja
Potwierdzono mechanizm fałszywego odrzucania przez prostokąt. Nie promujemy prostej maski ani twardego limitu 2%: fizyczne referencje mają niepewność rejestracji, segmentacji i skali, a maska nie dowodzi właściwego położenia. Bramka P5 bez zmian, S10bc wstrzymany. S10bb5: kandydacki kalibrator tolerancji niepewności (soft overlap, brzegi alpha, wielohipotezowe XY i rozróżnienie kolizji z artefaktem rejestracji) kalibrować tylko na osobnym materiale rozwojowym P2–P4; testować na odłożonych fizycznych pozytywach i negatywach z prawdziwymi różnymi ID, a nie tylko przesunięciach. Przygotować nowy protokół i zatwierdzić przed nową, odłożoną walidacją; P5 nadal niezależnie nierozstrzygnięte. Nie zmieniono modelu i nie generowano predykcji P5. Audyt dryfu: zakres weryfikowalnej rekonstrukcji bez zmian.

## Regresja
658/658 (4 nowe), 13.800 s, PyTorch 2.6.0+cpu i OpenCV 5.1.0.95. Pierwsza próba jednostkowa oczekiwała dokładnie -40 px bbox dla cyfrowej krawędzi 40 px; rzeczywisty raster ma -39 px z powodu dyskretyzacji. Skorygowano asercję na <=-39, zachowując ścisły test odrzucenia bbox i zerowej kolizji; pełny ponowny przebieg OK. Nie zmieniono metody.

## Reprodukcja
```bash
PYTHONPATH=/tmp/repaper-deps python current/geometry_s10bb4.py bb4 p2 p3 p4
PYTHONPATH=/tmp/repaper-deps python current/review_s10bb4.py . bb4/review_join.json
python current/report_s10bb4.py bb4 bb3/review output/RePaper_S10bb4_audyt.png
```
CSV recenzentów są oddzielnie zapisane. Pełne syntetyczne pomiary w paczce audytowej.
