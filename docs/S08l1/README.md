# S08l.1 · Kontrola adresów wzorców po zgłoszeniu D002/736

**v0.9.12 · 17 grudnia 2026. Wycofujemy ocenę i ranking S08l.** Skan oryginalny był właściwy, lecz program dobierał także fragmenty innych wierszy. Użyto tej samej procedury do etykiet treningowych D3 i testowych D2. Stare wagi i wyniki pozostają zapisem historycznym. Żaden wynik nie uzasadnia automatycznego uzupełniania treści.

[Protokół](protocol.md) · [Podsumowanie stron](summary.csv) · [Każdy fragment D2](D2_audit.csv.gz) · [Każdy fragment D3](D3_audit.csv.gz) · [Wpływ wyboru wzorca](sensitivity.csv)

## Odtworzenie błędu

Oba otrzymane obrazy wskazują okno 736, ostatnie z 442 w D002. Na styku pasków 27 i 28 w rekonstrukcji S08i (x = 2306, y = 2336) widać końcowe „s” słowa „this”. S08l pobrał z D002.TIF „h” w „each” z poprzedniej linii. Kolejność pasków 1–28 jest poprawna, ale ich położenie pionowe odbiega od globalnego dopasowania. Adresy dotyczą układu po wyrównaniu całej strony.

| Źródło lokalizacji | Przesunięcie x | Przesunięcie y |
|---|---:|---:|
| Dawne okno 32 × 32 | −23 | −9 |
| Sąsiedztwo z lewego paska | −21 | +53 |
| Sąsiedztwo z prawego paska | −28 | +49 |

Średnie przesunięcie do podglądu to (−24, +51), o 60 px niżej. Nie przypisujemy tego okna do wyniku pikselowego. Także w pierwszych oknach D002 wystąpiły pomyłki. Np. fragment 5 „certain” zestawiono ze „state”, a 7 „state” z „particular”. Dla obu brakuje nadruku na jednej stronie potrzebnego do sprawdzenia.

**Przyczyna.** S08l szukał lokalnego maksimum w promieniu tylko 24 px wokół pozycji z dopasowania globalnego. Prawdziwy wiersz nie był dostępny. Podobieństwo ocalałych części litery w małym oknie wystarczyło do akceptacji. Wycinek 736 miał nawet status mocnego dopasowania w dodatkowej analizie. Kontrola nazwy strony, kolejności, maski i powtarzalność obliczeń nie dowodzą tożsamości litery.

Wszystkie 5755 par w wyeksportowanym HTML odtworzono z osadzonego PNG. Kolejność, pola adresowe, piksele skanów, dawne wzorce, maski i proponowany nadruk zgadzały się z plikami obliczeniowymi. SHA-256 sprawdzonego HTML wynosi `849ebe24e8208d1b66afecc34b8e24bbdb88001d94395feb827f749947951454`. Błąd powstał przed eksportem.

## Zasięg i kontrola

Nowa procedura weryfikuje przyjęte wcześniej okna. Pomija 40 wierszy wokół badanej litery i korzysta z otoczenia powyżej i poniżej osobno na obu paskach, przy zakresie ±96 px. Wymaga wyraźnego maksimum na obu stronach. Ocenę pikseli dopuszcza przy zgodności obu lokalizacji do 2 px, dodatkowej kontroli widocznego nadruku i zgodności styków w S08i. [Kryteria i ograniczenia](protocol.md) zapisano po obejrzeniu D002, przed przeliczeniem korpusów. To metoda diagnostyczna.

| Zbiór | Dawniej ocenione | Ostrzeżenia o dużym przesunięciu | Dopuszczone po kontroli |
|---|---:|---:|---:|
| D002 w D2 | 442 | 45 | 150 |
| D2, 20 stron | 5755 | 450 | 2042 |
| D3, 100 stron | 21 315 | 4691 | 2090 |

Pierwszy wiersz stanowi część drugiego. Ostrzeżenia dotyczą dawnego adresu. Ostatnia kolumna dotyczy ponownie ustalonego adresu, więc może obejmować poprawione przypadki. Ostrzeżenia nie oznaczają potwierdzonych zamian znaków. Odrzucenie oznacza niewystarczającą pewność. Wiersze CSV mają rozłączną klasyfikację dawnego adresu. `near` oznacza zgodność do 3 px, `displaced` duże przesunięcie, `split` różnicę między paskami powyżej 8 px, `unresolved` brak dwóch wiarygodnych wskazań, `uncertain` pozostałe sytuacje. Tylko `usable=1` ma nowy adres przeznaczony do dodatkowego pomiaru.

**Kontrola wrażliwości.** Na 39 002 z 215 178 ocenianych dawniej pikseli D2 zamrożone predykcje porównano z nowymi wzorcami. F1 wynosi 78,30% dla sieci bez dyfuzji, 71,04% dla dyfuzji i 41,98% dla interpolacji. Na tych samych pikselach przy starych adresach było to 78,00%, 71,02% i 43,17%. Zmiana względem pełnego S08l wynika w dużej mierze z selekcji innych przypadków. Test ma obciążone wagi i obejmuje tylko 18,13% dawnych pikseli. Nie jest podstawą do ponownego wyboru modelu.

**Następny krok.** Skorygować geometrię poszczególnych pasków przed wydzielaniem luk. Sprawdzić ręcznie zaślepioną próbę wycinków D3 i D2 z pełnym wierszem oraz kontrolą sąsiednich słów. Oddzielić ocenę adresu od oceny braków i sprawdzić, czy po wyrównaniu szczelina nadal odpowiada ubytkowi na oryginale. Dopiero po kontroli etykiet powtarzać trening. Nie korzystać z oryginału przy składaniu dokumentu ani wnioskowaniu.

## Odtworzenie

Potrzebne są archiwum DeepRec oraz odtworzone pliki S08i i S08l z [historycznej procedury](../S08l/README.md). Nie modyfikujemy starych predykcji. W poleceniach można podstawić katalog mozaik S08k zamiast raw8i. Repozytorium nie zawiera skanów. Prywatny raport wymaga ReportLab i Inter.

```sh
sha256sum -c docs/S08l1/fixed.sha256
python verify_html_s08l1.py ../final8l/RePaper_S08l_przyklady.html ../ai8l
python context_s08l1.py ../archive8i.zip ../raw8i ../ai8l
python audit_s08l1.py ../archive8i.zip ../raw8i ../ai8l
mkdir -p ../fix8l
python review_s08l1.py ../archive8i.zip ../raw8i ../ai8l ../fix8l
python -m unittest discover
```

## Czy w ogóle brakuje papieru?

S08i ustawiał środki pasków na podstawie mediany szerokości i prostował każdy pasek jako całość. Miejscami widoczne maski na siebie zachodzą, gdzie indziej pozostaje szczelina. Nie mierzyliśmy szerokości cięcia ostrza. Maska może też pomijać krawędź papieru. Położenie masek na wspólnym obrazie nie jest pomiarem fizycznej utraty tuszu.

D002/736 daje konkretny kontrprzykład dla założenia, że pusty piksel trzeba wygenerować. Na wysokości 32 wierszy litery maski są oddalone o 8–10 px. Zbadaliśmy szerszy odcinek o wysokości 224 px. Maksymalne przesunięcie prawego obrysu w lewo do pierwszego kontaktu to 7 px. Po tej operacji lokalne odległości wynoszą 1–3 px. Zachowano wszystkie wartości obrazu obu pasków na badanym odcinku. Nie użyto oryginału do wyboru przesunięcia. Na wysokości 1024 px obrysy już się stykają. Nie można stosować tego przesunięcia do całej strony. To eksperyment diagnozujący wpływ geometrii, bez dowodu rzeczywistej utraty pozostałych 1–3 px. [Wrażliwość na rozmiar otoczenia](contact.csv).

```sh
python contact_s08l1.py ../archive8i.zip ../raw8i ../ai8l ../fix8l
```

[Plan przejścia do rzeczywistych ścinków dwuwymiarowych](crosscut.md)
