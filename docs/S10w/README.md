# S10w · fizyczne paski, znikające fragmenty
18 grudnia 2026 · v0.10.51 · [plan](protocol.md) · [wyniki](results.json) · [próby](trials.csv)

Dostępny materiał D2/D001 (26 rzeczywistych pasków, pakiet RePaper_S01c_paski.zip, SHA-256 e6f1c330cda99e378dbd09887c9c5d112bd06331e11ea65d418de6470e49f2d7). Nie odzyskano pełnego archiwum D3 ani nowego fizycznego crosscut z pełnym kluczem. Wykorzystano znany wcześniej arkusz, nie dowód generalizacji. Klucz to porządek nazw plików wydawcy oraz losowane obroty. Skan oryginału nie trafia do metody. 

| Ubytki | Dostępne styki | Obrys: wzajemny poprawne/błędne | Obrys: próg 0,35 + 0,05 | Obrys: próg 0,50 + 0,10 | Druk: wzajemny | Obrys+druk: wzajemny |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 300 | 204/0 | 108/0 | 12/0 | 48/108 | 156/0 |
| 3 | 235 | 157/5 | 81/0 | 9/0 | 37/98 | 126/12 |
| 6 | 179 | 125/13 | 66/0 | 5/0 | 27/86 | 105/19 |
| 10 | 112 | 80/23 | 43/0 | 3/0 | 17/72 | 70/25 |
| razem | 826 | 566/41 | 298/0 | 29/0 | 129/364 | 457/56 |

Wszystkie 41 błędnych połączeń wzajemnego obrysu obejmowały co najmniej jeden bok bez zachowanego prawdziwego sąsiada. Próg umiarkowany zachowuje 36,1% dostępnych styków (298/826) bez zaobserwowanego błędu. Surowa metoda odzyskuje 68,5%. Próg ścisły praktycznie zatrzymuje składanie. Nie traktujemy 48 koszy jako 48 niezależnych dokumentów; to 12 losowań w każdym z czterech wariantów na jednej stronie. Atrament to profil jasności, nie ocena językowa. Wynik nie dowodzi wyższości obrysu nad semantyką. Nie ma generalizacji na ścinki krzyżowe, wielostronicowe ani niezależnego audytu.

**Decyzja:** bramka S10d bez zmian. Progi pozostają diagnostyczne. Dalsza praca na fizycznych danych: (1) odzyskać pełny zestaw DeepRec lub nowy niezależny zestaw; (2) rozdzielić próg wyboru do top3 od progu akceptacji; (3) sprawdzić boki krótkie na DARPA z częściową referencją, nie liczyć nieznanych jako błędów. Bez kolejnego strojenia symulatora.

Powtórzenie: `OPENBLAS_NUM_THREADS=1 python physical_s10w.py RePaper_S01c_paski.zip wynik`. Predykcje i klucz są osobnymi plikami, skrót predykcji jest zapisywany przed ich oceną. To podział logiczny w jednym procesie, nie niezależny operator.
