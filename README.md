# Quarn RePaper

Projekt badawczy QuarnLabs. Badamy, jak odtwarzać dokumenty z fragmentów papieru i jak wskazać, które części wyniku da się potwierdzić na skanach. Każde połączenie powinno dać się sprawdzić w materiale źródłowym. Brakująca treść pozostaje luką.

**S10bb12 · v0.10.93 · 19 grudnia 2026.** [Grupy, OCR i audyt transformacji](docs/S10bb12/README.md). CUMCM: ruchy grupowe bez przewagi, naiwne OCR wybrało 126 zamiast 137 styków. PairingNet: 195/202 par spełnia diagnostykę similarity na rozłącznych indeksach, mediana 1,26 px. 717/717; P5 zamrożone, brak promocji.

**S10bb11 · v0.10.92 · 19 grudnia 2026.** [Transfer pomocniczy](docs/S10bb11/README.md). PairingNet Top5 wygląd 153/404 vs geometria 6/404; Dunhuang fuzja makro Recall@5 33,85%; CUMCM pula top3 252/388 i 210/388 po udoskonaleniu, bez pełnego układu. 710/710; P5 zamrożone, brak promocji.

**S10bb10 · v0.10.91 · 19 grudnia 2026.** [Poszukiwanie pięcioma agentami](docs/S10bb10/README.md). Pobrano PairingNet (320 fizycznych obrazów, 202 pary), Dunhuang (119 rzeczywistych ścinków, 45 grup), CUMCM 3/4 (418 rastrów, 776 styków z kluczy uczestników). Nowe materiały pomocnicze; bramka maszynowych cięć krzyżowych bez zmian.

**S10bb9 · v0.10.90 · 19 grudnia 2026.** [Audyt klucza położeń](docs/S10bb9/README.md). 8 masek z ilustracji CCSD, 128 kontrolowanych modyfikacji z MAE > 0 wobec 8 dokładnych wklejeń; nie jest to walidacja transferu. 0 nowych dopuszczonych par, 704/704. P5 zamrożone; oczekujemy na nowe fizyczne dane.

**S10bb8 · v0.10.89 · 19 grudnia 2026.** [Pozyskanie danych i bramka przyjęcia](docs/S10bb8/README.md). 12 prób URL, 5 plansz LSU (154 deklarowane fragmenty ręcznie podarte), 8 regionów CCSD w ilustracji. 0 dopuszczonych nowych par; 693/693. Gotowe prośby do autorów. Blok walidacji.

**S10bb7 · v0.10.88 · 19 grudnia 2026.** [Transfer na krótkie krawędzie](docs/S10bb7/README.md). Top3 stary→nowy nadruk 54→48/357 przy 64 px, 66→106 przy 512 px. Fizyczne P4 Top3 ID+XY 0/6 każda metoda; bez promocji. 682/682; blok nowych fizycznych referencji.

**S10bb6 · v0.10.87 · 19 grudnia 2026.** [Nowa próba fizyczna pasków](docs/S10bb6/README.md). 122 paski DocDataset i 119 par klucza. Top3 S02 combined 27→47/119 dla stroke, MRR .236→.383, łańcuch 10→30; 0 pełnych stron, brak promocji na krótkie ścinki. 674/674 testów.

**S10bb5 · v0.10.86 · 19 grudnia 2026.** [Niepewność rejestracji](docs/S10bb5/README.md). 15 archiwalnych par, 360 podstawień; P4 średnia pozycja 13,17→11,17, MRR 0,10984→0,10454, top3 0/6. Bez promocji; 666/666 testów. Następnie nowe etykiety i sygnały komplementarne.

**S10bb4 · v0.10.85 · 19 grudnia 2026.** [Niezależny audyt geometrii](docs/S10bb4/README.md). Dwa świeże agenty: 2/5 P5 i 15/19 P2–P4 wizualnie potwierdzone. Kontrola cyfrowa: 99→165/180 dokładnych położeń, 117→80/1080 błędnych przesunięć dla maska+kolizja, lecz oba potwierdzenia P5 odrzucone przez 2%. 658/658; brak promocji.

**S10bb3 · v0.10.84 · 19 grudnia 2026.** [Poszukiwanie referencyjne](docs/S10bb3/README.md). 6233 regiony, 583 propozycje, 7 nowych lokalizacji (61 łącznie), 0 par zamrożonego klucza; 4/5 diagnostycznych przypadków spełnia progi maski mimo odrzucenia przez prostokąt. 654/654 testów. Priorytety zatwierdzone; [roadmapa](ROADMAP.md).

**S10bb2 · v0.10.83 · 19 grudnia 2026.** [Dwustopniowa kalibracja P5](docs/S10bb2/README.md). 1240 regionów, 54 zgodne lokalizacje na 3 stronach, 0 par; 647/647 testów. Następnie ukierunkowane wyszukiwanie sąsiadów.

**S10bb · v0.10.82 · 19 grudnia 2026.** [Pilotaż kalibracji P5](docs/S10bb/README.md). 3/80 zgodne lokalizacje, tylko strona 1; klucz i predykcje wstrzymane. PyTorch CPU działa, pełna regresja 641/641.

**S10ba · v0.10.81 · 19 grudnia 2026.** [Przygotowanie transferu P5](docs/S10ba/README.md). 6237 regionów, 6233 w puli, 3 strony referencyjne i zamrożony protokół; brak predykcji i klucza P5. 8/8 nowych testów.

**S10az · v0.10.80 · 19 grudnia 2026.** [Retencja w stałym budżecie](docs/S10az/README.md). Fused 8/18 XY, balanced 5/18; brak poprawy, bez promocji. 7/7 nowych testów; OpenCV odzyskane, pełną regresję blokuje torch.

**S10ay · v0.10.79 · 19 grudnia 2026.** [Generator krótkich krawędzi](docs/S10ay/README.md). Top50 XY 2→8/18 (cały klucz 2→10/38), 1 utrata P4. Odzyskano referencje; bez promocji, 6/6 nowych testów.

**S10ax · v0.10.78 · 19 grudnia 2026.** [Pionowe styki](docs/S10ax/README.md). 19 par roboczych, 9 zaostrzonych; top4→top50 ID 1→4/18, XY 0→2. Bez promocji; 5/5 nowych testów, pełna regresja zablokowana zależnościami.

**S10aw · v0.10.77 · 18 grudnia 2026.** [Kontekst czteroelementowy](docs/S10aw/README.md). 8109 hipotez, 5026 z kontekstem; color top3 14→10/116, brak przewagi nad permutacją. 606/606; bez promocji.

**S10av · v0.10.76 · 18 grudnia 2026.** [Orientacja i geometria](docs/S10av/README.md). P4 vote pula 6→12/44 przy równym koszcie, color global top3 12→14/116, top1 8→6. 601/601; bez promocji.

**S10au · v0.10.75 · 18 grudnia 2026.** [Adaptacyjna alokacja](docs/S10au/README.md). Top200 rzeczywiste ID+orientacja+lag 59→50/116; P4 vote 17 ID, 6 poprawnych geometrii. Bez promocji.

**S10at · v0.10.74 · 18 grudnia 2026.** [Głosowanie lokalnych zdarzeń](docs/S10at/README.md). P4 top200 ID 9→17/44, aligned 7→13; regresja P2/P3. 590/590. Bez promocji.

**S10as · v0.10.73 · 18 grudnia 2026.** [Generator 2D](docs/S10as/README.md). Top200 color ID 67→77/116, aligned 61→70/116; P4 ID 2→9/44. 586/586. Bez promocji.

**S10ar · v0.10.72 · 18 grudnia 2026.** [Niezależny transfer P4](docs/S10ar/README.md). 44 kierunki, 8,82 mln hipotez; top12 0→1/44, top200 ID 2/44, oracle lag 26/44. Brak promocji; 582/582.

**S10aq · v0.10.71 · 18 grudnia 2026.** [Trudne negatywy](docs/S10aq/README.md). Syntetyczny retrieval top1 107→116/192; realny blend top3 10→11, top12 21→18/72 względem S10ap. P4 2317 regionów, test odłożony. 580/580. Bez promocji.

**S10ap · v0.10.70 · 18 grudnia 2026.** [Ślepy wybór i uczony dyskryminator](docs/S10ap/README.md). Agent 2→7/12 wzbogaconych, 1 utrata. Syntetyczne AUC .9795; blend realny top12 14→21/72, top3 8→10/72; sam model P3 0. Bez promocji. 576/576 testów.

**S10ao · v0.10.69 · 18 grudnia 2026.** [Top200 i kontekst](docs/S10ao/README.md). 5,28 mln hipotez; pokrycie P2 32/42, P3 27/30; top3 4→5 i 4→3 kontekst. 12 anonimowych plansz, bez promocji. 571/571 testów.

**S10an · v0.10.68 · 18 grudnia 2026.** [Transfer DARPA 3](docs/S10an/README.md). 1105 regionów, 77 zgodnych rejestracji, 15 par /30 kierunków. Top12 6→top50 10; top200 ID 27/30, oracle znanej pary 30/30 z 3 lagami. 565/565 testów. Bez promocji.

**S10am · v0.10.67 · 18 grudnia 2026.** [Poszerzenie propozycji](docs/S10am/README.md). P2 top12 8→top50 20/42 z alternatywami; beam3 bez poprawy, opóźnienie pogarsza; świeży agent 0→4, obrys 3. P3 1105 regionów, nowe referencje zwycięzców. 559/559 testów. Bez promocji.

**S10al · v0.10.66 · 18 grudnia 2026.** [Transfer DARPA 2](docs/S10al/README.md). 370 regionów, 90 zgodnych rejestracji, 21 par /42 kierunki; top12 8 zgodnych, top3 4→7 po obrysie; świeży agent 1→4, bramka utrzymała 4. 553/553 testów. Bez promocji.

**S10ak · v0.10.65 · 18 grudnia 2026.** [Replikacja i nowe dane](docs/S10ak/README.md). Ślepo 3→6, obrys 7 bez utraty, średnia 5. Pobrano DARPA 2–5: 33 skany, 10 013 obszarów wstępnie; DocDataset 122 paski. Bez promocji.

**S10aj · v0.10.64 · 18 grudnia 2026.** [Perturbacje styków](docs/S10aj/README.md). 4248 hipotez; atrament 34/36 kontroli pozycji, top1 1/72. Retrospektywnie obrys 7/9 dla AH, bez utraty lidera. 544/544 testów. Bez promocji.

**S10ai · v0.10.63 · 18 grudnia 2026.** [Weryfikator](docs/S10ai/README.md). Akceptacja 7/7 podmian, 6 potwierdzeń bez zmian, utrata 1 lidera pozostaje. 538/538 testów. Bez promocji.

**S10ah · v0.10.62 · 18 grudnia 2026.** [Diagnostyka odzyskiwania](docs/S10ah/README.md). 9 znanych par w próbie wzbogaconej: geometria 3, sam styk 6, kontekst 4; obydwa utraciły 1 lidera. 534/534 testów. Bez promocji.

**S10ag · v0.10.61 · 18 grudnia 2026.** [Sam styk vs kontekst](docs/S10ag/README.md). 2/12 dostępne potwierdzenia, oba liderem i oba wybrane w dwóch ramionach; 7/9 zgodności, 3 identyczne odmowy. 530/530 testów. Bez promocji.

**S10af · v0.10.60 · 18 grudnia 2026.** [Retencja i ślepa ocena](docs/S10af/README.md). Top3 35→38 korzeni z nowym potwierdzonym stykiem, top12 45, pełna pula 51; agent 5→6 potwierdzonych wystąpień na 12 planszach. 526/526 testów. Bez promocji.

**S10ae · v0.10.59 · 18 grudnia 2026.** [Wzrost o jeden ścinek](docs/S10ae/README.md). 5082 grup, 173 korzenie, 38/72 znanych, 7/72 top3; 18 różnych nowych kierunków w top3. Ślepa ocena S10ad nierozstrzygnięta. 519/519 testów. Bez promocji.

**S10ad · v0.10.58 · 18 grudnia 2026.** [Grupy 2×3](docs/S10ad/README.md). 249→24 globalne, 20 korzeni, 5/72 pokrytych, 3 ślepe plansze. 514/514 testów. Bez promocji.

**S10ac · v0.10.57 · 18 grudnia 2026.** [Domknięcie XY i kolizje](docs/S10ac/README.md). 1100→220 wspieranych przy 23/72 rank1, top3 25. Próg 1% traci zysk. OpenCV i PyTorch CPU, 508/508 testów. Bez promocji.

**S10ab · v0.10.56 · 18 grudnia 2026.** [Wzajemność czwórek](docs/S10ab/README.md). 1100→505 wspieranych, top1 23/72 i top3 25 bez zmian. Brak masek, test XY i kolizji otwarty. Bez promocji.

**S10aa · v0.10.55 · 18 grudnia 2026.** [Spójność 2D](docs/S10aa/README.md). Rank1 21→23/72 (jedna nowa fizyczna para), top3 bez zmian 25; 20 kontroli null po 21. 496/496 testów. Bez promocji.

**S10z · v0.10.54 · 18 grudnia 2026.** [Powrót do archiwum](docs/S10z/README.md). G1 1356 vs 4248 odwiedzin, 21 pierwszych styków bez poprawy; krótkie 6/54 rank1. 491/491 testów. Bez promocji.

**S10y · v0.10.53 · 18 grudnia 2026.** [Szersze fizyczne rodziny DARPA](docs/S10y/README.md). Top5→12: 27→36/78 kierunków; 3→12 rodzin oracle 25→34/72, top1 21. Bez promocji.

**S10x · v0.10.52 · 18 grudnia 2026.** [Fizyczne układy DARPA top3](docs/S10x/README.md). 21→23/72 pierwszy styk oracle top3, pełna pula 26; ślepa pętla 3 vs 5 potwierdzonych styków. 482/482 testów. Bez promocji.

**S10w · v0.10.51 · 18 grudnia 2026.** [Fizyczne paski z brakami](docs/S10w/README.md). Obrys wzajemny 566/826 poprawnych, 41 błędów; próg umiarkowany 298/826 i 0 błędów na jednym arkuszu. Bez promocji; S10d nadal otwarty.

**S10v · v0.10.50 · 18 grudnia 2026.** [Replikacja i bramka fizyczna](docs/S10v/README.md). A0→A2 145→157/388 styków, przewaga 2/4 przebiegów; agent 77 vs 76/194, brak spełnienia kryteriów. 475/475 testów. Wstrzymanie cyfrowego strojenia do S10d.

**S10u · v0.10.49 · 18 grudnia 2026.** [Ślepa selekcja top3](docs/S10u/README.md). Wtórny T2: 44→45/93 styków (kontrola 41), bez zmian pozycji i stron; 474/474 testów, bez promocji.

**S10t · v0.10.48 · 18 grudnia 2026.** [Kontekst pasów w pętli](docs/S10t/README.md). Rank1 122→148/282 styków, 3→21/192 pozycji, 122→138/192 przypisań. Oracle top3 155/23/142; 471/471 testów. Bez promocji.

**S10s · v0.10.47 · 18 grudnia 2026.** [Kotwice absolutnych współrzędnych](docs/S10s/README.md). 125→130/279 styków i 10→23/192 pozycji przy heurystyce marginesów; uczony klasyfikator 130/19. 468/468 testów, bez promocji.

**S10r · v0.10.46 · 18 grudnia 2026.** [Wspólne pozycje i przynależność](docs/S10r/README.md). 106→117/282 styków (operator par); 2→23/192 dokładnych pozycji (tylko premia), dwa osobne ramiona. 35 poprawnych detekcji homologicznych; 462/462 testów; bez promocji.

**S10q · v0.10.45 · 18 grudnia 2026.** [Graf z dowodami negatywnymi](docs/S10q/README.md). 23/28 par homologicznych Q1, zero fałszywych wykluczeń w tej próbie; Q2/Q3 brak detekcji. Rank i miękka repulsja 100/192 przypisań; 459/459 testów. Bez promocji.

**S10p · v0.10.44 · 18 grudnia 2026.** [Klasyfikator przynależności stron](docs/S10p/README.md). 9 koszy treningowych, 2 walidacyjne, 3 nowe testowe; rank 128/192 vs PyTorch 130/192 przypisań. Trudne C nadal nierozwiązane (34/64, 32/64), T3 oba 64/64. 456/456 testów. Bez promocji.

**S10o · v0.10.43 · 18 grudnia 2026.** [Podział stron przed układaniem](docs/S10o/README.md). Joint/split agent 30→31/93 par, 1→0/64 pozycji, 34→34 przypisań. Diagnostyka z prawdziwym podziałem 53/93 par i 21/64 pozycji oracle. 451/451 testów. Bez promocji.

**S10n · v0.10.42 · 18 grudnia 2026.** [Archiwum hipotez](docs/S10n/README.md). Elite vs archive 426/457 układów; agent 36→31/92 par, 1→2/64 pozycji, 34→36 przypisań. Stare top3 oracle 36→41 par, role pogarszają do 33. 447/447 testów. Bez promocji.

**S10m · v0.10.41 · 18 grudnia 2026.** [Rekombinacja C](docs/S10m/README.md). 647 układów; agent 42→43/97 par, 32→36/64 przypisań, 1→0 pozycji. Strata oracle S10l 15→1 przy top3, rekombinacja max 3. Bez promocji.

**S10l · v0.10.40 · 18 grudnia 2026.** [Ochrona alternatyw C](docs/S10l/README.md). Oracle top3 2→27/64 pozycji przy 54/94 par. Agent 54→45/94 par, 2→27 pozycji, 42→36 przypisań stron. Bez promocji.

**S10k · v0.10.39 · 18 grudnia 2026.** [Wielokryterialna retencja](docs/S10k/README.md). 125→140/202 par, 25→57/132 pozycji; geometria + agent 138/202 i 22/132. Oracle top3 59 vs 26 pozycji. C nadal stanowi problem. Bez promocji.

**S10j · v0.10.38 · 18 grudnia 2026.** [Odwracalne zmiany](docs/S10j/README.md). 109→128/204 par (geometria chroniona, pozycje 29→5); lokalna semantyka 113/204, 29/132 pozycji, zero poprawnych styków utraconych. Końcowy wybór 118/204 i 22/132. Bez promocji.

**S10i · v0.10.37 · 18 grudnia 2026.** [Weryfikacja zmian i cofanie](docs/S10i/README.md). 116→131/204 par (po audycie 124), 42→76/132 pozycji (po audycie 58); 52/53 blokad prawdziwe. C warm-start bonus +9 par, gorszy rozdział stron. Bez promocji.

**S10h · v0.10.36 · 18 grudnia 2026.** [Dwie rundy top3](docs/S10h/README.md). A+B 84→91/107 par, 20→44/68 pozycji, geometria 85/107 i 24/68; utrata 1 z 19 blokad. C bonus pogorszył wynik. Bez promocji.

**S10g · v0.10.35 · 18 grudnia 2026.** [Permutacje i kontekst](docs/S10g/README.md). A+B 80→82/106 par, agent zapobiegł pogorszeniu B; 32/32 blokad, 0/68 pozycji. C bonus ostrożnych łańcuchów 34→46/92 par. Bez promocji.

**S10f · v0.10.34 · 18 grudnia 2026.** [Lokalna ocena pasów](docs/S10f/README.md). A: 0→30/36 pozycji, 43→51/60 par. A+B chroniona 79/108 par (rodzic 74), 27/27 blokad; B pogorszenie. C łańcuchowy split +3 pary vs split pojedynczy, bez promocji.

**S10e · v0.10.33 · 18 grudnia 2026.** [Feedback semantyczny](docs/S10e/README.md). A+B kompozycja napraw 54/68 pozycji vs 11/68 rodzica; niezależny wybór 38/68. C podział grafowy pogorszył wynik. Bez promocji; S10f lokalna weryfikacja napraw.

**S10c · v0.10.32 · 18 grudnia 2026.** [Globalne układy 2D](docs/S10c/README.md). Ślepa ocena: A+B 76→92/107 poprawnych par, pozycje 28→58/68; C odmowa. 12 wariantów/iterację, top3. Bez promocji; sprzężenie semantyczne w pętli.

**S10b · v0.10.31 · 18 grudnia 2026.** [Ślepa próba cyfrowa](docs/S10b/README.md). 132 fragmenty, 323/404 top3, 396/404 top12, 38/38 zaakceptowanych par poprawnych (18,8% odzysku). Bez testu fizycznego i promocji; S10c globalna wiązka 2D.

**S10a · v0.10.30 · 18 grudnia 2026.** [Pakiet fizycznej próby](docs/S10a/README.md). Harness, klucz poza repo, 5/5 testów; 68 fragmentów w pilocie, 132 w pełnym zestawie. Nie wykonano skanowania. Bez promocji; S10b intake i pomiar.

**S09y · v0.10.29 · 18 grudnia 2026.** [Niezależna bramka](docs/S09y/README.md). 10 poprawnych akceptacji zachowanych, błędne 2→0, 21/21 odmów przy brakach; oba tryby audytu zgodne. Bez promocji; S10a pakiet walidacji fizycznej.

**S09x · v0.10.28 · 18 grudnia 2026.** [Ochrona budżetu](docs/S09x/README.md). Top1 6/9 przy 8+3+1 vs 4/9 w obu dynamicznych; 2/9 błędne akceptacje na brakach przy silnym vs 0/9. Bez promocji; S09y osobna weryfikacja.

**S09w · v0.10.27 · 18 grudnia 2026.** [Terra w pętli](docs/S09w/README.md). Top1 4/12 w obu ramionach vs 1/12 matematyczny. Końcowe odmowy 12/12 na brakujących; 23/39 poprawnych rozwinięć z zachowanego rodzica. Bez promocji; S09x ochrona budżetu.

**S09v · v0.10.26 · 18 grudnia 2026.** [Generator na nowych tekstach](docs/S09v/README.md). Top12 z podanym prefiksem 44/48 kreska, 45/48 okno i linie. Pętla geometryczna 2/12 top3 we wszystkich wariantach, bez Terra. Bez promocji; S09w ślepa ocena.

**S09u · v0.10.25 · 18 grudnia 2026.** [Adaptacyjny budżet](docs/S09u/README.md). Top1 końcowy dynamiczny 4/6, 8+3+1 3/6, oba pozostałe 2/6. Dynamiczny jeden błędny na brakujących. Bez promocji; S09v ranking propozycji.

**S09t · v0.10.24 · 18 grudnia 2026.** [Wspólny kosz i cofanie](docs/S09t/README.md). Top1 2/4, top3 1/4, cofanie 1/4, poszerzenie aktywnych 3/4. Wąskie gardło: propozycje przed Terra. Bez promocji; S09u adaptacyjny budżet.

**S09s · v0.10.23 · 18 grudnia 2026.** [Wiązka top3 na trzech stykach](docs/S09s/README.md). Pełny obraz top1 8/8, OCR 3/8, prosta miara kresek 0/8. Dwa poprawne łańcuchy odzyskane dzięki zachowaniu konkurencyjnych hipotez. Bez promocji; S09t wspólny kosz i cofanie.

**S09r · v0.10.22 · 18 grudnia 2026.** [Pięć możliwości i brak sąsiada](docs/S09r/README.md). Top3 pełne 15/16, OCR 14/16, prosta miara kresek 11/16; bez promocji. S09s: łańcuchy wielostykowe przy tym samym budżecie.

**S09q · v0.10.21 · 18 grudnia 2026.** [Kontekst słów przy znanym kluczu](docs/S09q/README.md). Pełny obraz 16/16, wąski pas 16/16 odmów. Pozytywna kontrola mechanizmu, bez promocji S09i. S09r: kandydaci i przecięte litery.

**S09p · v0.10.20 · 18 grudnia 2026.** [Pismo kontra geometria](docs/S09p/README.md). 16 dopasowanych par, pełny obraz 12 wystąpień i 9 różnych styków, kontrola 11 i 8; faza oraz losowanie też 12 wystąpień. Bez promocji; potrzeba pełnego klucza i izolacji kontekstu tekstowego.

**S09o · v0.10.19 · 18 grudnia 2026.** [Porównanie różnic](docs/S09o/README.md). Terra rozstrzyga 12/12 zamiast 4/12, 9 vs 7 wystąpień znanych styków, ale prosta preferencja poziomych styków też daje 9. Bez promocji; S09p izoluje wpływ tekstu.

**S09n · v0.10.18 · 18 grudnia 2026.** [Ślepa ocena do 10 ścinków](docs/S09n/README.md). 144 oceny Terra na czterech korzeniach; wszystkie cztery ramiona odzyskały ten sam znany styk, sędzia nie rozróżnił opcji w 8/8 końcowych panelach. Bez promocji; przechodzimy do oceny różnic między hipotezami.

**S09m · v0.10.17 · 18 grudnia 2026.** [Cofanie i wiersze](docs/S09m/README.md). 67 zamiast 46 wystąpień znanych styków, ale 8 zamiast 10 różnych. H daje 12 różnych w top3 zamiast 11 przy niemal niezmienionym koszcie. Bez promocji; S09n test Terra na szerszym kontekście.

**S09l · v0.10.16 · 18 grudnia 2026.** [Pętla hipotez z Terra](docs/S09l/README.md). Top 3: 46 zamiast 41 wystąpień znanych styków przy 189 korzeniach; Terra na sześciu korzeniach odzyskała 1 dodatkowy styk względem geometrycznej wiązki, bez przewagi nad top 1. S09i zachowany.

**S09k · v0.10.15 · 18 grudnia 2026.** [Kontekst czterech ścinków](docs/S09k/README.md). 25/78 kierunków wobec 23, lecz nadal 13/39 par. Kontrola bez domknięcia uzyskała te same trafienia. S09i zachowany; priorytet pełny klucz niezależnych fizycznych cięć.

**S09j · v0.10.14 · 17 grudnia 2026.** [Wybór pionu bez jawnej liniatury](docs/S09j/README.md). Główny wariant 6/39 par, pełna ocena z ponownym pionem pozostaje na 13/39, choć pion poprawia się do 35/39. Zachowujemy S09i.

**S09i · v0.10.13 · 17 grudnia 2026.** [Obrys i kierunek kresek na DARPA](docs/S09i/README.md). Zwiększenie wpływu obrysu pozwoliło odnaleźć 13 z 39 par zamiast 9. Oba dodatki dały 23/78 kierunków. Dodatkowy pomiar kierunku kresek nie zwiększył liczby trafień względem wariantu z dodanym obrysem.

**S09h · v0.10.12 · 17 grudnia 2026.** [Analiza 39 długich styków DARPA](docs/S09h/README.md). Dla 33 par dało się trafnie ustalić pion przy właściwym obrocie. W 12 parach właściwy numer wszedł do piątki, w 9 także z poprawnym ustawieniem. Największe straty powoduje kolejność kandydatów. Pozostaje S09e.

**S09g · v0.10.11 · 17 grudnia 2026.** [Wyrównanie druku i sieć S09b](docs/S09g/README.md). Na paskach UnShredder 18/36 kierunków w piątce z prawidłowym pionem. Wszystkie trzy dawne trafienia S09f miały błąd o jeden lub dwa wiersze. Na fizycznych ścinkach krzyżowych DARPA sieć pogorszyła wybór. Zostaje S09e.

**S09f · v0.10.10 · 17 grudnia 2026.** [Odległość między liniami i kontrola druku](docs/S09f/README.md). Uśrednianie stabilizuje listy, lecz nie poprawia średniej liczby trafień. Zostaje S09e. Na osobnej stronie UnShredder udało się oszacować 18 styków pasków, prosta miara pisma odzyskała dwa z nich.

**S09e · v0.10.9 · 17 grudnia 2026.** [Krótkie boki DARPA](docs/S09e/README.md). W głównej próbie dodatkowe trafienia wyparły dotychczasowe. Po ochronie miejsc dla długich boków i zmianie pomiaru papieru znaleźliśmy w piątce sąsiada dla 25 z 61 ścinków z przynajmniej jednym znanym stykiem. Wynik zależy od odstępu linii na kartce.

**S09d · v0.10.8 · 17 grudnia 2026.** [Wyrównanie na fizycznych ścinkach](docs/S09d/README.md). Na jednej kartce DARPA pięć propozycji na ścinek odzyskuje 10 z 66 znanych styków, w tym tylko jeden na krótkim boku. Osobno na paskach D3 niezależne wyrównanie par daje 953/1045 pierwszych trafień. Kontrola braku sąsiada przekracza próg błędu.

**S09c.4 · v0.10.7 · 17 grudnia 2026.** [Wyszukiwanie pięciu sąsiadów](docs/S09c4/README.md) z samych ścinków. Dodatkowy wariant na planszach E daje przynajmniej jedno trafienie dla 3600 z 4309 ścinków z obecnym sąsiadem. Po wykluczeniu remisów przecinających piąte miejsce zostaje 3177. Wynik dotyczy symulacji ze wspólnym kształtem cięcia. Ta sama metoda na fizycznych ścinkach DARPA nie proponuje żadnej pary.

**S09c.3 · v0.10.6 · 17 grudnia 2026.** [Astra i Terra](docs/S09c3/README.md) na 4312 ścinkach z 10 stron rzeczywistej umowy po wirtualnym cięciu. Astra wyodrębniła cztery grupy z dwóch stron i trafiła 7 z 10 zaproponowanych styków. Terra wstrzymała się. W osobnej próbie na pięciu wyrównanych kandydatach Astra podjęła 40/40 poprawnych decyzji, Terra 39/40. Model jako weryfikator pozostaje hipotezą do sprawdzenia przy wyrównaniu bez klucza.

**S09c.2 · v0.10.5 · 17 grudnia 2026.** Próby ze ścinkami krzyżowymi. W symulacji na trzech różnych skanach agent sam wskazał trzy strony. Z 1231 ścinków 787 przydzielił poprawnie, 14 błędnie, 430 pozostawił bez decyzji. Po sortowaniu trafił 46 z 47 zaproponowanych połączeń (1,45% z 3175 styków). Nie złożył całej strony. W osobnej próbie D002 agent wskazał 32 poprawne styki z 1028 dostępnych. Dla fizycznych ścinków DARPA dysponujemy tylko częściowym odniesieniem.

[Próby i ograniczenia](docs/S09c2/README.md) · [Plan](docs/S09c2/protocol.md) · [Powtórzenie pomiarów](docs/S09c2/replay.md)

**S09c.1 · v0.10.4 · 17 grudnia 2026.** W jednej ślepej próbie na fizycznych paskach D2/D002 świeży GPT-6.3 Astra poprawnie podał wszystkie 27 sąsiedztw i 28 pozycji. RePaper S08i uzyskał taki sam wynik. Odczytane trzy zdania zgadzają się z oryginałem. Próba dotyczy jednej wybranej, kompletnej strony o znanej orientacji.

[Przebieg i ograniczenia](docs/S09c1/README.md) · [Prompt](docs/S09c1/prompt.txt) · [Odpowiedź](docs/S09c1/response.txt) · [Porównanie](docs/S09c1/positions.csv)

**S09c · v0.10.3 · 17 grudnia 2026.** Dłuższy odcinek fizycznego paska poprawił lokalny wybór z 592 do 928 trafień na 1045 stykach D3. Po odrzuceniu niepewnych propozycji zostało 369 poprawnych i jedna błędna. Gdy ukryto właściwego sąsiada, model zaproponował 9 błędnych połączeń. Nie zatwierdzamy ich automatycznie. Osobny formularz do zdjęć A–B–A czeka na próbę fizyczną.

[Wyniki i przypadek D077](docs/S09c/README.md) · [Jak opisać zdjęcia obu stron](docs/S09c/START.md) · [Plan badań](ROADMAP.md)

**S09b · v0.10.2 · 17 grudnia 2026.** Połączenie nadruku z obrysem zwiększyło trafność pierwszego wyboru z 28,64% do 55,92% na 1045 wcześniej wyrównanych stykach rzeczywistych pasków D3. Przy niezależnym odkształceniu krawędzi wynik spada do 27,97%. Osobny prototyp do zdjęć z dwóch stron wymaga ręcznego sprawdzania par i próby fizycznej.

[Wyniki i odtworzenie](docs/S09b/README.md) · [Stanowisko z dwiema szybami](docs/S09b/Stanowisko.md) · [Program do zdjęć](tray_s09b.py) · [Plan badań](ROADMAP.md)

**S09a · v0.10.1 · 17 grudnia 2026.** Wstępny trening na obecnym symulatorze obniżył wynik lokalnego wyboru sąsiada na D3 o 5,42 p.p. względem treningu tylko na fizycznych paskach D2. Sprawdzono 1045 styków z 86 stron po wstępnym wyrównaniu. Osobna próba na krótkich bokach wykazała duży rozdźwięk między symulacją i skanem DARPA. Nie wdrażamy wag. S08i pozostaje punktem odniesienia.

[Wyniki i ograniczenia](docs/S09a/README.md) · [Porównanie treningu](docs/S09a/warmup.csv) · [Krótkie krawędzie](docs/S09a/transfer.csv) · [Plan badań](ROADMAP.md)

**S09 · v0.10.0 · 17 grudnia 2026.** Działa wirtualna niszczarka z czterema profilami, oddzielnym kluczem i kontrolą każdego piksela. Profil DARPA zmniejszył rozbieżności czterech cech względem prostokątów na jednym skanie. Test według klucza nie mierzy skuteczności automatycznego składania. Walidacja na rzeczywistych ścinkach pozostaje otwarta.

[Uruchomienie i wyniki](docs/S09/README.md) · [Generator](shred_s09.py) · [Pomiary](docs/S09/metrics.csv) · [Plan badań](ROADMAP.md)

**S08l.2 · v0.9.13 · 17 grudnia 2026.** Na 19 stronach DeepRec D2 dosunięcie fizycznych pasków zmniejszyło średni lokalny błąd poziomy z 2,60 do 2,18 px. Na ścinkach krzyżowych DARPA jeden układ czterech fragmentów zgadza się z wtórną rekonstrukcją. To przykład wybrany po analizie danych. Brak oryginału ogranicza ocenę. S08i pozostaje punktem odniesienia, wyniki AI z S08l pozostają wycofane.

[Wyniki i źródła](docs/S08l2/README.md) · [Pomiary D2](docs/S08l2/seat.csv) · [Układy 2D](docs/S08l2/cycles.csv) · [Plan badań](ROADMAP.md)

**S08l.1 · v0.9.12 · 17 grudnia 2026. Wycofujemy wyniki porównania AI z S08l.** W D002/736 algorytm zestawił „s” z „this” z literą „h” w słowie „each” z wiersza wyżej. Problem dotyczy też etykiet treningowych. Wstrzymujemy wybór modelu do czasu kontroli geometrii i wzorców. Rekonstrukcje S08i pozostają niezmienione.

[Przejście na rzeczywiste ścinki 2D](docs/S08l1/crosscut.md) · [Audyt](docs/S08l1/README.md) · [Kontrola adresów](context_s08l1.py) · [Wyniki stron](docs/S08l1/summary.csv) · [Historyczny pilotaż AI](docs/S08l/README.md)

**S08k · v0.9.10 · 17 grudnia 2026** — sprawdziliśmy ciągłość nadruku na 2799 fizycznych paskach. Przywróciliśmy kolejność D028. Wynik według numeracji wzrósł ze 104 do 105 stron na 120, ale na D074 zgodność obrazu spadła. Nadruk potwierdza wszystkie styki na 25 stronach. Zachowujemy S08i jako punkt odniesienia.

[Wyniki S08k](docs/S08k/README.md) · [Porównanie z oryginałami](docs/S08k/whole.csv) · [Zmiany](docs/S08k/changes.csv) · [Plan badań](ROADMAP.md)

**S08j · v0.9.9 · 17 grudnia 2026** — sprawdziliśmy rozpoznawanie początku strony z szerokości fizycznych pasków zapisanych w S08i. Główna reguła nie naprawiła żadnego z 8 przesunięć i pogorszyłaby 9 z 104 poprawnych stron. Zostawiamy kolejność S08i. Położenie nadruku z oryginałów służyło do oceny.

[Wyniki S08j](docs/S08j/README.md) · [Osiem przesunięć](docs/S08j/rank.csv) · [Kod i testy](run_s08j.mjs)

**S08i · v0.9.8 · 17 grudnia 2026** — porównaliśmy z oryginałami 120 rekonstrukcji z 2799 fizycznych pasków DeepRec. Kolejność 104 stron zgadza się z numeracją. Nadruk potwierdza wszystkie styki na 25 stronach, wskazuje rozbieżności na 7 i nie rozstrzyga pełnej kolejności na 88. W 8 z 16 rozbieżności względem numeracji problemem jest początek strony. Bez automatycznej akceptacji.

[Porównanie z oryginałami](docs/S08i/README.md) · [Każda strona](docs/S08i/pages.csv) · [Każdy pasek](docs/S08i/strips.csv) · [Geometria obrazów](docs/S08i/whole.csv) · [Plan badań](ROADMAP.md)

## Historia eksperymentów

**S08h · v0.9.7 · 17 grudnia 2026** — samo wyjęcie oryginału nie dało podmian w 3260 miejscach. W dodatkowej próbie po wyjęciu dwóch sąsiadów obcego ścinka wystąpiło 13 podmian w 8 parach. Wyjęcie dwóch odległych ścinków dało 0. Po dołożeniu trzech kartek w próbie głównej zniknęło też 89 z 224 prawidłowych dopasowań. Utrzymujemy ręczną kontrolę.

[Wyniki i porównanie obrazów](docs/S08h/README.md) · [Plan](docs/S08h/protocol.md) · [Próba główna](run_s08h.py) · [Sąsiedzi](neighbours_s08h.py) · [Kontrola odległości](distance_s08h.py)

**S08g · v0.9.6 · 17 grudnia 2026** — w 214 mieszankach kontrola brzegu i linii tabeli usunęła 18 z 20 obcych styków i 158 poprawnych. Po uwzględnieniu powtórzeń usunęła 4 z 6 różnych obcych styków. Na nowym formularzu obcy ścinek zmienił 6905 na 6907. Zachowujemy ręczną kontrolę.

[Wyniki i porównanie obrazów](docs/S08g/README.md) · [Plan](docs/S08g/protocol.md) · [Kontrola](guard_s08g.py) · [Wariant lokalny](relative_s08g.py)

**S08f · v0.9.5 · 17 grudnia 2026** — w 280 pulach cyfrowo ciętych skanów DeepRec nie powstały połączenia między kartkami. Na sztucznych formularzach wspólny wzór obniżył odsetek odzyskanych styków z 4,36% do 1,45%. W osobnej próbie znany błąd dolnej krawędzi D2 wrócił w 56 z 56 składów puli. Kolejka wskazała go 34 razy.

[Wyniki S08f i obrazy błędów](docs/S08f/README.md) · [Plan](docs/S08f/protocol.md) · [Porównanie](run_s08f.py) · [Odtworzenie błędu](replay_s08f.py)

**S08e · v0.9.4 · 17 grudnia 2026** — w 588 mieszankach główna metoda ustalania kolejności kontroli pominęła wszystkie sześć grup mieszanych. Podobieństwo z głosami obu stron bez ważenia ilością nadruku wskazało cztery. Wszystkie sześć powtarzało te same dwa błędne styki. Nie wprowadzamy automatycznej selekcji.

[Wyniki S08e](docs/S08e/README.md) · [Plan](docs/S08e/protocol.md) · [Kolejność kontroli](review_s08e.py) · [Podgląd HTML](export_s08e.py)

**S08d · v0.9.3 · 17 grudnia 2026** — osobna kontrola stron usunęła dwa znane obce styki, ale na nowych ubytkach zachowała tylko 16,8–32,9% dodatkowych trafień S08c. Pojedynczy głos zachował więcej trafień, lecz na D3 wystarczył jeden czarny piksel do połączenia dwóch kartek. Na D2 znaleźliśmy także mieszany układ już w S08. Pozostawiamy ręczną kontrolę.

[Wyniki S08d](docs/S08d/README.md) · [Plan](docs/S08d/protocol.md) · [Ocena stron](faces_s08d.py) · [Eksport eksperymentalny](export_s08d.py)

**S08c · v0.9.2 · 17 grudnia 2026** — na nowych układach ubytków D3 odzyskaliśmy 18 033 z 78 506 styków (22,97%). Zachowaliśmy 3054 z 4597 dodatkowych trafień i zatrzymaliśmy pięć nowych błędów z jednej grupy. Na D2 po wymieszaniu pięciu kartek pojawiły się dwa styki między kartkami. Wynik wymaga sprawdzenia przez człowieka.

[Wyniki S08c](docs/S08c/README.md) · [Plan testu](docs/S08c/protocol.md) · [Ocena grup](decide_s08c.py) · [Eksport i mapa źródeł](export_s08c.py)

**S08b · v0.9.1 · 16 grudnia 2026** — na 15 odłożonych mieszankach D3 odzyskaliśmy 2355 / 9420 styków (25,00%) wobec 1850 (19,64%) w S08. Nowy sposób porównania jednej linii pikseli był skuteczniejszy od szerszych pasów. Po zmianie miejsc ubytków wystąpiły pomyłki w obrębie kartek. Nowe połączenia pozostają propozycjami do sprawdzenia.

[Wyniki S08b](docs/S08b/README.md) · [Plan testu](docs/S08b/protocol.md) · [Dopasowanie](context_s08b.py) · [Eksport i mapa źródeł](export_s08b.py)

**S08 · v0.9.0 · 16 grudnia 2026** — po wymieszaniu po 10 kartek i usunięciu 208 fizycznych pasków D3 zachowaliśmy 1357 / 1808 poprawnych styków, bez połączeń między kartkami. Jeden styk jest sprzeczny z numeracją, choć nadruk wskazuje na możliwą zamianę dwóch numerów. Przy cyfrowym cięciu w dwóch kierunkach ostrożna metoda odzyskała 62,6% styków D2 i 19,1% D3. Eksport częściowy pozostawia puste pola przezroczyste.

[Wyniki S08](docs/S08/README.md) · [Plan testu](docs/S08/protocol.md) · [Fizyczne paski](link_s08.py) · [Grupy dwustronne](duplex_s08.py)

**S07b · v0.8.1 · 16 grudnia 2026** — cofanie sprzecznych połączeń dało 6/10 pełnych rekonstrukcji D2 wobec 0/10 w S07. Po dodatkowych kontrolach pozostało 5/10. Na wszystkich 190 zestawieniach tych samych 20 skanów uzyskaliśmy 97 poprawnych układów i 93 odmowy. Ostatnią kontrolę opracowaliśmy po obejrzeniu błędów. Wynik wymaga niezależnego sprawdzenia.

[Wyniki S07b](docs/S07b/README.md) · [Plan testu](docs/S07b/protocol.md) · [Cofanie połączeń](rollback_s07b.py) · [Eksport bez klucza](reconstruct_s07b.py)

**S07 · v0.8.0 · 16 grudnia 2026** — pierwszy kompletny układ kartki konkursowej CUMCM 2013 B, 209/209 pozycji po uwzględnieniu marginesów. Reguła powstała na tym samym materiale. Na 10 dodatkowych parach skanów D2 drugi obraz poprawił wybór sąsiadów na każdej parze. Pełne rekonstrukcje D2 wyniosły 0/10. Wciąż potrzebujemy próby na rzeczywistym cięciu poprzecznym.

[Wyniki S07](docs/S07/README.md) · [Plan testu](docs/S07/protocol.md) · [Składanie](assemble_s07.py) · [Eksport z mapą źródeł](export_s07.py)

**S06 · v0.7.0 · 16 grudnia 2026** — przy tej samej liczbie wybranych połączeń zmiana reguły geometrycznej zmniejszyła liczbę błędów z 250 do 174 na D3 i z 57 do 35 na D2. Dodatkowy odczyt znaków dał 182 i 35 błędów. Pozostawiamy ranking bez OCR jako punkt odniesienia dla pojedynczych połączeń.

[Wyniki S06](docs/S06/README.md) · [Plan testu](docs/S06/protocol.md) · [Odczyt](ocr_s06.py) · [Ocena](run_s06.py)

**S05 · v0.6.0 · 16 grudnia 2026** — wspólne dopasowanie podniosło odsetek poprawnych styków na D3 z 60,58% do 73,43%. Na D2 wynik wzrósł z 59,75% do 71,05%. W dodatkowej próbie ostrożny filtr zachował 3867 poprawnych i 12 błędnych połączeń w całym wycinku D3. Pokrył 25,20% prawdziwych styków. Żadna ze 120 stron nie była kompletna i bezbłędna. Cięcia poprzeczne są symulowane.

[Wyniki S05](docs/S05/README.md) · [Plan testu](docs/S05/protocol.md) · [Dopasowanie](solve_s05.py) · [Kontrola grup](control_s05.py)

**S04 · v0.5.0 · 16 grudnia 2026** — w symulacji przesuniętych cięć 28 mm na D3 model wskazał właściwego sąsiada na pierwszym miejscu w 60,58% prób. Najlepsza prosta reguła dała 42,95%. Obydwa styki były poprawne dla 43,61% ścinków. Każda strona była oceniana poza treningiem swojego modelu. Pełne składanie pozostaje do sprawdzenia.

[Wyniki S04 i kontrole](docs/S04/README.md) · [Podział stron](docs/S04/split.json) · [Trening](model_s04.py) · [Ocena](run_s04.py)

[Wyniki S03 i ograniczenia symulacji](docs/S03/README.md) · [Kod](run_s03.py)

[Wyniki S02b](docs/S02b/README.md) · [Plan testu](docs/S02b/protocol.md) · [Kod](run_s02b.py)

[Wyniki S02 i kontrole na skanach](docs/S02/README.md) · [Kod próby](run_s02.py)

[Źródła, ograniczenia i instrukcja S01c](docs/S01c/README.md) · [Kontrola danych](check_s01c.py)

[Wyniki S01b i wpływ skali wydruku](docs/S01b/README.md) · [Kontrola liczników](check_s01b.py)

[Uruchomienie generatora i wyniki S01](docs/S01/README.md) · [Kod](repaper.py) · [Testy](test_repaper.py)

## Wynik

Wzór cięć stosowano już do ręcznego składania ścinków. Znane są również metody łączące informację z dwóch stron kartki oraz metody minimalizujące sumę kosztów niedopasowania. Warto zbadać, ile dodatkowej informacji zachowują fizyczne ścinki przy małej ilości nadruku. Rozstrzygnie to porównanie z dobrze dobraną metodą odniesienia.

- [Raport S00 z odnośnikami do źródeł](docs/S00/PRZEGLAD.md)
- [Porównanie zastrzeżeń patentowych](docs/S00/PATENTY.md)
- [Metoda wyszukiwania i ograniczenia](docs/S00/KWERENDA.md)
- [Plan badań](ROADMAP.md)

Badania prowadzimy na własnych materiałach testowych albo dokumentach objętych zgodą dysponenta. W publicznej części projektu nie zamieszczamy wrażliwych skanów ani nieopublikowanych szczegółów rozwiązań rozważanych do ochrony.
