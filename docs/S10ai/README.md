# S10ai · niezależna weryfikacja podmiany
18.12.2026 · v0.10.63 · [protokół](protocol.md) · [wynik](summary.json) · [audyt](audit.json).
Odtworzono v0.10.62 z kopii o zgodnym MD5 oraz pakiety AH z Biblioteki. Sprawdzono zamrożone hashe plansz i mapowania oraz tożsamość audytu i wyborów w repo. Wygenerowano dokładne wycinki dwóch stycznych propozycji (bez przeskalowania), zamieniono litery i kolejność przypadków. Agent bez historii widział 7 plansz i instrukcję, nie klucz, powody poprzedniego agenta ani oznaczenia lidera. Wszystkie 7 podmian zaakceptowane; 4 wysokie, 3 średnie pewności, zero odmów.
| Metryka | Geometria | Proposer | Weryfikowany proposer |
|---|---:|---:|---:|
| Potwierdzone /9 dostępnych |3|6|6|
| Odzysk /6 |0|4|4|
| Ochrona /3 |3|2|2|
| Zmiany /12 |0|7|7|
W AH 04, AI 07, obaj agenci wybrali zamiast potwierdzonego lidera alternatywę bez potwierdzenia. Nie oznacza to dowodu jej błędności, ale utratę istniejącego dowodu. W AH 03 i 05 zaakceptowane zmiany również nie mają potwierdzenia. Cztery odzyski utrzymano. Zgoda odrębnych agentów na tych samych obrazach nie jest niezależnym dowodem fizycznym. Próba diagnostyczna wzbogacona kluczem, jedna strona; nie jest to oszacowanie skuteczności populacyjnej.
**Decyzja:** bez promocji. Nie zwiększać liczby takich samych ocen jako jedynego zabezpieczenia. S10aj: niezależny dowód z pikseli i kontrola przesunięć (perturbacje położenia tego samego styku), bez klucza przy obliczaniu punktacji; porównać, czy ranking styku jest stabilny i czy wybór da się uzasadnić lokalnym dopasowaniem linii/pisma. Ocenić po zamrożeniu na szerszej puli potwierdzonych kierunków z DARPA oraz kontroli przesunięć; nie wybierać progu na AH04. S10d bez zmian. 538/538 testów (4 nowe); środowisko odtworzone: OpenCV 5.1.0, PyTorch 2.16.0 CPU.
Powtórzenie: python verify_s10ai.py generate ../ah ../ai; python verify_s10ai.py assess ../ah ../ai.
