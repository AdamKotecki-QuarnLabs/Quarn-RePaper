# S09f · Czy uwzględnienie błędu pomiaru pomaga?

17 grudnia 2026 · v0.10.10 · [Plan główny](protocol.md) · [Próba dodatkowa](local.md) · [Źródła](sources.md)

**Pozostaje metoda S09e.** Uśrednianie poprawiło powtarzalność propozycji, lecz nie spełniło zapisanego warunku zachowania średniej liczby trafień. W tym etapie nie szkoliliśmy sieci. Nie zmieniamy ręcznej weryfikacji ani wymagań S10.

## DARPA Puzzle 1

Odtworzyliśmy skan 400 dpi, 219 obszarów i 189 ścinków. Wyniki na krótkich końcach przy 123 px i listy dla siedmiu odstępów są identyczne z S09e. Znamy oś dłuższą, program wybiera zwrot, bok oraz sąsiada. Wśród 64 lokalizacji uzyskanych z ilustracji 61 obiektów ma co najmniej jeden z 66 znanych styków. Oba kierunki jednego styku są zależne. Na pełnym skanie pojedynczy pomiar i średnia dały te same 28 trafień ze 132 kierunków, czyli 16 różnych styków. Dla 25 z 61 ścinków przynajmniej jedna z pięciu propozycji ma potwierdzenie. Precyzja całego rankingu pozostaje nieznana.

W każdej ze 100 prób zmienia się podzbiór 94 ścinków używany do pomiaru okresu. Ranking nadal obejmuje wszystkie 189 ścinków. Porównujemy listę z listą tej samej metody przy pełnym pomiarze. Liczymy identyczny numer, bok i zwrot, niezależnie od miejsca w piątce. Każdorazowo 558 z 945 propozycji dotyczy krótkich boków. Średnie ważymy częstością wystąpienia siedmiu uzyskanych okresów. To nie są niezależne strony.

| Pomiar | Zachowane propozycje | Średnia trafień krótkich / 54 | Zakres | Średnia przy 5 na bok / 54 |
|---|---:|---:|---:|---:|
| Pojedynczy S09e | 87,946% | 9,53 | 5–13 | 20,91 |
| Średnia siedmiu okresów | 89,762% | 9,46 | 4–13 | 21,91 |
| Większa waga linii przy samym końcu | 89,866% | 7,21 | 4–8 | 15,61 |
| Waga lokalna i średnia | 91,889% | 7,56 | 5–9 | 15,70 |

Uśredniamy oceny przed uwzględnieniem sąsiadów po bokach. Siedem okresów w przedziale ±0,75 px co 0,25 px ma wagi 1, 2, 3, 4, 3, 2, 1. Na całym skanie warianty lokalne odnalazły odpowiednio 7 i 8 kierunków krótkich wobec 11 w S09e. Wyższa stabilność może oznaczać powtarzanie tych samych błędów. Różnica 0,07 trafienia między głównymi wariantami jest niewielka. Nie rozstrzyga o przyszłych dokumentach.

[Wszystkie wyniki](full.csv) · [Podzbiory](subsets.csv) · [Średnie](summary.csv) · [Decyzje według kierunku](pairs.csv)

## Który sygnał jest potrzebny?

1. Na pełnym skanie jest 11 krótkich i 17 długich trafień. Po wyłączeniu okresu na końcach i pozostawieniu dotychczasowych miejsc dla długich boków jest 6 i 17.
2. Przy rezerwacji miejsc od nowa bez okresu na krótkich bokach wynik to 7 i 17.
3. Po dodatkowym wyłączeniu kanału linii na długich bokach zostaje 7 i 1. Przy osobnych piątkach wynik dla długich spada z 21 do 8. Zmiana dotyczy też wyrównania par i ich konkurencji. Nie wymazaliśmy linii ze skanu, inne cechy nadal mogą na nie reagować. Próba nie mierzy skuteczności na rzeczywistym papierze bez liniatury.

## UnShredder · osobny pilotaż na paskach z drukiem

[Plan](strip_plan.md) · [Zamrożone propozycje](strips.csv) · [Początkowa ocena](registration.md) · [Skala](rescale.md) · [Skos](skew.md)

Dane p01_Shreds.png zawierają 30 długich fragmentów z maskami autorów. Prostujemy ich krzywiznę według środka maski, losujemy numery i obroty. Dla każdego boku porównujemy profil ciemnych śladów w dwóch pasmach wzdłuż krawędzi. Szukamy przesunięcia w zakresie ±180 px. Bierzemy pod uwagę obie orientacje 29 pozostałych pasków. Procedura nie otrzymuje wzorca, przydziału miejsc ani orientacji. Ocenę zapisano po zamrożeniu list. To osobna prosta metoda, inna niż sieci D3 i inne zadanie niż ranking DARPA.

Obraz p01.png służy wyłącznie do oszacowania klucza. Próba bez zmiany rozdzielczości dała dwie lokalizacje i zero par. Stosunek odstępów wierszy tekstu na paskach i na wzorcu 31,49/28,14 dał współczynnik skali 1,119. Przy założeniu stałego środka odnaleźliśmy 15 pozycji i osiem możliwych styków, ale żaden pasek nie przeszedł surowej kontroli. Współrzędne środka poruszały się systematycznie wraz z wysokością. Na 214 parach okien zmierzono wspólny skos 0,0353 px na piksel wysokości. Odrzuciliśmy maksima na pustych marginesach. Po uwzględnieniu skosu 23 paski miały co najmniej cztery silne zgodne wskazania z udziałem obu połówek. Zostaje 18 styków z takim samym porządkiem w górze i na dole.

Ocenione listy dały **3/36 kierunków** w piątce na pasek, 1/36 na pierwszym miejscu, 7/36 w piątkach na bok. Pary 15–26 i 26–14 trafiły przynajmniej w jednym kierunku. Lista dla 19 nie zawiera 24. Obraz w raporcie jest ustawiony według wzorca po ocenie. Surowe pozycje i listy pozostają rozdzielone. Przypisania odtworzyliśmy sami, po zmianach procedury oceny na tej stronie. Nie stanowią klucza wydawcy. Nie porównujemy procentów z D3 ani DARPA.

[Pozycje](skew_positions.csv) · [Kontrola kierunków](skew_pairs.csv) · [Głosy okien](scaled_votes.csv)

## Powtórzenie

Wymagane pakiety z poprzednich etapów oraz opencv-python-headless. Skopiuj dane według [wykazu źródeł](sources.md). Uruchom w kopii repozytorium. Skrypty odtwarzają pliki wynikowe. Na innym sprzęcie najpierw sprawdź różnice numeryczne i wersje narzędzi. Do samych testów regresji nie trzeba pobierać skanów.

```bash
mkdir -p tmp09f/cache tmp09f/s09e workL2 out09f
(cd tmp09f && sha256sum -c ../docs/S09f/input.sha256 && sha256sum -c ../docs/S09f/ranca.sha256)
python -c "from check_s01c import split_sheet; from pathlib import Path; print(split_sheet(Path('tmp09f/puzzle.png'),Path('workL2')))"
export OPENBLAS_NUM_THREADS=1
python smooth_s09f.py workL2 tmp09f
python control_s09f.py workL2 tmp09f
python local_s09f.py workL2 tmp09f
python eval_s09f.py
python strip_s09f.py tmp09f/test.png
python register_s09f.py tmp09f
python scale_s09f.py tmp09f
python skew_s09f.py tmp09f
python evidence_s09f.py tmp09f out09f
python report_s09f.py tmp09f out09f
python -m unittest discover
```
