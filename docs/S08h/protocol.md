# S08h • Plan przed uruchomieniem

17 grudnia 2026. Sprawdzamy, czy usunięcie właściwego ścinka wywołuje jego zastąpienie przez ścinek innego formularza z tego samego miejsca. Używamy niezmienionych decyzji S08c. S08g dostarcza znany przypadek kontrolny, poza pomiarem. Nie wybieramy miejsc na podstawie odtworzonego układu ani jakości dopasowania.

## Próby sparowane

Pięć wcześniej użytych wzorów, po cztery rozłączne piątki nowych wypełnień, numery kopii 10–29. Na każdym formularzu usuwamy 21 z 209 ścinków. Dla każdej piątki analizujemy pierwszą i drugą kartkę w obu kierunkach. Najpierw badamy samą parę. Potem na tych samych obrazach dokładamy pozostałe trzy kartki. Położenie na kartce, numery, nazwy, klucz i wzór pozostają poza algorytmem. Każda próba dotyczy jednej pozycji na jednej kartce.

Wybieramy wszystkie wewnętrzne miejsca, dla których początkowo występują oba rozpatrywane ścinki i czterej bezpośredni sąsiedzi na kartce docelowej. Pozostałe warunki są stałe. Porównujemy cztery zestawy dostępności rozpatrywanej pary ścinków. W puli jest tylko właściwy, tylko konkurencyjny, oba albo żaden. W puli pięciu kartek wciąż mogą występować odpowiedniki z pozostałych trzech. Nie wstawiamy elementów na ustalone miejsca. Usunięcie zmniejsza pulę o jeden lub dwa ścinki i zachowuje względną kolejność pozostałych obrazów.

## Miary

O zajęciu pozycji przez jeden ścinek świadczą co najmniej dwa prostopadłe styki z właściwymi sąsiadami, przy oczekiwanej orientacji. Odróżniamy prawidłowe wstawienie, podmianę przez badanego konkurenta oraz inne lub sprzeczne obsadzenie. Liczymy też styki częściowe i całkowity brak połączeń w czterech badanych kierunkach. Brak przypisania nie oznacza istnienia gotowej ramki z otworem. Osobno liczymy właściwe połączenia i wolne miejsca na wszystkich czterech bokach, rozdzielając usunięcie elementu od kosztu utraty poprawnych styków między nadal obecnymi ścinkami.

Główny wynik to liczba nowych podmian przez wybranego konkurenta po usunięciu oryginału w puli dwóch kartek względem obecności obu oraz liczba zmian odwrotnych. Odrębnie oceniamy pięć kartek, zachowanie po wycofaniu konkurenta i identyczność pikseli obu stron. Wymagamy przewagi nowych podmian w co najmniej pięciu różnych parach z co najmniej dwóch wzorów do uznania mechanizmu za powtarzalny. Przy mniejszej liczbie par raportujemy obserwacje bez uogólnienia. Losowania na jednym wzorze nie są nowymi typami dokumentów.

## Kontrola wykonywania

Dla szybkości można ponownie użyć macierzy kosztów obrazów obecnych w wielu wariantach. Żaden wynik porównania z usuniętym ścinkiem nie może decydować o dopasowaniu. Zweryfikować pełny zbiór styków wobec zwykłego uruchomienia S08c na pierwszym miejscu pierwszej piątki każdego wzoru, dla obu wielkości pul i wszystkich wariantów. Dodatkowo odtworzyć wszystkie wykryte podmiany przez badanego konkurenta. Zatrzymać raportowanie przy rozbieżności.
