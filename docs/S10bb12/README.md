# S10bb12 — grupowe ruchy, OCR i audyt transformacji
19.12.2026 · v0.10.93 · diagnostyka pomocnicza, brak promocji.

## Protokół i zakres
[protocol.json](protocol.json) zapisany przed obliczeniami. Dwie strony CUMCM 3/4 z ujawnionym w S10bb11 kluczem (ponowne użycie = eksploracja, nie nowy test heldout). Predyktor otrzymał anonimowe macierze krawędzi i trzy istniejące układy; klucz nie jest wejściem. Trzy ramiona po 6000 pełnych ocen kosztu na każdą z trzech hipotez, 18000 na ramię/stronę. Ziarna jednakowe na ramiona, ruchy i liczba zmienianych krawędzi różne; równy budżet ocen, nie równy czas CPU ani liczba poruszonych fragmentów. Pula bez duplikatów, zapis predykcji i SHA przed uruchomieniem oceny. Na angielskiej stronie 4 dodatkowo rankowanie dziewięciu układów przez OCR. Bez semantycznego LLM. PairingNet diagnoza referencji, nigdy predykcja z klucza.

## CUMCM — ruchy grup
Single = zamiana 2 ścinków; group = zamiana całych wierszy/kolumn, dwóch nieprzecinających się równych prostokątów albo cykliczne przesunięcie wiersza/kolumny. Są to grupy jako ruchy geometryczne, nie grupy potwierdzonego sąsiedztwa. Mixed = 50% pojedyncze i 50% grupowe. Akceptacja tylko ścisłego spadku sumy znormalizowanej różnicy L1 na krawędziach S07.

| Strona | Metoda | Oceny | Przyjęte ruchy (wszystkie trzy) | Najlepszy koszt | Prawidłowe styki top1 /388 | Unia poprawnych styków top3 /388 | Dokładne pozycje top1 /209 |
|---|---|---:|---:|---:|---:|---:|---:|
| 3 | S10bb11 | — | — | 33.397 | 169 | 252 | 0 |
| 3 | Single | 18000 | 28 | 32.259 | 172 | 253 | 0 |
| 3 | Group | 18000 | 3 | 33.397 | 169 | 250 | 0 |
| 3 | Mixed | 18000 | 8 | 33.288 | 170 | 253 | 0 |
| 4 | S10bb11 | — | — | 30.285 | 137 | 210 | 2 |
| 4 | Single | 18000 | 47 | 29.378 | 135 | 211 | 0 |
| 4 | Group | 18000 | 2 | 30.099 | 137 | 210 | 2 |
| 4 | Mixed | 18000 | 34 | 29.755 | 136 | 209 | 3 |

Group częściej nie wykonuje ruchu (580/18000 w obu stronach), Mixed 295/18000, Single 0. Żaden wariant nie poprawił wyraźnie obu stron; brak testu istotności statystycznej (tylko 2 strony). Agregat top1: 306→307/776 (single), 306 (group), 306 (mixed). Nie sumować różnych układów jako jednej rekonstrukcji. W szczególności nie twierdzimy, że grupowe ruchy spójnych komponentów zostały sfalsyfikowane — badano losowe prostokąty/wiersze i akceptację monotoniczną. Utknięcie w lokalnym minimum.

### OCR niezależny od geometrii (tylko angielski zał. 4)
Tesseract 5.5.0 eng PSM 6, score = suma liczby alfabet. znaków w tokenach z minimum 2 takimi znakami razy pewność OCR/100. Nie zapisano tekstu OCR ani obrazów. Geometria i OCR ranking osobno. OCR wybrał drugi układ ramienia group: score 808.77, 126 poprawnych styków, 0 dokładnych pozycji. Najlepszy układ group według geometrii: score OCR 736.72, 137 styków, 2 pozycje. Drugi wg OCR mixed top1: 764.00, 136 styków, 3 pozycje. To negatywny wynik naiwnej globalnej pewności OCR, nie ocena semantyczna przez LLM. Pewność OCR może nie odróżniać czytelnych wyrazów od ich złej kolejności. Angielski model nie został użyty na stronie chińskiej.

## PairingNet — jakość korespondencji referencyjnych
202 oznaczone pary i 55667 korespondencji autorów. Dla każdej dopasowanie właściwego obrotu i translacji (rigid) oraz właściwego obrotu, translacji, jednolitej skali (similarity), target -> source w pikselach skanu. Kryterium opisowe przed próbą: mediana błędu na odłożonych punktach <=3 px, p90 <=8 px, przecięcie masek <=2% powierzchni mniejszej z uwzględnieniem skali. Kontur wypełniany do maski. Nie są to produkcyjne progi, nie są niezależnymi etykietami. Pierwszy podział: sortowanie po source index i co piąty blok 10 punktów test; 43707 fit/11960 test. Jedna para 176 ma 960 indeksów źródłowych i tylko 1 docelowy; dopasowanie nierozpoznawalne. Pierwszy run zakończył się błędem na tej parze, zmieniono wyłącznie obsługę tego przypadku (invalid, niezaliczony w mianowniku), nie kryterium.

Pierwsza próba ujawniła, że 197 par ma powtórzenie indeksu docelowego między fit/test. Dlatego dopisano [strict_protocol.json](strict_protocol.json) przed wtórnym audytem: blokowo po unikalnych indeksach docelowych, z usunięciem z treningu źródłowych indeksów wspólnych z testem. 41990 fit/13677 test, 0 powtarzanych indeksów w obu osiach między fit/test. Odrębne indeksy nadal nie oznaczają niezależnych eksperymentów — punkty na tym samym konturze są skorelowane. 201 wykonalnych, 1 niewykonalna para. 

| Podział | Transformacja | Mediana z median błędu testowego (px) | Mediana z p90 (px) | Mediana kolizji | Spełnione łącznie /202 |
|---|---|---:|---:|---:|---:|
| Początkowy | Rigid | 1.257 | 2.457 | 0.298% | 197 |
| Początkowy | Similarity | 1.173 | 2.238 | 0.309% | 198 |
| Rozłączne indeksy | Rigid | 1.349 | 2.479 | 0.30% | 194 |
| Rozłączne indeksy | Similarity | 1.263 | 2.315 | 0.31% | 195 |

W ścisłym audycie: similarity 197/202 spełnia oba kryteria residuum, 199/202 kolizję, 195/202 oba. Mediana skali 1.0004. 7 par nie spełnia łącznej diagnostyki (w tym 1 niewykonalna). Rozluźnienie skali niewielka poprawa, żadna promocja. Są to **transformacje fit klucza**, nie odzyskane przez algorytm z anonimowych konturów. Nie ma negatywów i niezależnej kontroli prawdziwości par. Nie liczymy 195 jako potwierdzonych maszynowych styków S10d.

## Wnioski, dryf i następny krok
- Ruchy arbitralnych prostokątów nie dały przewagi; proponujemy tworzyć komponenty grafu z ograniczeniem konfliktów i orientacji na podstawie silnych, wzajemnych dopasowań, a dopiero potem rozważać ich przemieszczanie. Nie zmieniamy modelu na podstawie 2 ujawnionych stron.
- Naiwne OCR confidence nie jest kryterium semantycznym. Następna próba może porównywać spójność tekstu między fragmentami i kontekst linii, zachowując top3 konkurencyjne układy.
- PairingNet ma 195 autorskich par z użytecznymi diagnostycznie transformacjami. S10bb13: oddzielny zaślepiony test lokalnego położenia na tych parach, estymacja transformacji bez indeksów korespondencji; następnie niezależna weryfikacja. Unlabeled != negative.
- Wszystkie cztery pliki predykcji/metadanych CUMCM oraz ścisły audyt PairingNet odtworzone bajt w bajt. 7 nowych testów, 717/717 pełnej regresji. SHA zamrożonego modelu, runnera i protokołu P5 zgodne. 0 predykcji P5 i 0 zmian klucza. 0 nowych par spełniających S10d. Cel, zakres, bramki i champion bez zmian.

## Reprodukcja
python group_s10bb12.py BB11/pred/cumcm3.npz BB11/input/cumcm3.npz OUT/cumcm3.npz (dla page 4 dodać --ocr). Ocena prywatna dopiero po SHA: python evaluate_s10bb12.py BB11/pred/cumcm3.npz OUT/cumcm3.npz BB11/private/cumcm3.json OUT/report3.json. Audyt: python pose_audit_s10bb12.py BB10/raw/real_dataset_all.pkl OUT/pose_strict.json --strict. Statyczny parser z S10bb11; nie deserializować pickle. We wszystkich pomiarach klucz referencyjny poza wejściem predyktora. Brak plików obrazowych w repo.
