# S10az · retencja trafień w stałym budżecie · v0.10.80
19 grudnia 2026. Pilot, bez promocji.

## Protokół
3 realne zbiory DARPA P2–P4, 369/1105/2315 fizycznych ścinków, 7578 orientacji; 19 par roboczych (38 zależnych kierunków), 9 par ostrzejszych (18 kierunków). Zamrożony klucz S10ax, nie zmieniony w S10ay; nie jest niezależnym holdoutem. P5 nie odczytano. Weryfikacja sum SHA256 zapisanych list S10ay i tożsamości kolejności ścinków. Odtworzono listę starego deskryptora S10aw; w każdym korzeniu odtworzono dokładnie pełną listę końcową fused S10ay i każdy wynik starego generatora S10ax wide.

Każda strategia dostarcza dokładnie 200 różnych orientacji do tego samego lokalnego rankera i maks. 50 fizycznych ID (wybór najlepszego wariantu orientacji). Kwoty są ustalonymi prefiksami uszeregowanych list; duplikat orientacji usuwa się, a wolne miejsca uzupełnia cyklicznie z aktywnych list. Dwie orientacje tego samego ID zachowywane w puli. Kontrole 200 old/200 fused. Główna strategia 100 old + 100 fused, dodatkowo 150/50, 50/150, 50/100/50 old/fused/paper (diagnostyka). Nie ma dopasowania kwot do etykiet. Wagi, klucz i protokół zamrożone przed pomiarem. Oceniono po zapisaniu list i SHA. W rankerze identyczne procedury lokalnego przesunięcia i oceny S10aw, tolerancje XY 10/15 natywnych px. P2 ten sam BOX .5, P3/P4 skala 1. Równy budżet rankera, nie całkowity koszt generatora; odtworzono precomputed listy S10ay.

## Wyniki
Format ID / ID+orientacja / ID+orientacja+XY. Budżet 200 (Top4 tutaj z 200, nie należy porównywać bezpośrednio z Top4 przy 32 w S10ay).

| Klucz | Metoda | Orientacja w puli | Top1 | Top3 | Top12 | Top50 |
|---|---|---:|---|---|---|---|
| 18 | old | 3 | 0/0/0 | 0/0/0 | 1/0/0 | 4/2/2 |
| 18 | fused | 9 | 1/1/1 | 1/1/1 | 4/3/3 | 9/8/8 |
| 18 | balanced | 6 | 0/0/0 | 1/1/1 | 4/2/2 | 7/5/5 |
| 18 | old_heavy | 4 | 0/0/0 | 1/1/1 | 2/1/1 | 4/3/3 |
| 18 | fused_heavy | 6 | 1/1/1 | 1/1/1 | 3/1/1 | 7/5/5 |
| 18 | three_lane | 6 | 1/1/1 | 1/1/1 | 3/2/2 | 7/5/5 |
| 38 | old | 9 | 0/0/0 | 0/0/0 | 2/1/0 | 7/5/2 |
| 38 | fused | 18 | 1/1/1 | 1/1/1 | 5/4/3 | 15/14/10 |
| 38 | balanced | 13 | 0/0/0 | 1/1/1 | 5/3/2 | 12/10/6 |
| 38 | old_heavy | 12 | 0/0/0 | 1/1/1 | 2/1/1 | 8/7/4 |
| 38 | fused_heavy | 15 | 1/1/1 | 1/1/1 | 4/2/1 | 13/11/7 |
| 38 | three_lane | 14 | 1/1/1 | 1/1/1 | 4/3/2 | 13/11/7 |

W ostrzejszym kluczu suma logiczna trafień old i fused (nie metoda przy równym budżecie): 9/18 XY, orientacja w co najmniej jednej puli 10/18. W całym kluczu 11/38 XY i 21/38 orientacji. Balanced zachował 5/9 możliwych trafień i nie dodał nowego. W porównaniu z fused stracił 3/8 ostrzejszych trafień; nie odzyskał utraconego wcześniej P4. Fused_heavy i three_lane też 5/18. Old_heavy odzyskał 1 względem fused, ale utracił 6. W czterech pominiętych kierunkach głównej metody względem sumy logicznej właściwa orientacja nie weszła do puli: P2 #6 dir0 fused 197; P3 #1 dir0 fused 200; P3 #2 dir1 fused 174; P4 #7 dir1 old 128. To utrata pokrycia, nie wina ostatniego rankera.

| Zbiór | N ostrzejszy | Old Top50 XY | Fused Top50 XY | Balanced Top50 XY |
|---|---:|---:|---:|---:|
| P2 | 2 | 0 | 1 | 0 |
| P3 | 10 | 1 | 6 | 4 |
| P4 | 6 | 1 | 1 | 1 |

38 korzeni, 6 polityk; 45600 logicznych ocen orientacji (nie liczba pojedynczych lagów), wszystkie 228 pul miały dokładnie 200 elementów, 52.2 s end-to-end z I/O i profilami. Czas nie obejmuje generowania zamrożonych list S10ay. Brak pomiaru precyzji, całej strony czy niezależności obserwacji. Powtórne użycie tego samego niewielkiego klucza zwiększa ryzyko dopasowania.

## Decyzja
Główna hipoteza odrzucona. S10ay pozostaje najlepszym wariantem rozwojowym, nie promujemy. Nie stroimy ponownie kwot na P2–P4. S10ba: przygotować z góry zamrożony protokół ślepego transferu, zdobyć niezależną kontrolę klucza i osobną referencję P5. P5 pozostaje zamknięty do zablokowania modelu, kryteriów minimalnych i procedury oceny. Powrót do pętli konkurencyjnych top3 układów po weryfikacji jakości generatora (S10d bez zmian). Audyt dryfu: zakres i cel rekonstrukcji ze ścinków bez zmian; brakująca treść pozostaje luką.

## Testy
7/7 nowych, 18/18 z poprzednimi sprintami. Pierwsza pełna próba bez cv2/torch: 382 pozycje, 50 błędów importu. Zainstalowano OpenCV headless 5.1.0.95 w tymczasowej ścieżce /tmp/repaper-deps; ponowna próba: 561 pozycji, 544 bez błędu, 17 błędów wyłącznie importu torch. Próba instalacji torch CPU z indeksu PyTorch nie znalazła kompatybilnego pakietu w tym środowisku. Pełnej regresji (szacunkowo 624 testy) nie potwierdzono. Tymczasowe środowisko nie jest trwałe po zmianie sesji. Zapisano logi.
 
## Reprodukcja
```bash
python current/merge_s10az.py az ay p2 p3 p4
python current/summarize_s10az.py az
cd current && python -m unittest test_s10az test_s10ay test_s10ax -v
```
Wejścia: paczka S10ay (klucz, zamrożone listy, źródła) i trzy paczki ścinków S10al/S10am/S10aq. W repo wyniki i sumy kontrolne; pełne nowe listy w paczce pomiarowej.
