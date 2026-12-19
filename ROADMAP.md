# Plan badań • v0.10.93

## Zmiana priorytetów zatwierdzona przez Adama · 19.12.2026

**Cel nadrzędny:** odtworzyć nieznany dokument z dużego kosza fizycznych ścinków, z weryfikowalnym pochodzeniem treści i możliwością odmowy. Nie zwiększamy zakresu produktu. Najpierw dowody, następnie wyszukiwanie faktycznych sąsiadów, dopiero potem nowe warianty rankingu oraz ocena semantyczna. Koniec strojenia na tych samych małych próbach; nie optymalizujemy pod P5 na podstawie wyników transferu. Zbieranie klucza referencyjnego pozostaje oddzielone od modelu produkcyjnego.

### Priorytety i bramki
| Etap | Cel | Warunek przejścia |
|---|---|---|
| S10bb3 | Referencyjne wyszukiwanie sąsiadów 54 kotwic na P5 | Pełna pula, oba widoki, jawny wynik geometrii i pakiet do ślepego przeglądu; nie wymuszamy liczby par. |
| S10bb4 | Niezależny audyt kryterium prostokąt/maska | Ślepa kontrola 5 diagnostycznych przypadków i osobny test na odłożonych fizycznych pozytywach/negatywach; bez zmiany istniejącej bramki P5. |
| S10bb5 | Geometria z niepewnością rejestracji | Kalibracja na materiale rozwojowym; odłożone fizyczne pozytywy i trudne negatywy z odmiennymi ID. Bez twardej zamiany progu na P5. |
| S10bb6 | Rozłączne referencje i sygnał niezależny od obrysu | Nowe fizyczne pary i błędne ID; zamrozić protokół, porównać nadruk/papier z geometrią i dotychczasowymi metodami, bez strojenia P5. |
| S10bb7 | Transfer nadruku na krótkie krawędzie | Nowy rozłączny fizyczny zbiór z kluczem; w razie jego braku tylko diagnostyka archiwalna, stała pula hipotez, ocena ID+XY i brak promocji. |
| S10bb8 | Nowe źródła i wiarygodny klucz krótkich ścinków | Dane z prawdziwego cięcia krzyżowego; przed metodą pomiar pozycji, niezależna weryfikacja etykiet. Jeśli brak nowych danych — jawny blok. |
| S10bb10 | Rozszerzone pozyskanie danych | Pobrane pomocnicze PairingNet/Dunhuang/CUMCM 3/4; 0 nowych par spełniających S10d. |
| S10bb11 | Transfer na nowych rozłącznych zbiorach pomocniczych | Oddzielne protokoły, bez przecieku klucza, bez strojenia P2–4/P5. Wyniki osobno dla ręcznego cięcia, degradacji i regularnych kafli. |
| S10bb12 | Lokalne transformacje i globalne grupy | Audyt klucza wykonany; ruchy prostokątów i OCR bez przewagi. |
| S10bb13 | Lokalna estymacja transformacji bez klucza | Predykcja przed porównaniem z referencjami; żadnych zmian bramki S10d. |
| S10bc | Ślepy transfer P5: zamrożony old vs fused | ≥20 ścisłych par z ≥2 grup, niezależny przegląd; fused Top50 XY ≥30%, przewaga ≥10 p.p., Top12 nie gorsze, pełna regresja. Mały klucz = tylko eksploracja. |
| S10d | Kontrolowana próba fizyczna | Niezależny klucz, fizyczne cięcie, zamrożone predykcje; 0 błędnych automatycznych akceptacji w pilocie. Szczegóły [GATE](docs/S10v/GATE.md). |
| S11 | Generator kandydatów na nowych danych | Uzupełnić rzeczywiste etykiety, pomiar pokrycia ID+orientacja+XY przy stałym koszcie; uczenie tylko na rozłącznym materiale rozwojowym. |
| S12 | Globalna rekonstrukcja i pętla top3 + AI | Porównać geometrię, top1 i top3 przy tych samych budżetach; korzyść musi powtarzać się na odłożonych fizycznych dokumentach. |
| S13 | Prototyp rekonstrukcji wymieszanych dokumentów | Rozdzielanie stron, kolizje, ubytki, powrót/odmowa, śledzenie pochodzenia pikseli; testy end-to-end na wielu dokumentach. |
| S14 | Walidacja zewnętrzna i MVP | Niezależny zbiór, audyt błędnych akceptacji, obsługa operatora, raport o pewności; decyzja o gotowości produktowej po pomiarze. |

S11–S14 to zatwierdzona kierunkowa kolejność, nie terminy ani obietnica osiągnięcia skuteczności. Jeśli S10bc/S10d nie przejdą bramek, nie promujemy modelu; naprawiamy udokumentowany błąd na osobnych danych. Utrzymujemy niezależność kluczy i predykcji, brak generowania brakującego tekstu oraz regresję każdej wersji.

**Korekta po S08h · 17 grudnia 2026.** Wyniki główne wymagają skanów fizycznie zniszczonych dokumentów i odpowiadających im oryginałów. Wycofujemy plan dodawania sztucznych formularzy. [Rozliczenie materiału i protokół](docs/S08i/protocol.md).

| Etap | Pytanie rozstrzygające | Oczekiwany rezultat |
|---|---|---|
| S00 · zamknięty | Co już opublikowano i jakie porównania są konieczne? | Przegląd, lista zastrzeżeń i wniosek o potrzebie próby fizycznej. |
| S01 · część cyfrowa gotowa | Czy możemy zmierzyć efekt na prawdziwych ścinkach? | Generator ze znanym ułożeniem, protokół małej próby fizycznej i kontrola przecieków informacji. |
| S01b · próba odłożona | Czy zakodowany rewers pozwala odzyskać położenie po fizycznym cięciu? | [Próby cyfrowe](docs/S01b/README.md) wykonano. Do sprawdzenia pozostaje pierwszy skan i powtarzalność po obrocie. |
| S01c · zamknięty | Czy istnieją dane do pracy bez własnej niszczarki? | [Paski, skany i maski](docs/S01c/README.md) z kontrolą integralności. |
| S02 · zamknięty | Jak skuteczna jest prosta metoda na paskach? | [Wyniki i kontrole](docs/S02/README.md). Pełna kolejność na 69/100 stron D3 z samych obrysów. |
| S02b · zamknięty | Czy zgodność obrysów powtarza się na różnych kartkach? | [Wyniki](docs/S02b/README.md). Główna próba nie potwierdziła przewagi. Nie znamy numerów noży. |
| S03 · zamknięty | Jak zmieni się wynik po cięciu w dwóch kierunkach? | [Symulacja i kontrola DARPA](docs/S03/README.md). Oceniono styki boczne dla 10 długości ścinków. |
| S04 · zamknięty | Czy model uczony poprawia wybór sąsiadów? | [Wyniki](docs/S04/README.md). Na D3 model poprawił wynik z 42,95% do 60,58% dla przesuniętych cięć 28 mm. |
| S05 · zamknięty | Czy dopasowanie całej strony usuwa lokalne błędy? | [Wyniki](docs/S05/README.md). Uzgadnianie połączeń podniosło wynik na D3 o 12,84 punktu procentowego. Brak kompletnych stron bez błędów. |
| S06 · zamknięty | Ile daje odczyt znaków i kontekst językowy? | [Wyniki](docs/S06/README.md). Lokalny OCR i reguła słownikowa nie poprawiły selekcji względem rankingu bez odczytu. Nie badano całych zdań. |
| S07 · zamknięty | Kiedy pomaga druga strona kartki? | [Wyniki](docs/S07/README.md). Pełny układ 209/209 na kartce konkursowej. Lepsze dopasowanie na 10 dodatkowych parach D2, lecz bez pełnej rekonstrukcji. |
| S07b · zamknięty | Czy można cofać sprzeczne połączenia? | [Wyniki](docs/S07b/README.md). Pełne układy D2 wzrosły z 0 do 6/10. Po kontrolach pozostało 5/10. CUMCM 209/209. |
| S08 · zamknięty | Co dzieje się po wymieszaniu stron i usunięciu części ścinków? | [Wyniki](docs/S08/README.md). Fizyczne paski D3 przy ubytkach, 75,1% odzyskanych styków. Cyfrowe ścinki D3, 19,1%. |
| S08b · zamknięty | Czy szersze otoczenie krawędzi poprawia składanie czarno-białych skanów? | [Wyniki](docs/S08b/README.md). Na odłożonych mieszankach D3 19,64% → 25,00% po normalizacji jednej linii. Dodatkowe błędy przy zmianie ubytków. |
| S08c · zamknięty | Czy sprawdzenie całej dołączanej grupy pozwala wychwycić pomyłki bez utraty większości trafień? | [Wyniki](docs/S08c/README.md). Na D3 zachowano 66,4% dodatkowych trafień bez nowych błędów. Na D2 kontrola przepuściła obce ścinki. |
| S08d · zamknięty | Czy obie strony potwierdzają styk? | [Wyniki](docs/S08d/README.md). Ścisła reguła traci większość dodatkowych trafień. Trzy obce styki D2 powstały już w S08. |
| S08e · zamknięty | Które grupy sprawdzać najpierw? | [Wyniki](docs/S08e/README.md). Główna metoda wybrała 0/6 mieszanych grup, wariant bez ważenia nadrukiem 4/6. Wszystkie powtarzały te same dwa obce styki. |
| S08f · zamknięty | Czy podobieństwo zwiększa ryzyko pomieszania? | [Wyniki](docs/S08f/README.md). Brak obcych styków w 280 pulach DeepRec. Cztery na sztucznych formularzach tego samego wzoru. Znany błąd D2 powrócił 56/56 razy. |
| S08g · zamknięty | Kiedy zostawić brzeg bez sąsiada? | [Wyniki](docs/S08g/README.md). Usunięto 4 z 6 różnych obcych styków. Lokalna ocena jasności ograniczyła straty na D2. Niewykryta podmiana w tabeli zmieniła liczbę. |
| S08h · zamkni��ty | Kiedy obcy ścinek zastępuje brakujący fragment tego samego wzoru? | [Wyniki](docs/S08h/README.md). W próbie głównej 0 podmian. W próbie dodatkowej 13 po usunięciu obu sąsiadów odpowiednika i 0 po usunięciu dwóch odległych ścinków. |
| S08i · zamknięty | Czy ustawienie fizycznych pasków zgadza się z oryginałem? | [Wyniki](docs/S08i/README.md). 120 porównań z wzorcami, 25 stron ze zgodnością wszystkich styków, 7 z rozbieżnością, 88 bez pełnego rozstrzygnięcia. |
| S08j · zamknięty | Czy szerokości fizycznych pasków wskazują początek strony? | [Wyniki](docs/S08j/README.md). Odrzucono regułę. 0/8 napraw i 9 regresji. Zachowujemy S08i. |
| S08k · zamknięty | Czy ciągłość wierszy odróżnia brzeg strony od wewnętrznego połączenia? | [Wyniki](docs/S08k/README.md). Naprawa 1/8 bez strat w 104 poprawnych stronach. Na D074 obraz się pogorszył. |
| S08l · wynik wycofany | Czy dyfuzja uzupełnia szczeliny? | [Historyczny pilotaż](docs/S08l/README.md). Niewiarygodne adresy wzorców uniemożliwiają rozstrzygnięcie. |
| S08l.1 · audyt | Czy porównujemy tę samą literę? | [Zgłoszenie D002/736](docs/S08l1/README.md). Wykryto pomyłkę wiersza. W obu korpusach występują duże przesunięcia. |
| S08l.2 · pilotaż zakończony | Jak daleko dojdziemy samą geometrią? | [Kontrola](docs/S08l2/README.md). Spadek błędu na D2, jeden układ 2D zgodny z ilustracją DARPA. Brak walidacji na oryginałach po cięciu krzyżowym. |
| S08l.3 · otwarty równolegle | Czy zgodność czterech krawędzi powtarza się na niezależnych układach? | Pozyskać fizyczne ścinki z oryginałami, oddzielić kontrolę pomocniczą. Zamrozić kryteria, zbadać błędne połączenia, kolizje i odmowę. Sprawdzić adresy znaków i deformacje na D3. |
| S08m · w kolejce | Kiedy AI poprawia całą kreskę bez zmiany znaku? | Dopiero po weryfikacji etykiet i powtórzeniu treningu. Ocenić błędne połączenia i rezygnację z uzupełnienia. |
| S09 · pierwszy generator | Czy da się rozdzielić cięcie, ubytki i obrazowanie? | [Wirtualna niszczarka](docs/S09/README.md). Cztery profile, kontrola zapisu pikseli i próba na obrysach DARPA. |
| S09a · pilotaż zakończony | Czy wstępne uczenie na symulacji pomaga w wyborze sąsiada? | [Porównanie](docs/S09a/README.md). Obecna symulacja pogorszyła wynik lokalny na fizycznych paskach. Nie promujemy wag. |
| S09b · zakończony pilotaż | Ile wnosi nadruk przy brzegu rzeczywistych pasków? | [Połączenie cech](docs/S09b/README.md) poprawia wybór po wyrównaniu. Niezależne zakłócenia obniżają wynik. Sprawdzono cyfrowo [ramkę A4](docs/S09b/Stanowisko.md) do zdjęć z dwóch stron. |
| S09c · paski sprawdzone | Kiedy odrzucić połączenie? | [Dłuższa krawędź](docs/S09c/README.md) poprawiła wybór. Wśród 370 przyjętych par wystąpił błąd D077. Kontrola z ukrytym sąsiadem wymaga dalszej pracy. |
| S09c · próba fizyczna otwarta | Czy te same ścinki pozostają na miejscu podczas fotografowania? | [Formularz i procedura](docs/S09c/START.md) do porównania serii A–B–A bez poruszania płyt i po obrocie. Wymaga zdjęć z kluczem. |
| S09c.1 · pojedyncza próba | Czy sam prompt wystarcza do ustalenia kolejności na D002? | [GPT-6.3 Astra i S08i](docs/S09c1/README.md) uzyskały po 27/27. Uwzględnić gotowy model jako punkt odniesienia przed decyzją o dalszym treningu. |
| S09c.2 · pilotaż zakończony | Czy model rozdzieli kosz na strony i połączy ścinki? | [Trzy próby](docs/S09c2/README.md). Sortowanie działa częściowo przy odmiennych krojach pisma. Zachować pulę nierozpoznanych ścinków i sprawdzić osobno podobne strony. Kontrola DARPA ma niepełny klucz. |
| S09c.3 · pilotaż zakończony | Czy Astra i Terra potrafią ocenić dopasowanie na podobnych stronach? | [Próby całego kosza i lokalnych połączeń](docs/S09c3/README.md). Przy pięciu wyrównanych opcjach Astra podjęła 40/40 poprawnych decyzji, Terra 39/40. Sprawdzić wyszukiwanie i wyrównanie bez klucza przed walidacją na realnym koszu. |
| S09c.4 · pilotaż zakończony | Czy znajdziemy sąsiada wśród pięciu bez pozycji i zwrotu? | [Wyniki i ograniczenia](docs/S09c4/README.md). Na planszach E wariant wzajemny odzyskuje 57,9% skierowanych styków. Na skanie DARPA progi zgodności kształtu odrzucają wszystko. Sprawdzić tolerancję na zmiany obrysu i błąd wyrównania. |
| S09d · pomiar zakończony | Ile zależy od wyrównania pasków w S08i? | [Wyniki](docs/S09d/README.md). Wyrównanie każdej pary niezależnie daje 953/1045 pierwszych trafień, o 24 więcej po ujednoliceniu pikseli. Na ścinkach DARPA 18/132 znanych kierunków w piątce. |
| S09e · pomiar zakończony | Czy długie styki pomagają w wyborze krótkich? | [Pomiary](docs/S09e/README.md). Główny wariant stracił dwa trafienia długie. W próbie dodatkowej przy ochronie ich miejsc i pomiarze papieru wynik krótki wzrósł z 1/54 do 11/54, długi pozostał 17/78. |
| S09f · pomiar zakończony | Czy uśrednianie odstępów stabilizuje piątkę? | [Raport](docs/S09f/README.md). Zgodność list wzrosła o 1,82 p.p., średnia liczba trafień spadła o 0,07. Bez zmiany wariantu. Osobno 3/36 kierunków na rzeczywistych paskach UnShredder. |
| S09g · pomiar zakończony | Gdzie gubimy sąsiadów na paskach z drukiem? | [Raport](docs/S09g/README.md). Wiersze poprawiły pion dla 18/18 par. Sieć S09b znalazła 12/18 par w piątce. Na długich bokach DARPA spadek z 17 do 2 trafień na 78. Pozostaje S09e. |
| S09h · pomiar zakończony | Co ogranicza trafność na fizycznych ścinkach krzyżowych? | [Raport](docs/S09h/README.md). Właściwy pion 33/39, w piątce z prawidłowym ustawieniem 9/39. Najwięcej strat po wyrównaniu. |
| S09i · pomiar zakończony | Czy kierunek przeciętych kresek i lokalny obrys pozwalają wyróżnić sąsiada? | [Raport](docs/S09i/README.md). Przy stałym pionie 23/78 kierunków i 13/39 par. Większość poprawy dało zwiększenie wagi obrysu. |
| S09j · pomiar zakończony | Czy obrys pomaga ustalić pion bez pomiaru liniatury? | [Raport](docs/S09j/README.md). Bez jawnej liniatury 6/39 par. Z liniaturą pion 35/39, nadal 13/39 trafień. S09i zachowany. |
| S09k · pomiar zakończony | Czy zgodność małych układów 2D poprawia wybór sąsiadów? | [Raport](docs/S09k/README.md). 25/78 kierunków, nadal 13/39 par; bez geometrii te same trafienia. S09i zachowany. |
| S09l · pilot zakończony | Czy top 3 i Terra pomagają w iteracyjnej rekonstrukcji? | [Raport](docs/S09l/README.md). 46 vs 41 wystąpień styków, Terra 2 vs 1 na sześciu korzeniach, bez przewagi nad top 1. Tylko pilot DARPA, niezależny materiał nadal wymagany. |
| S09m · pomiar zakończony | Czy zamiana, cofanie i rozwijanie wzdłuż wierszy daje lepszy kontekst? | [Raport](docs/S09m/README.md). RH: 67 vs 46 wystąpień, 8 vs 10 różnych styków. H: 12 vs 11 różnych w top3. Bez promocji. |
| S09n · pilot zakończony | Czy Terra wykorzysta dłuższe ciągi tekstu do wyboru top3 i cofania? | [Raport](docs/S09n/README.md). 144 oceny, jeden wspólny znany styk na końcu, 8/8 paneli o jednakowych ocenach. Bez promocji. |
| S09o · pilot zakończony | Czy porównanie różniących się styków odróżni hipotezy? | [Raport](docs/S09o/README.md). 12/12 vs 4/12 rozstrzygnięć; 9 vs 7 wystąpień, lecz reguła X także 9. Bez promocji. |
| S09p · pilot zakończony | Czy tekst daje przewagę po wyrównaniu geometrii i liniatury? | [Raport](docs/S09p/README.md). 12 vs 11 wystąpień pełny vs kontrolny; faza i losowanie też 12. Bez dowodu semantyki i bez promocji. |
| S09q · pilot zakończony | Czy kontekst słów rozstrzyga przy identycznej geometrii? | [Raport](docs/S09q/README.md). Pełny 16/16, wąski pas 16/16 odmów. Pozytywna kontrola, bez promocji. |
| S09r · pilot zakończony | Czy pełny kontekst pomaga przy pięciu opcjach i przeciętych literach? | [Raport](docs/S09r/README.md). Top3 15/16, OCR 14/16, kreska 11/16; 2/4 odmów przy braku sąsiada pełnym obrazem. Bez promocji. |
| S09s · pilot zakończony | Czy wiązka top3 utrzymuje prawidłowy łańcuch przy trzech stykach? | [Raport](docs/S09s/README.md). Pełny obraz 8/8 końcowe top1, OCR 3/8, kreska 0/8; budżet 280 per ramię. Bez promocji. |
| S09t · pilot zakończony | Czy wiązka pomaga we wspólnym koszu i przy braku fragmentu? | [Raport](docs/S09t/README.md). Top1 2/4, top3 1/4, cofanie 1/4, poszerzenie 3/4. Bez promocji. |
| S09u · pilot zakończony | Czy adaptacyjny budżet uratuje hipotezy przed oceną? | [Raport](docs/S09u/README.md). Dynamiczny top1 4/6, silny 3/6, pozostałe 2/6. Bez promocji. |
| S09v · pomiar zakończony | Czy lepszy generator zwiększa pokrycie? | [Raport](docs/S09v/README.md). 44/48 vs 45/48 top12, końcowe top3 2/12 dla wszystkich trzech pętli matematycznych. Bez promocji. |
| S09w · pomiar zakończony | Czy Terra utrzyma więcej poprawnych prefiksów na nowych tekstach? | [Raport](docs/S09w/README.md). Top1 4/12 w obu ramionach vs 1/12 matematyczny, końcowa odmowa 12/12 na brakujących. Bez promocji. |
| S09x · pomiar zakończony | Czy ochrona budżetu najlepszej hipotezy zwiększy odzysk? | [Raport](docs/S09x/README.md). Top1 6/9 przy 8+3+1 vs 4/9 w obu dynamicznych; 2 błędne końcowe akceptacje na brakach. Bez promocji. |
| S09y · pomiar zakończony | Czy osobny weryfikator zatrzyma błędną akceptację bez utraty odzysku? | [Raport](docs/S09y/README.md). 10 poprawnych zachowanych, 2 błędne wyeliminowane, 21/21 odmów na brakach. Próba wtórna, bez promocji. |
| S10a · przygotowanie zakończone | Przygotowanie walidacji na rzeczywistych ścinkach | [Protokół i harness](docs/S10a/README.md), 5/5 testów; bez skanów i promocji. |
| S10b · cyfrowy pilot zakończony | Ślepy agent, kontrolowana siatka symulowana | [Wynik](docs/S10b/README.md): 396/404 top12, 38/38 zaakceptowanych par, odzysk 18,8%. Bez promocji. |
| S10c · pilot zakończony | Nowy kosz cyfrowy, globalny top3 układów 2D z perturbacją | [Wynik](docs/S10c/README.md): A+B 76→92/107; C odmowa. Żadna pełna strona zaakceptowana. |
| S10e · pilot zakończony | Wcześniejsza ocena semantyczna i perturbacje grupowe | [Wynik](docs/S10e/README.md): 54/68 pozycji kompozycja, 38/68 niezależny wybór; C split negatywny. |
| S10f · pilot zakończony | Lokalna kontrola napraw, łańcuchy przed separacją C | [Wynik](docs/S10f/README.md): A 30/36 pozycji, B pogorszenie; 27/27 blokad; C brak przewagi nad globalnym. |
| S10g · pilot zakończony | Permutacje wierszy i kontekst przed/po | [Wynik](docs/S10g/README.md): 80→82/106 par, B bez pogorszenia, 0 pozycji; C miękki bonus 46/92. Bez promocji. |
| S10h · pilot zakończony | Kolejność wierszy/kolumn i dwie rundy top3 | [Wynik](docs/S10h/README.md): 84→91/107 par, 20→44/68 pozycji; C bonus pogorszył, jedna blokada utracona. |
| S10i · pilot zakończony | Weryfikacja zmienionych styków i cofanie, bezpieczny rodzic C | [Wynik](docs/S10i/README.md): 116→131/204 par (po audycie 124), 42→76/132 pozycji (po audycie 58); 1 błędna blokada. |
| S10j · pilot zakończony | Selektywne naprawy i dwa poziomy zaufania | [Wynik](docs/S10j/README.md): 113/204 lokalna semantyka (zero utrat prawdziwych par), 128/204 geometria chroniona kosztem pozycji. Bez promocji. |
| S10k · pilot zakończony | Wielokryterialna retencja hipotez, granice strony i kolejność tekstu | [Raport](docs/S10k/README.md): 140/202 par i 57/132 pozycji vs 138 i 22 w geometrii + agent; C strata przed shortlistą. Bez promocji. |
| S10l · pilot zakończony | Retencja odmiennych przesunięć i przypisań stron, kontekst wierszy | [Raport](docs/S10l/README.md): oracle top3 2→27 pozycji; agent 45 vs 54 par, przypisania stron 36 vs 42. Bez promocji. |
| S10m · pilot zakończony | Rekombinacja odmiennych hipotez | [Raport](docs/S10m/README.md): 647 układów, agent 43 vs 42 par, 36 vs 32 przypisań, 0 vs 1 pozycji; strata 15→1 przed rekombinacją. Bez promocji. |
| S10n · pilot zakończony | Chronić szerszy kosz przed redukcją | [Raport](docs/S10n/README.md): 426/457 układów, agent 36→31 par, 1→2 pozycji, 34→36 przypisań; osobna retencja ról gorsza. 447/447 testów. Bez promocji. |
| S10o · pilot zakończony | Podział stron przed układaniem | [Raport](docs/S10o/README.md): 30→31 par, 1→0 pozycji i 34→34 przypisań; idealny podział diagnostycznie max 53 par i 21 pozycji. 451/451 testów. Bez promocji. |
| S10p · pilot zakończony | Weryfikacja sygnału przynależności strony | [Raport](docs/S10p/README.md): 9/2/3 grupy train/val/test; rank 128/192 vs learned 130/192; trudne grupy blisko losowych, bez promocji. 456/456 testów. |
| S10q · pilot zakończony | Wyrównana typografia i repulsywne dowody duplikatu | [Raport](docs/S10q/README.md): 23/28 par homologicznych Q1, 0 błędnych wykluczeń; Q2/Q3 brak detekcji. Rank i repulsja 100/192, bez promocji. 459/459 testów. |
| S10r · pilot zakończony | Wspólne pozycje i przynależność | [Raport](docs/S10r/README.md): 106→117/282 styków i 2→23/192 pozycji w różnych ramionach; 35 trafnych par, bez promocji. 462/462 testów. |
| S10s · pilot zakończony | Kotwice absolutnej współrzędnej | [Raport](docs/S10s/README.md): 125→130/279 styków, 10→23/192 pozycji; top AUC słabe, bez promocji. 468/468 testów. |
| S10t · pilot zakończony | Granice dłuższych pasów i ocena w pętli | [Raport](docs/S10t/README.md): 122→148/282 styków, 3→21/192 pozycji; 471/471 testów, bez promocji. |
| S10u · pilot zakończony | Lokalna semantyczna naprawa w pętli top3 | [Raport](docs/S10u/README.md): wtórny T2 start 44, kontrola 41, agent 45/93; 474/474 testów, bez promocji. |
| S10v · zamknięty przegląd strategii | Replikacja, kontrola seedów i decyzja | [Raport](docs/S10v/README.md): 2/4 przewaga A2, semantyka 77 vs 76/194; brak spełnienia kryteriów, stop cyfrowego strojenia. |
| S10w · pomocniczy pilot fizyczny | Odmowa przy brakujących rzeczywistych paskach | [Raport](docs/S10w/README.md): 566/826 i 41 błędów → 298/826 i 0; jeden arkusz, bez promocji. |
| S10x · pilot fizyczny | Lokalne top3 DARPA i perturbacja | [Raport](docs/S10x/README.md): 21→23/72 top3, pula 26; model 3 vs geometria 5 potwierdzonych styków. Bez promocji. |
| S10y · pilot fizyczny | Top12 i archiwum rodzin | [Raport](docs/S10y/README.md): 27→36/78 kierunków; 25→34/72 oracle z archiwum, top1 21. Bez promocji. |
| S10z · pilot fizyczny | Adaptacyjny powrót i kontrola krótkich boków | [Raport](docs/S10z/README.md): 21/72 pierwszych, 68,1% mniej logicznych odwiedzin względem top12; krótkie 6/54 rank1. Bez promocji. |
| S10aa · pilot fizyczny | Czwórki, domknięcie pionowe i kontrola null | [Raport](docs/S10aa/README.md): 21→23/72 rank1 (jedna fizyczna para), top3 25 bez zmian. Challenger, bez promocji. |
| S10ab · audyt częściowy | Wzajemność i rozszerzenia 2×3 | [Raport](docs/S10ab/README.md): 1100→505 wspieranych przy 23/72 rank1. Maski niedostępne. Bez promocji. |
| S10ac · pilot fizyczny | Domknięcie XY i kolizje | [Raport](docs/S10ac/README.md): 1100→220 wsparć przy 23/72, top3 25. 508/508 testów. Bez promocji. |
| S10ad · pilot fizyczny | Zgodne grupy 2×3 | [Raport](docs/S10ad/README.md): 249→24, 5/72 pokrytych, 3 ślepe plansze. Bez promocji. |
| S10ae · pilot fizyczny | Ślepa ocena i wzrost pojedynczy | [Raport](docs/S10ae/README.md): 173 korzeni, 38/72 pokrytych, 18 kierunków nowych w top3; audyt S10ad nierozstrzygnięty. Bez promocji. |
| S10af · pilot fizyczny | Ocena semantyczna i różnorodność | [Raport](docs/S10af/README.md): 35→38 korzeni, top12 45; agent 5→6 potwierdzonych wystąpień. Bez promocji. |
| S10ag · pilot fizyczny | Wartość kontekstu pięciu ścinków | [Raport](docs/S10ag/README.md): 2 vs 2 potwierdzone styki, oba już liderami. Bez promocji. |
| S10ah · pilot fizyczny | Diagnostyka odzyskiwania alternatywy | [Raport](docs/S10ah/README.md): 3→6 lokalnie, 3→4 kontekst; utrata 1 potwierdzonego lidera. Bez promocji. |
| S10ai · pilot fizyczny | Weryfikacja podmiany | [Raport](docs/S10ai/README.md): 7/7 zaakceptowanych, 6 potwierdzeń, utrata lidera pozostaje. Bez promocji. |
| S10aj · pilot fizyczny | Fizyczna kontrola perturbacji | [Raport](docs/S10aj/README.md): 34/36 kontroli położenia dla atramentu; AH retrospektywnie 7/9. Bez promocji. |
| S10ak · zakończony pilot | Replikacja i nowe fizyczne dane | [Raport](docs/S10ak/README.md): 3→7 z obrysem, bez utraty; DARPA 2–5 (33 skany, 10 013 wstępnych regionów). Bez promocji. |
| S10al · zakończony pilot | Transfer na DARPA 2 | [Raport](docs/S10al/README.md): 370 regionów, 21 par /42 kierunki, top12 8 zgodnych, obrys top3 4→7, agent 1→4 z/bez bramki. Bez promocji. |
| S10am · zakończony pilot | Poszerzenie wyszukiwania | [Raport](docs/S10am/README.md): 8→20/42 ID+lag; beam3 bez poprawy, agent 4/6 wzbogaconych, obrys 3/6. P3 segmentacja 1105 regionów. Bez promocji. |
| S10an · zakończony pilot | Transfer na DARPA 3 | [Raport](docs/S10an/README.md): 15 par/30 kierunków, top12 6→top50 10, top200 ID 27; znana para oracle 30/30 z 3 lagami. Bez promocji. |
| S10ao · zakończony pilot | Ocena szerokiej puli | [Raport](docs/S10ao/README.md): 5,28 mln hipotez, 32/42 i 27/30 dostępnych; top3 4→5 i 4→3 kontekst. Bez promocji. |
| S10ap · zakończony pilot | Ślepy wybór i uczony dyskryminator | [Raport](docs/S10ap/README.md): agent 2→7/12 wzbogaconych, 1 utrata; AUC .9795 syntetyczne, blend top12 14→21/72, model sam P3 0. Bez promocji. |
| S10aq · zakończony pilot | Uczenie z trudnymi negatywami | [Raport](docs/S10aq/README.md): syntetyczne top1 107→116/192, realny top3 10→11 i top12 21→18/72 względem S10ap. P4 segmentacja 2317 regionów. Bez promocji. |
| S10ar · zakończony pilot | Niezależny transfer P4 | [Raport](docs/S10ar/README.md): 44 kierunki, 8,82 mln hipotez, top12 0→1, top200 ID 2/44, oracle 26/44. Bez promocji. |
| S10as · zakończony pilot | Nowy generator kandydatów | [Raport](docs/S10as/README.md): Top200 ID 67→77/116, aligned 61→70/116; P4 ID 2→9/44. Bez promocji. |
| S10at · zakończony pilot | Lokalne zdarzenia kreski | [Raport](docs/S10at/README.md): P4 top200 ID 9→17/44, aligned 7→13, regresja P2/P3. Bez promocji. |
| S10au · zakończony pilot | Warunkowa alokacja kandydatów | [Raport](docs/S10au/README.md): 59→50/116 przy jednej wybranej orientacji i 3 lagach; brak promocji. |
| S10av · zakończony pilot | Rozdział budżetu orientacji i przesunięć | [Raport](docs/S10av/README.md): P4 vote 6→12/44 w puli, color global top3 12→14, top1 8→6. Bez promocji. |
| S10aw · zakończony pilot | Konkurencyjne geometrie w kontekście wieloelementowym | [Raport](docs/S10aw/README.md): 8109 hipotez, 5026 z kontekstem; color top3 14→10. Bez promocji. |
| S10ax · pilot częściowy | Walidacja pionowych styków | [Raport](docs/S10ax/README.md): 9 par zaostrzonych, top4→50 ID 1→4/18, XY 0→2. Brak pełnego niezależnego klucza i regresji, bez promocji. |
| S10ay · pilot | Nowy generator krótkich krawędzi | [Raport](docs/S10ay/README.md): XY top50 2→8/18, 2→10/38; utrata P4, bez promocji. Referencje odzyskane. |
| S10az · pilot | Retencja i łączenie generatorów | [Raport](docs/S10az/README.md): fused 8/18, balanced 5/18 XY, brak poprawy. Bez promocji. |
| S10ba · przygotowanie | Zamrożenie protokołu transferu P5 | [Raport](docs/S10ba/README.md): 6233 nieoznaczone regiony, 3 strony referencyjne, protokół i model zamrożone; brak klucza i predykcji. |
| S10bb · pilotaż | Kalibracja P5 niezależnie od predykcji | [Raport](docs/S10bb/README.md): 3/80 zgodne lokalizacje na stronie 1; brak klucza, 641/641 testów. |
| S10bb2 · wykonany | Kalibracja każdej strony i próba klucza P5 | [Raport](docs/S10bb2/README.md): 54/1240 lokalizacji, mediana skali .3275 na każdej stronie, 0 par; 647/647 testów. |
| S10bb3 · wykonany | Referencyjne wyszukiwanie sąsiadów | [Raport](docs/S10bb3/README.md): 583 propozycje z 6233, 7 nowych lokalizacji, 0 par wg zamrożonego klucza; 4/5 poza kluczem spełnia progi maski, 654/654 testów. |
| S10bb4 · wykonany | Audyt geometrii referencyjnej | [Raport](docs/S10bb4/README.md): 2/5 P5 i 15/19 P2–P4 potwierdzone wizualnie przez świeże agenty; cyfrowe 99→165/180, 117→80/1080, ale oba P5 odpadają przy kolizji 2%; 658/658. |
| S10bb5 · wykonany | Model niepewności geometrii | [Raport](docs/S10bb5/README.md): 15 archiwalnych par, 360 podstawień; P4 top3 0/6, MRR 0,10984→0,10454; bez promocji, 666/666. |
| S10bb6 · wykonany pomocniczo | Rozłączne dane paskowe i nadruk | [Raport](docs/S10bb6/README.md): 122 paski, 119 par; stroke Top3 27→47 vs S02 combined, MRR .236→.383; 0 pełnych stron; 674/674. Brak promocji na krótkie ścinki. |
| S10bb7 · wykonany diagnostycznie | Transfer na krótkie krawędzie | [Raport](docs/S10bb7/README.md): 64 px Top3 54→48/357, 512 px 66→106; P4 0/6 ID+XY Top3 każda metoda. 682/682; brak promocji. |
| S10bb8 · wykonany, blok danych | Nowe źródła i bramka przyjęcia | [Raport](docs/S10bb8/README.md): 12 prób URL, 5 pozyskanych plansz LSU, 8 regionów CCSD w ilustracji, 0 dopuszczonych par; 693/693. |
| S10bb9 · kontrola techniczna wykonana | Audyt prywatnego klucza | [Raport](docs/S10bb9/README.md): 8 masek, 128 kontrolowanych modyfikacji, 0 nowych par, 704/704; bez promocji. |
| S10bb10 · pozyskano materiał pomocniczy | Pięć niezależnych kwerend | [Raport](docs/S10bb10/README.md): 439 rzeczywistych ścinków/fragmentów, 418 konkursowych obrazów, 202 pary plus 776 styków (odrębne klasy). |
| S10bb11 · wykonany pomocniczo | Transfer bez ponownego strojenia | [Raport](docs/S10bb11/README.md): PairingNet Top5 153/404 wygląd, 6/404 kształt; Dunhuang fuzja 33,85% makro Recall@5; CUMCM top3 pula 252 i 210/388. 710/710; brak promocji. |
| S10bb12 · wykonany pomocniczo | Weryfikacja lokalnych transformacji i globalne ruchy | [Raport](docs/S10bb12/README.md): 195/202 diagnostyka similarity na rozłącznych indeksach, 1,26 px. Ruchy grup i OCR bez przewagi. 717/717; bez promocji. |
| S10bb13 · kolejny | Lokalna estymacja bez klucza; komponenty grafu | Odkrywanie transformacji PairingNet bez korespondencji, ocena na zamrożonych pozytywach i kontrola konfliktów; grupy potwierdzonych styków. |
| S10bc · kolejny | Ślepy transfer P5 | Uruchomić zamrożone old/fused, odsłonić i ocenić klucz po zapisie predykcji. |
| S10d · następna bramka, oczekuje na skany | Fizyczna próba S10a | [Kryteria i procedura](docs/S10v/GATE.md); niezależny klucz, zamrożone predykcje przed oceną. |
| S10 · walidacja fizyczna, wcześniej S09 | Czy wyniki utrzymują się na prawdziwych ścinkach krzyżowych z oryginałami i zweryfikowanym kluczem? | Wynik końcowy, czas od przygotowania do weryfikacji, decyzja produktowa. |

W S01 przygotowano generator oraz sprawdzono etykiety i pomiar. Próba kalibracyjna S01b może poczekać. W S02 wykorzystano publiczne paski z ukrytą kolejnością. W S02b dodatkowo zmierzono ranking pojedynczych sąsiadów z puli wielu stron. W S08 połączyliśmy fragmenty w częściowe grupy, bez przymusowego wypełnienia luk. Pełne przypisanie grup do stron pozostaje otwarte. W S03 dane DARPA posłużyły do kontroli segmentacji. Przed S10 potrzebne są fizyczne cięcia krzyżowe z potwierdzonymi pozycjami. Sam generator pozwala sprawdzić poprawność oceny, lecz nie potwierdzi istnienia sygnału fizycznego. 17 grudnia S09 przeznaczono na symulator. Niezależną walidację przeniesiono bez zmiany wymagań do S10. S08b dodano po zaobserwowaniu spadku pokrycia na binarnych obrazach D3.

## Kontrola zakresu S00

Cel pozostaje bez zmian. Ocena technologii i konkurencji dotyczy rekonstrukcji, a budowa urządzenia i audyt skuteczności niszczenia pozostają osobnymi decyzjami. Kolejne wersje zachowują wcześniejsze raporty, konfiguracje doświadczeń i wyniki.
