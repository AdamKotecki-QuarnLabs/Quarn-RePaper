# Quarn RePaper • S00

**16 grudnia 2026 · v0.1.0 · Decyzja: przeprowadzić ograniczoną próbę na papierze.**

Najistotniejszym precedensem jest praca Olsona z 2013 r. [L03]. Po połączeniu części ścinków autor przedłużał linie wynikające ze wzoru cięcia i szukał elementów wypełniających luki. Zatem sama propozycja, by wykorzystać mechanikę niszczarki do składania dokumentów, ma niską nowość. Otwarte pozostaje pytanie, ile można uzyskać ponad znany wzór, zwłaszcza gdy na ścinkach jest mało treści.

## Co wiemy o śladzie mechanicznym

| Pytanie | Siła dowodu | Wniosek |
|---|---|---|
| Czy maszyna zostawia rozpoznawalny wzór? | Dobra dla badanych konstrukcji. | McDonald i Olson porównali siedem urządzeń, w tym dwie pary tego samego modelu. Rozmiary, kształt i kąty cięcia różnicowały badane konstrukcje [L02]. |
| Czy da się ustalić kierunek? | Zależna od mechanizmu. | Kształt końców typu V pomaga ocenić kierunek przesuwu. Sam nie wyznacza orientacji tekstu ani przodu kartki [L02]. |
| Czy można rozpoznać egzemplarz? | Ograniczona. | Brassil rozważał celowe kodowanie oraz naturalne tolerancje [L01]. Różnice między egzemplarzami może tłumaczyć m.in. rocznik konstrukcji [L02]. OSAC rozdziela cechy grupy od identyfikacji egzemplarza [L05]. |
| Czy można zawęzić położenie? | Tak, po częściowym złożeniu w opisanym przypadku. | Olson rekonstruował siatkę z dwóch rodzin linii. Rys. 12 pokazuje luki i ich kształt [L03]. |
| Czy da się automatycznie przypisać pojedynczy niezadrukowany ścinek do unikalnego miejsca? | W przeglądzie brak przekonującej walidacji. | Regularność wzoru powoduje, że różne miejsca mogą wyglądać tak samo. Wynik powinien dopuszczać wiele możliwości. |

Wady mechanizmu i rozwarstwienie krawędzi są znane [L04–L06]. Te same ślady mogą czasem pomóc, a czasem usunąć informację o druku. Doświadczenie z wadliwą niszczarką nie dowodzi powtarzalności efektu na sprzęcie bez uszkodzeń. W badaniu L02 szerokości środkowych ścinków zmieniały się nieznacznie. Test obejmujący wyłącznie wąskie skraje zawyżyłby użyteczność wyniku.

## Ocena pozostałych pomysłów

| Element | Ocena oryginalności | Najbliższe prace |
|---|---|---|
| Dopasowanie krawędzi, przerwanych liter i wierszy | Niska | L07, P03, P05, P09, P10 |
| Awers i rewers w jednym wyniku | Niska | L08 analizuje także odwrócone fragmenty. P08 opisuje dokumenty dwustronne. |
| Minimalizacja energii całego układu | Niska | P08 wprost sumuje koszty między sąsiadami. L12 stosuje metodę losowego przeszukiwania. |
| Uczenie zgodności na sztucznych danych | Niska dla pasków | L10, L11 |
| Automatyczny transport i obrazowanie | Niska w ujęciu ogólnym | P06, P07, P11–P12, K03 |
| Udokumentowany przyrost jakości na ubogo zadrukowanych ścinkach | Do zbadania | Potrzebne porównanie z geometrią, wzorem Olsona i dopasowaniem treści przy takim samym czasie pracy. |

Numery P odsyłają do [mapy patentów](PATENTY.md). Oceniamy oryginalność koncepcji w przejrzanym materiale. Nowość konkretnego zastrzeżenia wymaga osobnej analizy.

## Wyniki, których nie można zestawiać w jednym rankingu

- **Paski.** Paixão i in. wprowadzili S-Cdip z 2292 paskami ze 100 dokumentów [L10]. Wu i in. raportują 94,8% na D2-mec. Liczyli średnią po 20 dokumentach angielskich z udziału poprawnie umieszczonych fragmentów [L11]. To inna miara niż odsetek stron bez błędów.
- **Cięcie krzyżowe.** Część metod zakłada prostokątną siatkę i znaną orientację [L14]. W rzeczywistym wzorze jeden długi bok może graniczyć z kilkoma fragmentami. Ocena powinna uwzględnić wszystkie odcinki wspólnej granicy.
- **Modele językowe.** ShredBench obejmuje 756 dokumentów podzielonych cyfrowo na 8, 12 lub 16 części [L13]. Pozwala badać treść, lecz nie zachowuje mechanicznych skutków cięcia. W pokazie z 15 grudnia autor deklaruje 20 minut dla czterech materiałów. Brakuje danych pozwalających powtórzyć i niezależnie ocenić próbę [K07].
- **Praca człowieka.** Zwycięzcy DARPA weryfikowali pary ręcznie. Prawie 600 roboczogodzin obejmowało także opracowanie oprogramowania [L15]. Dlatego mierzymy osobno przygotowanie papieru, obliczenia oraz czas korekt.

## Konkurencja i alternatywy

| Podmiot | Co ustalono | Czego nie potwierdzono |
|---|---|---|
| Safe-Guard / Unshredder [K01–K02] | Jeden dostawca usługi laboratoryjnej oraz narzędzia z korektą operatora. Deklaruje obsługę pasków, cięcia krzyżowego i papieru podartego. | Aktualnej dostępności handlowej, ceny, niezależnej skuteczności i czasu na partię. |
| Synca Group [K03] | Opis urządzenia z pojedynczym podawaniem ścinków, pomiarem i oceną ciągłości. Najbliższy znaleziony odpowiednik urządzenia RePaper. | Dostaw seryjnych, wydajności i skali wdrożeń. |
| Fraunhofer IPK / ePuzzler [K04, L09, K05] | Skanowanie obu stron, ograniczanie zbioru kandydatów i dopasowanie. Dla niszczarek opisano nadzór operatora. | Ekonomicznej skali masowej. Ocena Bundesarchiv dotyczy ręcznie podartych akt Stasi. |
| ChurchStreet Technology [K06] | Historyczna usługa dla pasków. | Obecnej oferty i parametrów cięcia krzyżowego. |
| Model ogólnego przeznaczenia [K07, L13] | Możliwy konkurent w pojedynczych prostych przypadkach. | Powtarzalnej rekonstrukcji wymieszanych ścinków, wierności znak po znaku i czasu całego procesu. |

Nie ma podstaw do twierdzenia, że w Polsce brakuje wykonawców tej usługi. Publikacja IPN opisuje pracę Fraunhofera, a nie polską ofertę handlową. Przed decyzją produktową trzeba porównać na tej samej partii koszt przygotowania, liczbę ręcznych poprawek i koszt poprawnie odtworzonej strony. Wartość dla odbiorcy może mieć już wiarygodne odzyskanie wybranego pola.

## Decyzja po S00

Zacząć od porównania na materiale fizycznym i generatora z poprawnym ułożeniem referencyjnym. Główny miernik to liczba kandydatów, których trzeba sprawdzić, by zachować zadany odsetek prawdziwych sąsiadów. Osobno mierzyć błędne połączenia, odsetek treści z potwierdzonym źródłem i czas operatora. Wstrzymać decyzję o prototypie urządzenia do uzyskania wyniku.

## Źródła i miejsca weryfikacji

- **L01** [Brassil, HP Labs (2002) • Tracing the Source of a Shredded Document](https://shiftleft.com/mirrors/www.hpl.hp.com/techreports/2002/HPL-2002-215.pdf). §§ 3, 6–7. Szerokość pasków, celowe kodowanie i hipoteza o tolerancjach produkcji.
- **L02** [McDonald i Olson (2013) • A Comparison of Class Characteristics Among Several Crosscut Shredders](https://journal.asqde.org/articles/192/files/6643070ca3ea8.pdf). Siedem urządzeń. Rysunki 4 i 8–9 oraz wnioski o kierunku, kątach i powtarzalności.
- **L03** [Olson (2013) • An “Ideal” Methodology for Manually Assembling Crosscut Shredded Documents](https://journal.asqde.org/articles/193/files/664307d84f226.pdf). Kroki 16–17 i rys. 12. Przedłużanie linii z częściowo złożonych ścinków.
- **L04** [Moryan (2013) • Shredded Document Reconstruction](https://journal.asqde.org/articles/200/files/664327f8d8e93.pdf). Procedura ręczna i rys. 9 z przykładem skutków uszkodzenia mechanizmu.
- **L05** [OSAC 2024-S-0017 • projekt standardu, wersja rejestrowa 2.1](https://www.nist.gov/osac/standards-library/osac-2024-s-0017). §§ 11.4.1–11.4.10. Porównanie wzoru, krawędzi i wad z materiałem wzorcowym.
- **L06** [Geller (2012) • DARPA Shredder Challenge Solved](https://redes.fi-b.unam.mx/fi_acm/2012/communications201208-dl.pdf). Relacja o rozwarstwieniu papieru na brzegach oraz o ograniczeniach konkursu.
- **L07** [Butler, Chakraborty i Ramakrishnan (2012) • The Deshredder](https://people.cs.vt.edu/naren/papers/vast12-deshredder.pdf). Dopasowanie sygnałów na krawędziach i udział operatora.
- **L08** [Li i in. (2014) • Reconstruction of Shredded Paper Documents by Feature Matching](https://onlinelibrary.wiley.com/doi/10.1155/2014/514748). Przypadki 1 i 2. Łączenie podobieństw z obu stron także po odwróceniu.
- **L09** [Nickolay, Schneider i Zoberbier • Przegląd Archiwalny IPN, t. 8](https://czasopisma.ipn.gov.pl/index.php/pa/article/download/2119/1913/2815). § 3.1. Pocięte dokumenty w systemie Fraunhofera i rola nadzoru człowieka.
- **L10** [Paixão i in. (2020) • Self-supervised Deep Reconstruction of Mixed Strip-shredded Text Documents](https://arxiv.org/abs/2007.00779). Uczenie zgodności i zbiór S-Cdip. 100 dokumentów, 2292 paski.
- **L11** [Wu, Chiang i Liu (2026) • Autonomous reconstruction of strip-shredded documents](https://ijra.iaescore.com/index.php/IJRA/article/viewFile/21113/13265). §§ 3.1–3.2. D2-mec, 20 dokumentów. Definicja poprawnej pozycji i średnia po dokumentach.
- **L12** [Dong i Melnykov (2026) • A stochastic optimization approach for shredded document reconstruction](https://pubmed.ncbi.nlm.nih.gov/40983865/). Abstrakt. Losowa optymalizacja zgodności obrazu i mieszanie stron.
- **L13** [Guo i in. (2026) • ShredBench, Findings of ACL](https://aclanthology.org/2026.findings-acl.1135.pdf). 756 dokumentów, cyfrowy podział na 8, 12 lub 16 części.
- **L14** [Prandtstetter (2009) • rozprawa TU Wien](https://ac.tuwien.ac.at/files/pub/prandtstetter-PhD-09.pdf). Rozdział 4, rys. 4.15. Regularna siatka i założenie znanej orientacji.
- **L15** [DARPA (2011) • komunikat o wyniku Shredder Challenge](https://www.esd.whs.mil/Portals/54/Documents/FOID/Reading%20Room/DARPA/15-F-0059_SHREDDER_NEWS_RELEASE.pdf). Weryfikacja par przez ludzi. Czas obejmował również tworzenie oprogramowania.
- **K01** [Safe-Guard • usługa rekonstrukcji](https://www.safe-guard.co.il/he/document-reconstruction). Opis własnego laboratorium, usługi mobilnej i używanego oprogramowania.
- **K02** [Unshredder • oprogramowanie](https://www.unshredder.com/unshredder-overview). Funkcje deklarowane przez dostawcę, podgląd i korekty.
- **K03** [Synca Group • Paper Shred Restoration Device](https://www.synca-gp.co.jp/english/project/6898684/). Opis urządzenia i odniesienie do patentu JP6898684.
- **K04** [Fraunhofer IPK • wirtualna rekonstrukcja](https://publica-rest.fraunhofer.de/server/api/core/bitstreams/6396a992-e206-4d04-9f39-e4976bfeae8e/content). Skanowanie obu stron, ograniczanie liczby porównań i dopasowanie.
- **K05** [Bundesarchiv • ocena programu rekonstrukcji](https://www.bundesarchiv.de/stasi-unterlagen-archiv/rekonstruktion/). Skala i ekonomika pilotażu na ręcznie podartych aktach.
- **K06** [Picking Up the Pieces (2003) • ChurchStreet Technology](https://www.cs.princeton.edu/~jbrassil/nytimes.pdf). Źródło historyczne. Odróżnia usługę na paskach od zapowiedzi cięcia krzyżowego.
- **K07** [Cooke, Fstoppers (15.12.2026) • pokaz Thijsa Simoniana](https://fstoppers.com/artificial-intelligence/stanford-student-says-ai-model-rebuilt-shredded-photo-and-three-documents-20-906019). Opis nagrania i braków w dokumentacji testu.
- **E01** [Europejski Urząd Patentowy • art. 54 EPC](https://www.epo.org/en/legal/epc/2020/a54.html). Upublicznienie rozwiązania a stan techniki.

[Zakres wyszukiwania](KWERENDA.md) · [Patenty](PATENTY.md) · [Plan badań](../../ROADMAP.md)
