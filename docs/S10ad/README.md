# S10ad · wspólna geometria sześciu ścinków
18.12.2026 · v0.10.58. [Protokół](protocol.md) · [Liczebności](counts.json) · [Wyniki](results.json).
Odtworzono dokładnie czwórki side=0 S10ac z zamrożonych top12/top5 i rzeczywistych masek. Dwie sąsiednie czwórki mają wspólny krótki styk; sześć różnych fizycznych ścinków. Dla par lokalnie zgodnych rozwiązano układ 7 wektorów przesunięcia w jednej przestrzeni, zaokrąglono pozycje i sprawdzono 15 par masek. Brak optymalizacji progów, brak klucza podczas generowania.
| Wariant | Fizyczny graf | 20 permutacji: min–max |
|---|---:|---:|
| Wszystkie grafowe 2×3 |249|77–147|
| Lokalnie zgodne obie czwórki |36|1–19|
| Globalne XY 12/32, kolizja <=3% |24|1–14|
| Globalne i lokalna wzajemność |7|0–3|
| Globalne, kolizja <=1% |0|0|
Globalny wariant to 20 korzeni (20 różnych fizycznych ścinków); 3 mają kilka grup (2,3,2), tylko jeden ma różnych pierwszych sąsiadów. Na 72 korzeniach z częściową referencją pokrycie 5/72, top1 i oracle top3 po 1/72. Dla najwyżej ocenionych grup na wszystkich 20 korzeniach 2 wystąpienia potwierdzonych długich styków i 2 krótkich (zależne, mogą się powtarzać). Nie ma klucza całej szóstki; pozostałych styków nie klasyfikujemy jako błędnych ani poprawnych. Globalna geometria zawęża archiwum, ale nie jest skutecznym obowiązkowym filtrem wszystkich korzeni. Kontrole null mają 1–11 korzeni, 19/20 bez potwierdzonego pierwszego styku na rank1 i top3, jedna z jednym. Nie jest to formalna niezależna walidacja.
Zamrożono 3 anonimowe plansze, łącznie 7 układów. Pakiet ślepy zawiera tylko plansze i instrukcję; klucz mapowania oddzielony. Ocena niezależna jeszcze nie wykonana; próbka bardzo mała, nie interpretować jako walidacji modelu. 
**Decyzja:** bez promocji. Zachować archiwum top12 i czwórki. S10ae: niezależna ślepa ocena 3 plansz (z możliwością odrzucenia wszystkich), następnie adaptacyjne rozszerzanie czwórek pojedynczym ścinkiem zamiast wymuszania dwóch nowych równocześnie; porównać pokrycie i liczbę błędów znanych. S10d bez zmian. 
Powtórzenie: python groups_s10ad.py generate . ../y ../aa ../ac ../ad; python groups_s10ad.py assess . ../y ../aa ../ac ../ad. 514/514 testów, 6 nowych.
