# S09y · Niezależny weryfikator końcowy
18.12.2026 · v0.10.29 · [protokół](protocol.md) · [miary](metrics.csv) · [decyzje](decisions.csv) · [oceny styków](seams.csv).
Zamrożone końcowe Top3 z S09x (18 koszy, silny 8+3+1) i S09w (24 kosze, kreska + Terra). Dwie kohorty, 42 kosze (21 pełnych, 21 z brakiem), wszystkie korzenie wskazanych ramion. 84 ślepe panele / 252 prezentacje układów, 756 indywidualnych ocen styków (378 na wariant). Pełny obraz A, ten sam obraz z powiększeniem styków B. Sześć nowych instancji Terra, niezależnych w sensie braku dostępu do wcześniejszych ocen i klucza, nie niezależne modele. Pierwsza grupa B początkowo zwróciła jawnie niekompletny placeholder, wykluczony i zastąpiony rzeczywistą oceną dwóch partii po 7 obrazów. Plik oznaczony invalid w pomiarach nie uczestniczy w obliczeniach. 
| Polityka | Poprawne akceptacje /21 pełnych | Błędne akceptacje /42 | Odmowy przy braku /21 | Utrata poprawnych akceptacji |
|---|---:|---:|---:|---:|
| Bazowa | 10 | 2 | 19 | 0 |
| Bramka A | 10 | 0 | 21 | 0 |
| Bramka B | 10 | 0 | 21 | 0 |
| A i B | 10 | 0 | 21 | 0 |
| Sam audyt A (bez bramki) | 10 | 1 | 21 | 0 |
| Sam audyt B (bez bramki) | 10 | 1 | 21 | 0 |
Bramka = wcześniejsza akceptacja Top1 AND ten sam wybór niezależnego audytora AND wszystkie 3 styki PASS i tylko jeden układ z kompletem PASS. Bez zastąpienia wcześniejszej odmowy samodzielną oceną. Poprawność wśród zaakceptowanych: bazowo 10/12, po bramce 10/10. Odzysk z wszystkich pełnych koszy nadal 10/21; w pozostałych 11 prawidłowy pełny układ nie był w top3, a zatem bramka nie może go wygenerować.
Kohorta S09x: 6 poprawnych i 2 błędne przed, 6 poprawnych i 0 błędnych po bramce. Kohorta S09w: 4 poprawne i 0 błędnych zarówno przed, jak i po. Usunięte błędne akceptacje S09x korzenie 5 i 14. Audyt A i B samodzielnie popełnił identyczny błąd na S09x korzeniu 3 (kompletny kosz, ale prawidłowy łańcuch nie był zaoferowany). To uzasadnia zachowanie pierwotnej odmowy. 
A i B zgodne w 42/42 decyzjach, 367/378 ocen styków. Prawdziwe styki ocenione PASS: A 154/155, B 151/155. Nieprawdziwe ocenione PASS: A 4/223, B 7/223. Oceny są powiązane (te same styki powtarzają się w alternatywach i te same obrazy w obu trybach); nie należy traktować 378 styków jako niezależnych prób. B nie poprawił decyzji, a oceniany osobnymi instancjami nie może być uznany za przyczynowo gorszy.
## Decyzja
Kandydat architektury: generator 8+3+1, Terra ranking, niezależna bramka A (pełne układy, bez kosztu powiększonych paneli), w razie odmowy nie zatwierdzać ani automatycznie podmieniać układu. Zachować śledzenie źródłowych pikseli i przedwczesnych akceptacji. Bez promocji S09i, ponieważ wszystkie kosze są wtórnie wykorzystywane, cyfrowe i tylko dwa błędne zatwierdzenia w próbie bazowej. 0/21 błędów przy brakach nie dowodzi zerowego ryzyka na populacji.
**S10a — przejście do walidacji fizycznej.** Przygotować zamrożony protokół i pakiet do wydruku, rzeczywistego cięcia krzyżowego i skanowania z niezależnym kluczem, kontrolą braków i powtarzalną oceną. Z dostępnych znanych fizycznych par DARPA wykonać jedynie diagnostykę wstępną, nie nazywać niezależną walidacją. Nie kontynuować strojenia cyfrowego bez rozstrzygnięcia fizycznego; nie uruchamiać promocji bez zweryfikowanego klucza i osobnych metryk na prawdziwych ścinkach.
Audyt dryfu: zakres zachowany, wyłącznie piksele renderów, żadnej generowanej treści. Trzy nowe testy, regresja 372 poprawne, 3 błędy importu bez PyTorch. 94 artefakty identyczne po odtworzeniu z zamrożonymi ocenami.
## Reprodukcja
```sh
# Rozpakuj pomiary: tmp09v, tmp09w, tmp09x, tmp09y.
python audit_s09y.py prepare
# Użyj zamrożonych sześciu plików ocen full_[123].json, zoom_[123].json.
python audit_s09y.py eval
python -m unittest test_s09y
```
