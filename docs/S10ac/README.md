# S10ac · rzeczywiste maski, domknięcie XY i kolizje
18.12.2026 · v0.10.57. [Protokół](protocol.md) · [Wyniki](results.json) · [Liczebności](witness_stats.json).
Odzyskano DARPA_Puzzle1_400dpi.zip ze skanami i regionami z S01c (SHA256 f631a4c062a750f0d3cbc6f7ebcdb81d45b13cc3a43006628f4d0175554f0602); wszystkie wewnętrzne sumy kontrolne poprawne. Zainstalowano OpenCV 5.1.0 i PyTorch 2.16.0 CPU. Oryginalny context_s09e.images odtworzył dokładnie h,d wszystkich 378 orientacji 189 ścinków. Alternatywny port NumPy zgodny w h,d, ale nie pikselowo (3/189 identycznych), nie użyto do wyników. Zachowujemy rectified_cv.npz w pomiarach. 
Pełna enumeracja zamrożonych czwórek, 1333 fizycznych wystąpień, dla każdego określono dwa przesunięcia D, kolizję wszystkich par w obu położeniach. Wszystkie 1333 miały mierzalne pozycje. Nie zmieniano rankingów lokalnych, zachowano oryginalną formułę wsparcia tylko dla czwórek przepuszczonych przez wariant.
| Wariant (waga 1) | Wystąpienia czwórek | Wspierane propozycje /4248 | Top1 /72 | Top3 /72 |
|---|---:|---:|---:|---:|
| S10aa |1333|1100|23|25|
| XY 8/16 px |882|749|23|25|
| XY 8/16 px, kolizja 1% |15|15|21|25|
| XY 12/32 px, kolizja 3% |518|468|23|25|
| XY 12/32 px, kolizja 3%, wzajemność |230|220|23|25|
Wariant 3% ma szersze progi XY, nie jest podzbiorem XY 8/16. Waga 2 daje te same wartości trafień. Bazowy rank bez premii 21/72, top3 25/72. Dwa zyski to ta sama para fizyczna 25–48 w dwóch zwrotach. Brak strat względem rankingu bez premii; wariant 1% traci zysk S10aa. Wszystkie 20 permutacji krótkich styków dla każdego wariantu przy wadze 1 daje 21/72, nie stanowi formalnej niezależnej walidacji.
Przykład po wyniku: root 48→95, czwórka [48,95,67,117] (indeksy orientacji od 0), błąd poziomy 1 px, pionowy 2 px, maksymalna kolizja 1,639%. Wsparcie odpada przy 1%, przechodzi 3% i wzajemność. Wcześniejszy częściowy klucz potwierdza górną parę i jeden krótki styk, nie dwa pozostałe. Nie nazywamy czwórki potwierdzoną. Główna redukcja 1100→220 dotyczy wsparcia, a nie usunięcia kandydatów z archiwum. 
**Decyzja:** bez promocji. S10ad: połączyć geometrycznie zgodne czwórki w układy 2×3 i weryfikować wspólne pozycje oraz kolizje wszystkich sześciu masek, następnie generować zróżnicowane top3 do niezależnej oceny wizualno-semantycznej. S10d bez zmian. Nie dopasowywać parametrów do tego samego dokumentu.
Powtórzenie z katalogu repo: python cycle_s10ac.py generate . ../y ../aa ../ac/rectified_cv.npz ../ac; python cycle_s10ac.py assess . ../y ../aa ../ac/rectified_cv.npz ../ac. Maski odtwarza funkcja geometry_s10ac.restore(folder, geom, out). Zachować sumy przed oceną. Pełna regresja 508/508, w tym 6 nowych testów.
