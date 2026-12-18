# S09o · Porównanie różniących się styków
18.12.2026 · v0.10.19 · [protokół](protocol.md) · [miary](metrics.csv) · [decyzje](decisions.csv) · [korzenie](roots.csv) · [kontrole dodatkowe](posthoc.csv).

12 nowych korzeni, 7 sztuk w każdym układzie. Top1 H oraz alternatywa z top6, wybrana bez klucza wg najmniejszej różnicy styków z preferencją poziomej różnicy. Każde ramię 12 właściwych paneli, 4 identyczne i 4 powtórzenia z odwróconą kolejnością. Dwa ślepe wywołania tego samego modelu GPT-6.1 Terra. G widział całe układy w obu orientacjach. C dodatkowo szczegóły zmienionych styków. Obie orientacje pokazują te same piksele; nie generujemy treści. Po zamrożeniu ocen odczytano częściowy klucz DARPA.

| Miara | G | C |
|---|---:|---:|
| Rozstrzygnięcia właściwe (nie remis) | 4/12 | 12/12 |
| Wybór alternatywy zamiast top1 | 4/12 | 9/12 |
| Remis na identycznych | 4/4 | 4/4 |
| Zgodność po zamianie etykiet | 4/4 | 4/4 |
| Obie decyzje rozstrzygające po zamianie | 3/4 | 4/4 |
| Wystąpienia znanych styków (top1 H: 7) | 8 | 9 |
| Różne znane styki (top1 H: 5) | 6 | 7 |
| Korzenie z przyrostem / stratą znanego styku | 1 / 0 | 2 / 0 |

W tylko dwóch z 12 korzeni alternatywy różniły się liczbą znanych styków (korzenie 52 i 104, w obu alt lepsza). G odzyskał 104, C oba; 9 to osiągalna górna granica wystąpień w tych dwóch propozycjach. Wszystkie 12 rozstrzygnięć C powołuje się na liniaturę; 4 rozstrzygnięcia G na kreski. Brak wskazania rzeczywistych słów. Więcej rozstrzygnięć nie oznacza więcej poprawności na nieznanych stykach. Klucz wtórny DARPA ma 66 znanych styków; nie liczymy precyzji. Korzenie mogą powtarzać pary. Dwa wywołania modelu nie pozwalają izolować w pełni wpływu sposobu prezentacji.

**Analiza dodatkowa po odczycie klucza:** proste wybieranie większej liczby X (remis → top1) daje dokładnie 9 wystąpień, podobnie zawsze wybór alternatywy. Większa liczba X zgadza się z 11/12 decyzji C. Oba korzenie o zróżnicowanej liczbie znanych styków mają więcej X w alternatywie. Nie ma więc dowodu, że Terra daje wartość ponad tę prostą regułę. To odkrycie po pomiarze, nie kontrola zamrożona wcześniej. W C wybór alternatywy 9/12 może wynikać z konstrukcji próby. Nie promujemy metody.

## Decyzja i S09p
Zachować mechanizm porównywania różnic, ale zbudować kontrasty o równej liczbie X, porównywalnym wyrównaniu liniatury, z drukiem w obu alternatywach, i losowo zamienioną kolejnością. Zamrozić proste reguły X/liniatura oraz wybór losowy, kontrolę pozbawioną treści (same obrysy i linie), a także pełne obrazy. Dopiero wykazana przewaga tekstu nad kontrolą fizyczną uzasadnia włączenie oceny semantycznej w pętli. Priorytet: niezależny fizyczny zbiór z pełnym kluczem (w S09o nie pozyskano). Audyt dryfu: bez generowania treści, bez automatycznego zatwierdzania; zakres zachowany.

## Reprodukcja
```sh
sha256sum -c docs/S09o/pre.sha256
mkdir -p tmp09o/global tmp09o/contrast
python contrast_s09o.py workL2 tmp09o
# Wczytać global_judgments.json i contrast_judgments.json z pakietu pomiarów.
(cd tmp09o; sha256sum -c ../docs/S09o/frozen.sha256)
python eval_s09o.py workL2 tmp09o
python posthoc_s09o.py workL2 tmp09o
python -m unittest test_s09o
```
4 nowe testy, 346 poprawnych w regresji; trzy moduły niezaimportowane bez PyTorch.
Powtórne wygenerowanie paneli odtworzyło wszystkie zamrożone pliki i obrazy zgodnie z SHA-256.
