# S10ba · zamrożenie transferu P5 i przygotowanie danych · v0.10.81
19 grudnia 2026. Przygotowanie walidacji, bez promocji.

## Zamrożenie
Po negatywnym S10az nie stroimy proporcji ani żadnego modelu na P2–P4. Przed otwarciem nowego źródła odniesienia zapisano protokół i skrót jego treści. Następnie zamrożono skróty kodu segmentera, generatora S10ay, deskryptora i lokalnego rankera S10aw. Porównanie old vs fused (0.70 shape + 0.30 paper) przy 200 orientacjach i maks. 50 fizycznych ID, native scale 1, wszystkie dotychczasowe progi oraz tolerancje XY 10/15 px. Bez uczenia i dostrajania. Kryteria numeryczne ustalone przed nowym kluczem: min 20 fizycznych par z zaostrzonego klucza (40 kierunków) z co najmniej 2 grup, fused Top50 XY >=30%, przewaga nad old >=10 punktów procentowych, Top12 nie gorsze. Progi pragmatyczne (nie gwarantują istotności statystycznej); niezależne potwierdzenie klucza i pełna regresja pozostają osobnymi bramkami, brak automatycznej promocji. Kierunki tej samej pary nie są niezależnymi doświadczeniami; nieznane pary nie są negatywami.
 
## Pozyskanie P5
Odzyskano publiczne archiwum z wcześniej udokumentowanego źródła konkursowego: http://www.johnculp.net/sc/dnloads/puzzle5.zip, 440 017 362 B, SHA256 zgodny z S10ak, CRC pełne. 20 TIFF 400 DPI. Segmenter identyczny jak P4 w pełnej rozdzielczości, zmiana prefiksu ID P5 (numer skanu w kolejności leksykograficznej nazw). OpenCV 5.1.0.95. 6237 regionów, 4 flagi review (prawdopodobne artefakty brzegowe lub bardzo cienki fragment); 6233 nieoznaczonych regionów potencjalnych ścinków. Mediana 60×156 px; P2–P5 razem 10 022 nieoznaczonych regionów (369+1105+2315+6233), nie zweryfikowane fizyczne ścinki. Poprzedni szacunek P5 6232 był ze skali 1/2, nie bezpośrednio porównywalny.
Próba wizualna 100 nieoznaczonych regionów (po 5 losowo z każdego skanu, seed 51081) i 4 flag: większość wygląda jak fragmenty papieru; fragmenty wąskie i pojedyncze resztki tła magenta pozostają potencjalnymi artefaktami, nie korygowano segmentacji po przeglądzie. Brak oszacowania precyzji/recall segmentacji. SHA256 CSV i każdego PNG, pełna paczka P5 poza repo.

## Referencja
PDF Winning Teams Submissions, 3 110 319 B, SHA256 b9e5557ab28a53296ee34827d221d650568d034f469b1108b4a3de1ea34661e7 zgodny z S10am. Strony PDF 6–8 zawierają odpowiednio trzy strony P5; wyodrębniono po dwa obrazy (oryginał i częściowa rekonstrukcja) bez pozostałych stron PDF. To dwa widoki tego samego dokumentu, nie niezależne dokumenty. Wstępna rejestracja tylko obrazu referencyjnego: SIFT, maska żółtego papieru w rekonstrukcji, stosunek odległości .78, RANSAC tolerancja 4 px, min 12 inlierów. Każda strona dała jedną grupę:
| Strona | Zgodne punkty | Skala rekonstrukcja/original | Mediana błędu px |
|---|---:|---:|---:|
| 1 |248|1.002|0.45|
| 2 |18|0.714|0.37|
| 3 |188|0.875|0.47|
Strona 2 bardzo niekompletna, lokalny model geometrii referencji nie gwarantuje pełnej poprawności. Skala absolutna skan→oryginał nie została zatwierdzona; wykryto około 44 px okresu liniatury w trzech oryginałach, ale próbna autokorelacja krótkich ścinków nie ujawniła wiarygodnego okresu. S10bb: kalibracja ze ścinków i obrazów, bez rankingu modelu; następnie niezależne dopasowanie szablonów do dwóch referencji, kontrola page/group, budowa roboczego klucza według S10ax. Nie istnieje jeszcze ani jeden zweryfikowany styk P5. Nie wykonano predykcji P5 i nie odczytano etykiet par.

## Oddzielenie klucza od predykcji
transfer_s10ba.py: trzy rozdzielone wywołania. `roots` wczytuje zapieczętowany klucz, sprawdza duplikaty fizycznych par, rejestrację, średnie dx/dy, strict z maski i status przeglądu, eksportuje wyłącznie posortowane indeksy orientacji korzeni, skalę i hash puli. `predict` przyjmuje wyłącznie plik korzeni, obrazy i manifest modelu; model nie dostaje ścieżki klucza, celów ani współrzędnych. Zapis i SHA wyników przed oceną. `score` porównuje hashe, budżety, tożsamość korzeni i klucza, mierzy ID/orientację/XY, raportuje wyniki osobno dla grup i fizycznych par, osobno ścisły klucz potwierdzony i diagnostykę; odrzuconych nie liczy. Hash nie dowodzi niezależności recenzenta ani chronologii; niezależna weryfikacja pozostaje wymagana.
Przygotowano również anonimowy pakiet dla recenzenta 19 par P2–P4 z S10ay: losowa kolejność, usunięto nagłówki z ID i statusem strict, dwie referencje na planszę, pusty CSV (confirmed/rejected/uncertain + uzasadnienie), mapowanie poza pakietem. Nie przeprowadzono niezależnej oceny w tej sesji. P5 analogiczna procedura po przygotowaniu klucza.

## Testy i następny krok
8/8 nowych testów, 26/26 z trzema poprzednimi sprintami. Pełna próba 569 pozycji, 552 bez błędu, 17 błędów importu torch (OpenCV dostępne w tymczasowej ścieżce z S10az). Brak pełnej regresji.
S10bb: ustalić skalę bez dostrajania modelu, dopasować ścinki P5 do obu obrazów każdej strony, ułożyć i zapieczętować kandydacki klucz z anonimowymi planszami; uzyskać niezależny przegląd przed rozstrzygnięciem. Dopiero S10bc: frozen prediction + score. Jeśli zbyt mały klucz, wynik wyłącznie eksploracyjny. Bramka S10d bez zmian. Audyt dryfu: cel udokumentowanej rekonstrukcji ścinków i brak generowania brakującego tekstu bez zmian.

## Reprodukcja
```bash
PYTHONPATH=/tmp/repaper-deps python current/prepare_p5_s10ba.py ba/puzzle5.zip ba/p5
PYTHONPATH=/tmp/repaper-deps python current/calibrate_p5_s10ba.py ba/ref ba/reference_calibration.json
# Po utworzeniu klucza i pliku key.json.sha256:
python current/transfer_s10ba.py roots ba/p5 key.json roots.json
python current/transfer_s10ba.py predict ba/p5 roots.json predictions.json ba/model.sha256
python current/transfer_s10ba.py score ba/p5 key.json roots.json predictions.json score.json ba/model.sha256
```
