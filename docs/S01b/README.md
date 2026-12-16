# S01b • Odczyt położenia z rewersu

**16.12.2026 • v0.2.1 • Stan: przygotowano próbę fizyczną.** Wszystkie poniższe pomiary wykonano na obrazach cyfrowych. Żaden wynik nie pochodzi z papieru.

## Po co oznaczamy odwrotną stronę kartki

Aby sprawdzić, ile informacji o położeniu daje sam ślad cięcia, trzeba niezależnie ustalić pozycję każdego ścinka. Na rewersie arkusza testowego umieszczamy wzór odniesienia. Odczytujemy go w osobnym procesie. Badany model może otrzymać wyłącznie awers po sprawdzeniu, czy wzór nie przebija przez papier. Taki odczyt wyznacza miejsce na kartce, a nie pozycję względem mechanizmu.

## Trzy próby cyfrowe

W każdym obrazie umieszczono 12 fragmentów strony docelowej, 3 z drugiego wzoru i 1 pusty. Ścinki mają wymiary nominalne 4 × 40, 4 × 12 albo 2 × 10 mm. Odpowiedź uznaliśmy za poprawną, gdy błąd środka fragmentu na stronie nie przekroczył 0,25 mm. Brak przypisania i błędna pozycja są raportowane osobno.

| Próba | Poprawne położenia | Odrzucone docelowe | Błędne położenia | Przyjęte obce lub puste |
|---|---:|---:|---:|---:|
| [Podstawowa](results.json) | 324/324 | 0 | 0 | 0/108 |
| [Inny silnik renderujący i odwrócone role A/B](holdout.json) | 72/72 | 0 | 0 | 0/24 |
| [Zmniejszenie do 96%](stress.json) | 48/72 | 24 | 0 | 0/24 |
| Te same obrazy po korekcie skali | 72/72 | 0 | 0 | 0/24 |

**Najważniejsza obserwacja.** Przy skali 96% wszystkie 24 ścinki 4 × 40 mm zostały odrzucone. Krótsze ścinki nadal się dopasowywały. Po przywróceniu skali odzyskano wszystkie 24 długie fragmenty. Z tego powodu pilot wymaga pomiaru wydrukowanego odcinka nominalnie 100 mm. Dwa ostatnie wiersze to pomiar na tej samej próbie.

## Co sprawdziliśmy

- 27 obrazów podstawowych. Dla każdego rozmiaru po trzy powtórzenia w 600 dpi bez dodanego szumu, 600 dpi z zakłóceniami i 300 dpi z zakłóceniami. Obrót losowy ±6° oraz możliwe odwrócenie o 180°. Zakłócenia obejmowały rozmycie, zmianę kontrastu, szum i skalę od 99,4 do 100,6%.
- 6 dodatkowych obrazów w 600 dpi. Fragmenty renderował Poppler, wzorzec PyMuPDF. Zamieniono rolami strony A i B. Maksymalny błąd przyjętego środka wyniósł 0,0768 mm.
- 6 dalszych obrazów do testu skali. Porównano wyniki przed i po korekcie tego samego obrazu. Testy wykorzystują dwa wzory i kontrolowane warunki. Nie są niezależnymi próbami na wielu modelach drukarek.

## Kontrola wyników i kolejna decyzja

Z katalogu głównego uruchom polecenia poniżej.

```bash
python check_s01b.py
python -m unittest -v
```

Skrypt kontroluje liczniki, kompletność scenariuszy i zakres błędów w zapisanych wynikach. Pełny generator wzorów, dekoder, skrypty prób i oryginalne PDF są w prywatnej kopii projektu. Audyt publiczny nie powtarza dekodowania.

Pierwsza próba fizyczna wymaga skanu 12 pełnych ścinków arkusza A, wzorem do szyby, na ciemnym tle, w 600 dpi. Robocze minimum to wykrycie 12 osobnych obiektów, co najmniej 11 odczytów i zero dopasowań do wzorca B. Następnie trzeba zbadać powtarzalność obrotu i odchylenie od znanych położeń. Nie znamy jeszcze wpływu druku, krzywizny ścinków, włókien i przesunięć papieru. Sam sukces dekodera nie potwierdzi hipotezy o odcisku mechanicznym.

[Poprzedni etap](../S01/README.md) · [Plan badań](../../ROADMAP.md)
