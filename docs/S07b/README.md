# S07b • Cofanie sprzecznych połączeń

16 grudnia 2026 · v0.8.1 · [Plan główny](protocol.md) · [Dalsze parowania](extra_plan.md) · [Kontrola wyniku](veto_plan.md)

Na tych samych 10 parach przejście od S07 do S07b dało wzrost z 0 do 6 kompletnych rekonstrukcji. Cztery pozostałe próby zakończyły się odmową. Po dodatkowych kontrolach program przekazał do weryfikacji pięć układów. Obie strony każdego z nich zgadzały się z wycinkami źródłowymi co do piksela.

## Co i jak mierzymy

Łączymy 20 skanów D2 z archiwum DeepRec w pary imitujące awers i rewers. Dzielimy je cyfrowo na 11 × 19 części. Znamy pion oraz pary zdjęć fragmentów, ukrywamy kolejność zdjęć i pozycje fragmentów. W każdej próbie mamy jeden kompletny zestaw. Dopuszczamy równoważne odwrócenie całej kartki. Jeden błędny fragment dyskwalifikuje cały układ. Osobną kontrolę stanowi znana kartka CUMCM 2013 B z 418 obrazami i kluczem pozycji. [Źródła i przygotowanie materiału w S07](../S07/README.md).

Przetwarzamy wzajemne wskazania sąsiadów z S07 w kolejności przewagi nad najbliższym konkurentem na obu końcach. Odrzucamy propozycję, gdy wymusza sprzeczną stronę lub pozycję, nakłada dwa fragmenty na siebie albo przekracza rozmiar kartki. Silniejsze wcześniejsze połączenia zostają. Metoda nie gwarantuje najlepszego możliwego układu. Zachowujemy limity z S07, do 12 grup i 200 000 częściowych rozmieszczeń. Wybór układu uwzględnia szerokość pustej ramki i zgodność brzegów.

## Próba główna • 10 par

| Kolejność | Poprawne styki | Błędne styki | Ścinki w bezbłędnych grupach ≥4 z 2090 | Mediana największej bezbłędnej grupy |
|---|---:|---:|---:|---:|
| S07 przed składaniem | 2971 | 68 | 237 | 1 |
| Cofanie w losowej kolejności | 2762 | 44 | 648 | 11,5 |
| Cofanie według pewności | 2935 | 11 | 1825 | 199 |

Liczymy też grupy z kartek odrzuconych. Pojedyncze ścinki pomijamy, brak bezbłędnej grupy daje zero. Utraciliśmy 36 poprawnych styków i usunęliśmy 57 błędnych. Największa bezbłędna grupa wzrosła na dziewięciu parach, na jednej pozostała bez zmian. Średni przyrost to 154,2 fragmentu. Przedział opisowy 95% z 5000 losowań par wynosi 101,4–197,3. Dwa układy przekroczyły limit liczby grup, w dwóch zabrakło rozmieszczenia bez kolizji. Zmiana tasowania nie zmieniła wyniku głównego. CUMCM zachowało 209/209 pozycji również po obu kontrolach. Spełniliśmy cztery kryteria z planu.

[Wyniki zbiorcze](results.json) · [Każda para](pages.csv) · [Ponowne tasowanie i 90 zestawień](control.json) · [Wyniki parowań](pairings.csv)

## Jak często pełny układ jest błędny

Pierwsze 90 dodatkowych zestawień dało 49 poprawnych układów, 9 błędnych i 32 odmowy. W dwóch z dziewięciu przypadków poprawne grupy błędnie rozmieszczono. Dołączyliśmy kolejne 90 zestawień. Łącznie to wszystkie 190 par z tych samych 20 skanów. Każdy skan występuje 19 razy.

| Etap | Poprawne | Błędne | Odmowy |
|---|---:|---:|---:|
| Po ułożeniu grup | 102 | 19 | 69 |
| Po sprawdzeniu pojedynczych ścinków i zamian par | 99 | 2 | 89 |
| Po dodatkowym sprawdzeniu całych pasów | 97 | 0 | 93 |

1. Sprawdzamy odwrócenie każdego ścinka oraz każdą zamianę dwóch ścinków we wszystkich czterech wariantach stron. Jeśli inna konfiguracja obniża koszt lub daje remis, wstrzymujemy wynik. Koszt obejmuje styki obu stron i zewnętrzne brzegi. W ostatnich 90 zestawieniach wykryliśmy tak 9 z 10 błędnych układów.
2. **Analiza po obejrzeniu dwóch błędów.** W parze 02–04 odwróciło się sześć fragmentów w pierwszym rzędzie, a w 13–02 przesunęły się cyklicznie trzy fragmenty w ostatnim rzędzie. Dodaliśmy kontrolę wszystkich ciągłych odcinków długości co najmniej dwóch ścinków w każdym wierszu i kolumnie. Badamy odwrócenie i każde przesunięcie cykliczne. Ponownie remis lub poprawa wstrzymuje wynik. Test zatrzymał oba błędy oraz dwa prawidłowe układy. Nie poprawia obrazów.

**Granica wniosku.** Program zwrócił 51,1% układów. Brak błędów wśród 97 przyjętych wyników dotyczy znanych danych. Ostatnia reguła wymaga sprawdzenia na nowych dokumentach. Cyfrowa siatka nie pozwala ocenić odcisku mechanicznego konkretnej niszczarki.

Wariant dodatkowy z pierwszeństwem połączeń zamykających kwadrat dał początkowo 111 poprawnych, 19 błędnych i 60 odmów. Po pierwszej kontroli pozostały 4 błędy, a po obu kontrolach 101 poprawnych i 89 odmów. Zachowujemy ten wariant jako eksperyment do niezależnego porównania.

[Kontrola pojedynczych fragmentów](stability.json) · [Dane](stability.csv) · [Kontrola pasów](blocks.json) · [Dane](blocks.csv)

## Odtworzenie

Użyj środowiska S07, archiwum DeepRec pod nazwą `../datasets.zip` i materiałów CUMCM z S07. W kopii prywatnej zachowano klucz, obrazy CUMCM oraz dziesięć zapisów kontroli eksportu w `private/S07b`. Skrypty uruchom z katalogu repozytorium.

```bash
export OPENBLAS_NUM_THREADS=1
mkdir -p ../rep7b
python -m unittest discover
python run_s07b.py ../datasets.zip ../corpus7 ../private/S07/key_excerpt.md ../rep7b
python control_s07b.py ../datasets.zip ../rep7b
python pairs_s07b.py ../datasets.zip ../corpus7 ../private/S07/key_excerpt.md ../rep7b
for file in ../rep7b/*; do cmp "$file" "docs/S07b/${file##*/}" || exit 1; done
```

Wszystkie 74 testy przeszły. Powtórzenie dało identyczne pliki wynikowe. Skrypt `pairs_s07b.py` sprawdza zgodność z wcześniejszymi parowaniami zapisanymi w `docs/S07b/pairings.csv`.

### Rekonstrukcja bez klucza

```bash
python reconstruct_s07b.py /path/paired.npy /path/new_folder
```

Wejście to tablica NumPy uint8 o kształcie (209, 2, wysokość, szerokość) w skali szarości. Obrazy w pionie, po dwa na fragment w dowolnej kolejności. Katalog docelowy musi być nowy. Plik `audit.json` zawiera skróty SHA-256 obrazów wejściowych, przyjęte i odrzucone połączenia, grupy, wyniki wykonanych kontroli oraz ewentualny układ. Numer obrazu to 2 × numer fragmentu + numer strony, oba liczone od zera. Tylko status `candidate_for_review` daje `side1.png` oraz `side2.png`. Złożone obrazy wymagają weryfikacji.

## Kontrola zakresu

Zachowaliśmy S00–S07 i źródła każdego fragmentu. Kryterium pozostaje zgodność rekonstrukcji z oryginałem. Brakujące obrazy pozostają lukami. W S08 zmierzymy błędy między dokumentami, odmowy i pokrycie po wymieszaniu stron i usunięciu części ścinków. S09 nadal wymaga niezależnego materiału fizycznego.
