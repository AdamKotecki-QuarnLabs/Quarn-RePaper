# S10q — miękkie dowody przeciw wspólnej stronie
18.12.2026 · v0.10.45. Pytanie: czy obrazowe duplikaty pomagają rozdzielić dwie strony mimo identycznej typografii?
## Protokół
3 nowo wygenerowane kosze C, po 64 fragmenty z dwóch stron 6×6 (po 4 brakujące pola na stronę). Równa typografia DejaVu Sans 11.5 pt, stały początek linii x=16 mm, y=32 mm i interlinia 7.7 mm, bez zawijania. Q1 wersje formularza ze wspólnymi liniami, Q2 powtarzane formuły wewnątrz strony i zmieniona kolejność między stronami, Q3 różne tematy, sztucznie powtarzane linie. Są to kontrolowane stres-testy, nie reprezentatywna próbka naturalnych dokumentów. Cyfrowa symulacja S10b z rozmyciem, szumem, obrotem i segmentacją; A/B techniczne, wyłączone przed OCR/rankingiem. Seed pozycji 61351–61353, generacji obrazu 20261301–20261303; identyfikatory losowe. Klucz poza katalogiem obserwacji.
Detektor D: współczynnik Dice (2×wspólny atrament / suma atramentu) binarnych obrazów 180×240, margines 6 px, subsampling 2, przesunięcia ±1 w zmniejszonej siatce, obroty 0/180, odrzucenie <60 pikseli atramentu. Repulsja R=clip((D−.65)/.35,0,1). Próg ustalony przed oceną, niekalibrowany; nie jest prawdopodobieństwem. Rank G z S10p. Porównania G−R, G−2R i learned−R; bez twardych blokad. Zbalansowane cięcie 8×2500 zamian jak S10p, stałe przesunięcie wag usuwa ujemne wartości bez zmiany optimum przy równych rozmiarach. Modele style_only/text_only/rank_only: zamrożony MLP S10p z wyzerowaniem standaryzowanych cech spoza wybranej grupy (zastąpienie średnią treningową), nie osobny trening; occlusion może tworzyć wejścia poza rozkładem. Rank i trigramy jako niezależne baseline. Zamrożone predykcje i SHA przed odczytem współrzędnych testowych przez evaluator. Top3: różnica co najmniej 4 przypisań modulo zamiana stron, do 3 różnych startów. Losowy rozkład kontrolny: 1000 zbalansowanych podziałów.
## Wyniki
| Metoda | Q1 AUC / przypisania | Q2 | Q3 | suma przypisań |
|---|---:|---:|---:|---:|
| rank | .504 / 34 | .504 / 32 | .521 / 34 | 100 |
| lexical | .491 / 32 | .492 / 34 | .565 / 34 | 100 |
| learned | .516 / 34 | .498 / 32 | .448 / 34 | 100 |
| style_only | .509 / 34 | .511 / 42 | .507 / 34 | 110 |
| text_only | .509 / 34 | .508 / 38 | .435 / 34 | 106 |
| rank_only | .489 / 32 | .492 / 36 | .501 / 34 | 102 |
| G−R | .514 / 34 | .504 / 32 | .521 / 34 | 100 |
| G−2R | .516 / 32 | .504 / 32 | .521 / 34 | 98 |
| learned−R | .516 / 34 | .498 / 32 | .448 / 34 | 100 |
Średnie przydziały losowe 35.336/35.184/35.042, 95 percentyl 40 w każdym koszu; suma średnich 105.562/192. Wynik style_only Q2 42 nie oznacza potwierdzenia po wielokrotnym porównaniu. Q3: po wyrównaniu fontu i leadingu, stary MLP nie dał sygnału dla różnych tematów. Nowe strony są jednak bardziej powtarzalne niż S10p, nie jest to izolowany eksperyment przyczynowy typografii. 
Q1: 23 wykryte pary, wszystkie różne strony i ta sama pozycja (23/28 dostępnych par homologicznych); 0 przypadków tej samej strony. Q2 i Q3: 0 par spełniających próg, więc nie dowiedziono ogólnej odporności na powtórzenia. W Q1 najlepszy podział rozdziela tylko 1/23 takich par dla rank, 2/23 G−R, 3/23 G−2R i 4/23 learned−R. R nie jest egzekwowane, może ulec przewadze wielu dodatnich styków. Same pary alternatyw nie identyfikują, która wersja należy do której strony. Oracle top3 (niedostępny w praktyce) nie podnosi learned−R powyżej 34/34/34. 459/459 testów. Test detektora sprawdza wysokie, ale nie idealne podobieństwo po dyskretyzacji obrotu (>.90).
## Decyzja
Bez promocji. Nie podwyższać wagi na podstawie tych samych trzech koszy. S10r: pary duplikatów traktować jako kandydatów na tę samą współrzędną na dwóch niezależnych planszach; szukać wspólnie pozycji i przynależności, synchronizować lokalne konteksty styków między planszami, zachować trzy różne warianty przypisania. Porównać na nowych testach z naturalniejszymi wersjami dokumentów; raportować odrębnie detekcję par, pozycję i przypisanie. Pilotaż fizyczny S10d nadal czeka na skany. Cel i architektura nadrzędna niezmienione.
