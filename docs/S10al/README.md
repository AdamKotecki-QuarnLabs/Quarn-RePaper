# S10al · DARPA 2, pierwsza niezależna próba transferu
18.12.2026 · v0.10.66. [Pomiary](evaluation.json) · [Częściowy klucz](key.json) · [Spis ścinków](pieces.csv).

## Dane i segmentacja
Użyto `puzzle2.zip` z S10ak; 3 TIFF 400 DPI. Pełna rozdzielczość, maska magenta (G>B−20 lub G>95), domknięcie/otwarcie 3x3, obszar >=400 px, wycięcie nagłówka, wypełnienie dziur wewnątrz komponentu; orientacja PCA. Wynik 124/165/81 = 370 regionów (wcześniej 368 w 1/2 skali), 1 szeroki, podejrzenie połączenia dwóch ścinków; 369 regionów w predykcji, 738 orientacji. Oficjalny slajd podaje **około 373** ścinków; brak kompletnej prawdy dotyczącej segmentacji. Zapis PNG z alfa i hash każdego wiersza w pieces.csv. Prostowanie nie korzysta z klucza.

## Referencja
- [DARPA, oficjalny slajd](https://commons.wikimedia.org/wiki/File:Puzzle2_Solution_DARPA.png), [PNG](https://upload.wikimedia.org/wikipedia/commons/a/a8/Puzzle2_Solution_DARPA.png), 861×646, SHA256 `7ca640483488a3bc44ed6d4ad5d1e2021f51ac2da3054954fa37408833680ebc`. Oryginał ze znacznikami odpowiedzi, ok. 423×547 px.
- [Duke, ręczna rekonstrukcja](https://people.duke.edu/~ng46/borland/darpa.htm), [JPG](https://people.duke.edu/~ng46/borland/darpa-2.jpg), 599×750, SHA256 `adffbc9e2b4be1fdf59606483efa6a43b0f45ca947a1aca80ce14ae049a6e96a`. Zrekonstruowana strona z lukami, lokalne deformacje. Nie jest statystycznie niezależnym dokumentem; dwa osobne obrazy służą kontroli położenia. Raport DoD z oryginałami `15-F-0059_SHREDDER_CHALLENGE_FISCAL_YEAR_2012_RPT.pdf` znaleziono, ale HTTP403 w executorze.

Dopasowanie każdej wyprostowanej maski i atramentu do obu obrazów osobno, obie orientacje, trzy skale. Warunki: oba wyniki >=.55, margines nad innym położeniem .035, zgodna orientacja i położenie znormalizowane w 2.5% osi. 143 oficjalnych, 236 Duke po warunkach score/margin, 90 wspólnych zgodnych. 29 potencjalnych styków na bazie szczeliny, wspólnej wysokości i względnego przesunięcia; oględziny 29 plansz (bez korzystania z rankingów) zachowały 21 czytelnych styków, 8 niepewnych pominięto. Klucz to **częściowa ręcznie weryfikowana referencja**, pozycje przybliżone, nie pełna prawda. Nie wszystkie nieznane są złe. Zamrożono hash klucza, 21 fizycznych par, 42 kierunki, 41 korzeni. Tolerancja przesunięcia 28.6 px odpowiada wcześniejszemu progowi 6 w konwencji S10y. Nie deklarujemy niezależnego pomiaru segmentacji ani trafności całej strony.

## Transfer
Nowy generator przystosowuje sygnały i wagi lateralne S09d do P2 (skala 1/2, inny kolor atramentu, próg pokrycia 77). Nie jest bitowym replay S10y/S09i; zmieniono jedynie z góry określone przeliczenie geometrii oraz kontrast koloru. Nie używa obrazów referencyjnych, zamrożono hash predykcji przed oceną. Top12 odrębnych fizycznych sąsiadów na kierunek, najlepszy lag na parę. Obrys według S10aj na tych samych hipotezach; diagnostyka samego przestawienia rankingu, nie bramka agenta.

| Ramię | Top1 ID / 42 | Top1 ID+lag | Top3 ID | Top3 ID+lag | Top12 ID | Top12 ID+lag |
|---|---:|---:|---:|---:|---:|---:|
| Bazowy |3|2|6|4|11|8|
| Sam obrys w top12 |4|4|8|7|11|8|

**Decyzja:** bez promocji. Wąskie gardło to recall propozycji i alternatywne lagi (34/42 kierunków poza top12 przy wymogu położenia). S10am: poszerzyć pulę **przed** kolejnym testem agentów (top30/50, alternatywne maksima lagów, okres linii, indeksowanie cech); kontrola na P2 rozwojowa, P3 nowy zbiór testowy. Zachować ślepą bramkę S10d i wymóg gładkiego papieru z kluczem. Nie uczyć się na wynikach P3–5 przed oceną.

Powtórzenie: `python segment_s10al.py ../sources_ak/puzzle2.zip ../al`; `python reference_s10al.py ../al`; `python key_s10al.py ../al`; ręczny audyt klucza; `python rank_s10al.py ../al ../al`; `python evaluate_s10al.py ../al`. 553/553 regresji (5 nowych).

## Ślepa kontrola transferu
Na podstawie już zamrożonego top12 i częściowego klucza dobrano 3 przypadki odzysku, 1 zachowania, 3 nieznane. Wzbogacenie przez dołączenie trafnego kandydata z top12 do lidera i alternatywy nie odwzorowuje naturalnego rozkładu top3. 7 różnych fizycznych korzeni, bez powtórzenia nieskierowanych par. Losowo zmieniono kolejność opcji, świeży agent widział wyłącznie plansze, 7 wyborów bez odmów. Zamrożono wybory przed oceną. Bramka obrysu ściśle większa od lidera (jak S10ak, bez strojenia), odrzucono 1 z 5 podmian (nieznaną). Wynik: baseline 1/7 potwierdzonych, agent 4/7 (3 odzyskane, 0 utrat), agent+obrys 4/7 (3 odzyskane, 0 utrat), 4 podmiany. Bramka nie poprawiła liczby trafień względem agenta; wynik odrzuconej podmiany nieznany. Niewielka, celowo wzbogacona próba, 4 znane styki: bez promocji. `python blind_s10al.py ../al`; ocena po zapisaniu choices.json i choices.sha256: `python assess_blind_s10al.py ../al`.
