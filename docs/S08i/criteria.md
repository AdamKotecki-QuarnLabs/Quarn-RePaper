# Reguły ustalone po D2, przed oceną D3

Kolejność i obrazy D2 oraz D3 zapisano przed odczytem wzorców. SHA-256 pliku frozen.json wynosi 326812753521c802c281e1910e36941163311b926b1baf600b4623c88022b9c1. Pomiary łączymy według pozycji w tej kolejności. Położenie nadruku mierzymy na paskach przed złożeniem, co pozwala pominąć nakładanie się krzywych krawędzi na wizualizacji.

Oryginał skalujemy proporcjonalnie do 825 pikseli wysokości. Z wnętrza paska badamy siedem rozłącznych przedziałów o wysokości około 10,4% paska. W każdym pomijamy brzegi, zachowujemy wspólny obszar papieru odsunięty o 5 px od krawędzi, minimum 24 kolumny i 60 pikseli ciemniejszych niż 165. Szukamy nadruku przez znormalizowaną korelację po całej szerokości wzorca, w oknie ±195 px w pionie, dla skal 84–128% co 4 punkty. Próg 0,52 i przewaga co najmniej 0,075 nad najlepszą alternatywą odległą w poziomie o ponad 9 px.

Uwzględniamy wspólne pochylenie i skalę pionową ze zmian położenia nadruku między przedziałami tego samego paska. Potrzeba 5 par przedziałów odległych przynajmniej o dwie pozycje, z medianą przesunięcia w poziomie do 16 px na krok i pionowym krokiem 85–155 px. Tolerancja w pionie wynosi 32 px. Do lokalizacji paska potrzeba co najmniej dwóch trafień i większości w granicach 6 px od mediany po korekcie pochylenia.

Styk uznajemy za zgodny, jeżeli oba środki można zlokalizować i ich różnica w poziomie odpowiada 55–145% spodziewanego odstępu. Odstęp wynika ze średniej szerokości dwóch fizycznych pasków i skali pionowej. Reszta rozpoznanych par to sygnały rozbieżności, brak lokalizacji to niewiadoma. Na całej stronie dodatkowo sprawdzamy, czy któreś dwa rozpoznane paski występują w odwrotnej kolejności z różnicą ponad 9 px. Kolumna inversions liczy paski uczestniczące w takich odwróceniach.

Kategorie strony w kolejności pierwszeństwa. Rozbieżność oznacza odwrócenie lub niezgodny odstęp. Ocena częściowa obejmuje strony bez stwierdzonej rozbieżności z co najmniej jednym nierozstrzygniętym stykiem. Pełna zgodność w teście wymaga sprawdzenia wszystkich styków i braku rozbieżności. Nie jest to dowód poprawności każdego znaku, kompletności skanu ani zgodności pionowej. D2 jest próbą rozwojową. D3 to znany zbiór, a D049 był już wcześniej analizowany.

Na D2 wynik tej reguły to 438 zgodnych, 9 rozbieżnych i 40 nierozstrzygniętych styków. Wszystkie 9 rozbieżności dotyczy D001.
