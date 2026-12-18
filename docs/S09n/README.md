# S09n · Ślepa ocena Terra większych układów
18.12.2026 · v0.10.18 · [protokół](protocol.md) · [miary](metrics.csv) · [korzenie](seeds.csv) · [oceny](judgments.csv).

Cztery nowe korzenie 82, 131, 160, 180 (losowanie spośród ścinków o dużym udziale ciemnych pikseli). H: premia poziomych styków; RH: dodatkowa naprawa przez usuwanie i ponowne dopełnienie. G: geometria; T: rzeczywisty GPT-6.1 Terra, bez dostępu do plików innych niż zanonimizowane obrazy. Na poziomach 5, 7 i 10 otrzymał maksymalnie sześć hipotez dla każdego korzenia i ramienia. Wybrane top3 rozwijano dalej. Wszystkie cztery ramiona osiągnęły 10 sztuk dla każdego korzenia. Klucz odczytano dopiero po zamrożeniu decyzji.

| Ramię | Top1 / top3 różne (5 szt.) | Top1 / top3 różne (7 szt.) | Top1 / top3 różne (10 szt.) | Oceny geometryczne łącznie |
|---|---:|---:|---:|---:|
| HG | 0 / 1 | 1 / 2 | 1 / 1 | 1728 |
| HT | 0 / 1 | 1 / 1 | 1 / 1 | 1779 |
| RHG | 0 / 1 | 1 / 1 | 1 / 1 | 23418 |
| RHT | 0 / 1 | 1 / 1 | 1 / 1 | 23615 |

W obu ramionach z Terra top1 zmieniony względem własnej listy geometrycznej w 2/4 korzeni przy 5 sztukach; przy 7 sztukach 1/4 w HT i 2/4 w RHT. Przy 10 sztukach brak zmian na każdej liście. Na tym etapie wszystkie ramiona mają identyczne trafienie 111–131. HG w top3 na etapie 7 zachowuje jeden dodatkowy znany styk, którego nie zachował HT (nie różnicuje to końca próby). Każde ramię miało po dwa znane styki w końcowych sześciu rozważanych hipotezach, lecz tylko jeden w top3. Liczby nie są precyzją: DARPA ma tylko 66 przybliżonych znanych styków, poza nimi nie wiemy, czy połączenie jest poprawne.

## Audyt sędziego
144 oceny, 24 panele. Rozkład 0: 2, 1: 20, 2: 43, 3: 79. W rundach 5/7/10 liczba różnych stanów ocenionych przez model wynosi 24/25/27 (76 razem). W 68 grupach powtarzanych stanów (24+23+21) dwa przypadki mają rozbieżne oceny. Różnice skali między panelami mogą również wpływać na oceny. 0/8, 4/8, 8/8 paneli miało jednakowe oceny wszystkich opcji — sędzia nie potrafił ich rozróżnić. W ostatniej rundzie 36 ocen wyraźnego wsparcia i 12 sprzeczności, ale wewnątrz żadnego panelu nie ma rozróżnienia. Wspólny rdzeń często dominuje obraz; to hipoteza interpretacyjna, nie udowodniona przyczyna. Korzeń ma stałą orientację, nie wszystkie układy są pokazywane pismem do góry. Wspólna skala wewnątrz panelu może ograniczać rozdzielczość.

## Decyzja
Żadnej promocji. S09o: porównawcza ocena tylko różniących się styków, z wycinkami w natywnej rozdzielczości, całym układem jako kontekstem i oboma globalnymi orientacjami. Sędzia ma wskazać preferencję A/B/remis wraz z lokalizacją widocznego dowodu (nie dopowiada treści). Kontrolować identyczne pary oraz losowe przestawienie etykiet. Porównać z globalnym sędzią i samą geometrią przy wspólnych kandydatach, potem dopiero włączyć pętlę. Badać kontrast między konkurencyjnymi hipotezami; nie narzucać wyboru. W dalszej kolejności niezależna fizyczna walidacja — [zadanie](physical.md). Nie pozyskano nowego materiału 2D; powtórne użycie DARPA nie jest niezależnym testem.

Audyt dryfu: zakres dokumentów ze skanów ścinków zachowany. Żadnego automatycznego zatwierdzania ani generowania treści. Brak dowodu ogólnej przewagi semantyki, cztery korzenie i niepełny klucz ograniczają wnioski.

## Reprodukcja
```sh
sha256sum -c docs/S09n/pre.sha256
mkdir -p tmp09n/blind
python beam_s09n.py init workL2 tmp09n
# Wypakować zachowane judge5.json, judge7.json, judge10.json do tmp09n.
for n in 5 7 10; do
 python beam_s09n.py panels workL2 tmp09n "$n"
 python beam_s09n.py choose workL2 tmp09n "$n"
done
(cd tmp09n; sha256sum -c ../docs/S09n/frozen.sha256)
python eval_s09n.py workL2 tmp09n
python -m unittest test_s09n
```
4 nowe testy, 342 poprawne w regresji; trzy moduły niezaimportowane bez PyTorch.
Powtórne obliczenia z zamrożonymi ocenami odtworzyły każdy plik JSON i panel PNG zgodnie z SHA-256.
