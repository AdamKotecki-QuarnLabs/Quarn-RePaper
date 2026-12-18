# S10u — ślepa selekcja lokalnych perturbacji top3
18.12.2026 · v0.10.49. Pilot wtórny na koszu T2 z S10t (64 fragmenty dwóch stron, 93 rzeczywiste styki). Nie jest to nowy kosz ani niezależna replikacja. Znane są wcześniejsze wyniki zbiorcze; agenci nie otrzymali klucza, mapowania ani punktacji, izolacja proceduralna, nie systemowa. Nie użyto konkretnego Terra.
## Protokół
Start z tych samych trzech stanów A2 S10t. Dla każdego rodzica enumerujemy 2556 prób zamian pól (także niedozwolone liczone jako próby, bez zmian), 180 ruchów całych pasów (cykliczne przesunięcia i zamiany rzędów/kolumn). Zachowujemy rodzica, najlepszą zamianę oraz najlepszy ruch pasów wg A2. Dwa ramiona, dwie rundy po 8208 prób, 16416 na ramię; rozmiar kosza 9 w każdej rundzie, w R2 semantycznym 7 unikalnych układów. Kontrola wybiera trzy nieidentyczne wg A2, semantyka wybiera trzy po obejrzeniu dwóch pełnych renderów na hipotezę. Dwóch świeżych agentów (po jednym na rundę), etykiety losowe, odrębne rankingi, nieznane punkty i klucz; żaden nie deklaruje pełnej rekonstrukcji. R2 rankingi kontrolny oraz semantyczny liczone także na puli potomków semantyki (diagnostyka bez dodatkowych prób). Zamrożenie plików po obu rankingach i przed ponownym odczytem współrzędnych klucza. Brak twardych blokad poprawności.
## Wyniki
| stan | styki/93 | pozycje/64 | strony/64 | oracle top3 styki/poz./strony |
|---|---:|---:|---:|---:|
| start |44|14|36|44/16/36|
| R1 kontrola |41|14|36|44/16/36|
| R1 agent |44|14|36|44/16/36|
| R2 kontrola |41|14|36|42/14/36|
| R2 pula agenta + A2 |45|14|36|45/16/36|
| R2 agent |45|14|36|45/14/36|
R1 agent J>P>R, niska pewność: J rodzic, P zamiana +1/-1 prawdziwy styk, R pas +0/-0. R2 agent S>K>M, niska pewność: S zamiana +1/-0, K i M pasy +0/-0. R2 etykiety K/L i M/P zduplikowane, agent poinformowany przed zamrożeniem, wybrał trzy unikalne. S to także top1 A2 w puli potomków agenta. Wniosek: efekt retencji rodziców, nie przewaga końcowego rankingu semantycznego; kontrola utraciła 3 styki względem startu, agent uzyskał 1 dodatkowy. R2 różnica +4 styki (9,8% wzgl. kontroli), ale +1 vs start; pozycje i przypisania bez zmian. Brak dowodu uogólnienia; powtórzenie T2 może być obciążone znajomością wcześniejszego eksperymentu, choć sędziowie nie widzieli tych wyników. 474/474 testów.
## Decyzja
S09i pozostaje referencją, S10u nie promujemy. Drugi z trzech cyfrowych sprintów po przeglądzie S10s. S10v: świeże kosze o podobnych i różnych tekstach, kilka seedów, rozdzielić selekcję rodzica, końcowy ranking oraz oracle pokrycia. Przegląd strategii, bez dalszej optymalizacji na T2. Fizyczna S10d czeka na skany. Zakres produktu niezmieniony.
