# S10aw · kontekst czteroelementowy
18 grudnia 2026 · v0.10.77 · pilot rozwojowy, bez promocji.

## Protokół
Zamrożone propozycje S10av (color i vote two_orient). Pierwsze 12 fizycznych ID, maks. 3 warianty na ID = 36 hipotez AB na korzeń i metodę. Ten sam zestaw hipotez oceniono lokalnie i kontekstowo; kontekst wymaga dodatkowych obliczeń, nie ma identycznego kosztu całkowitego jak ocena pary.

Dla A i B wybieramy po 4 kandydatów poniżej z całej puli obu orientacji, bez dostępu do klucza. Deskryptor brzegu z 32 próbek obrysu, atramentu i gradientu plus względna szerokość. Wstępnie 32 orientacje, dopasowanie przesunięcia w zakresie ±18% szerokości wokół środka. Każdy punktowany raw seam (S10av), unikatowy fizyczny ID. Dla A-B-C-D rozpatrujemy do 16 kombinacji C,D i trzy niezależne przesunięcia boczne C-D z pełnej, wcześniej zamrożonej macierzy S10am/an/ar. Wszystkie cztery fizyczne ID różne. Pozycja D wyznaczona niezależnie przez dwa szlaki; zgodność exp(-|dx|/4-|dy|/max(4,tol·scale)), próg .03. Kolizja rzeczywistych masek <=8%; następnie ocena dolnego styku. Wynik kontekstu = zgodność × (.25 pion A-C + .25 pion B-D + .50 poziom C-D) × kara kolizji. Brak kontekstu: zero. Końcowy wynik = (1-w) ocena AB S10av + w kontekst, w=0/.15/.30/.50; wybrany najlepszy wariant dla każdego ID. Kontrola: 30 permutacji ocen kontekstu w ramach tego samego korzenia, w=.30. Cechy i reguły zamrożone przed oceną. P5 nie odczytano.

## Wyniki
P2/P3/P4 odpowiednio 42/30/44 referencyjnych kierunków, 41/29/43 korzeni. Liczba hipotez 2950/2086/3073, z kontekstem 1583/636/2807 (53.7%/30.5%/91.3%). Łącznie 8109 hipotez, 5026 z kontekstem, 129612 logicznych kombinacji pionowych (liczone na każde użycie kontekstu, cache współdzielony). Unikatowe wywołania kontekstu 2904/2081/3064, zapytania pionowe 510/564/1290, czas 16.1/18.0/65.4 s CPU. To test rankingu, nie pełna rekonstrukcja; nieznane połączenia C,D nie są oznaczone jako błędne ani prawidłowe.

| Gałąź | Zbiór | Pula AB z poprawną geometrią | Poprawny AB z kontekstem | w=0 (top1/3/12) | w=.15 | w=.30 | w=.50 |
|---|---|---|---|---|---|---|---|
| color | P2 | 15 | 4 | 3/7/13 | 2/7/14 | 2/5/14 | 2/4/12 |
| color | P3 | 9 | 1 | 3/6/8 | 3/6/8 | 3/5/7 | 2/5/8 |
| color | P4 | 1 | 1 | 0/1/1 | 0/0/1 | 0/0/1 | 0/0/0 |
| vote | P2 | 9 | 1 | 7/8/9 | 7/8/9 | 3/8/9 | 3/4/8 |
| vote | P3 | 1 | 1 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| vote | P4 | 2 | 0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |

Color razem: w=0 6/14/22; w=.15 5/13/23; w=.30 5/10/22; w=.50 4/9/20. Średni wynik permutacji przy w=.30 wynosi 5.80/12.17/21.20. Vote razem: w=0 7/8/9; w=.30 3/8/9, kontrola średnio 4.40/7.63/8.87. Brak korzyści top1/top3. Na P4 łatwość znalezienia pasującego geometrycznie układu przy częściowej referencji nie dowodzi jego poprawności; 91,3% wszystkich hipotez ma kontekst, a tylko 1/3 prawidłowych kierunków dostępnych w obu gałęziach (liczonych jako wystąpienia) ma kontekst. Konkretna ilustracja P2-3-008:1 → P2-3-037: poprawny AB lag 26 px roboczych, kontekst .216; błędny lag -191 w tej samej orientacji uzyskał .237. C,D nie mają zweryfikowanego klucza. 

Decyzja: nie promować. Najpierw potrzebujemy osobnej, wiarygodnej oceny generatora krótkich (pionowych) styków — na obecnej częściowej referencji znamy wyłącznie styki boczne. S10ax: z istniejących zgodnych rejestracji P2/P3/P4 przygotować kandydatów do odrębnego pionowego klucza, niezależnie zweryfikować pary i ocenić top4/12/50 wraz z przesunięciem; dopiero potem wrócić do kontekstu. P5 zachowany. Audyt dryfu: zakres zgodny, nie wnioskujemy o odczytanej treści bez potwierdzenia.

## Reprodukcja
```bash
python context_s10aw.py ../al ../am ../av/p2 ../aw/p2
python evaluate_s10aw.py ../al ../al ../aw/p2
python context_s10aw.py ../am/p3 ../an ../av/p3 ../aw/p3
python evaluate_s10aw.py ../am/p3 ../an ../aw/p3
python context_s10aw.py ../aq/p4 ../ar/matrix ../av/p4 ../aw/p4
python evaluate_s10aw.py ../aq/p4 ../ar/key ../aw/p4
python -m unittest discover
```
606/606 testów (5 nowych). Pełne hipotezy z pozycjami, oceny i skróty w paczce pomiarowej.
