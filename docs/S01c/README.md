# S01c • Rzeczywiste skany do badań

**16.12.2026 • v0.2.2**. Można rozpocząć S02 bez drukarki i niszczarki. Zebrano dane i sprawdzono ich spójność. Nie mierzono jeszcze skuteczności rekonstrukcji ani rozpoznawania urządzenia.

## Paski z prawdziwej niszczarki

[Paixão i in., rozdział 4.2](https://arxiv.org/abs/2007.00779) opisują przygotowanie materiału. [Skrypt autorów](https://github.com/thiagopx/deeprec-pr20/blob/master/scripts/get_dataset.sh) wskazuje [archiwum datasets.zip](https://drive.google.com/file/d/1hWpdOemB4ERppMBYRgKItK5zoGgy_qc3/view). Poniższe liczby pochodzą z odczytu plików w katalogach mechanical. Wykluczono wszystkie warianty sztuczne.

| Zbiór | Dokumenty | Paski | Maski obrysu | Przygotowanie wg publikacji |
|---|---:|---:|---:|---|
| D1 · S-Marques | 60 | 1475 | 0 | Cadence FRG712, 300 dpi |
| D2 · S-Isri-OCR | 20 | 507 | 507 | Leadership 7348, 300 dpi |
| D3 · S-Cdip | 100 | 2292 | 2292 | Procedura jak D2 |
| **Łącznie** | **180** | **4274** | **2799** | |

Kontrola obejmowała CRC całego ZIP, dekodowanie pasków oraz zgodność rozmiarów i wartości masek. D1 zawiera nietypową nazwę D00709].jpg. Zachowano oryginał i przypisano indeks 09. Nie wykryto luk między najmniejszym a największym indeksem w żadnym dokumencie. Nie przesądza to o zachowaniu wszystkich skrajnych pasków.

Najłatwiej zacząć od D2/D001. Archiwum zawiera wzorzec TIFF, dwa skany osobnych grup pasków na podkładzie, 26 JPEG i 26 masek NPY. Nazwy front i back mogą wprowadzać w błąd. Te dwa pliki nie pokazują obu stron tych samych pasków. W pakiecie roboczym maski przekonwertowano bezstratnie na PNG.

[Program autorów](https://github.com/thiagopx/deeprec-pr20/blob/master/docrec/strips/strips.py) wczytuje obrazy po posortowaniu nazw. Indeks jest kluczem odpowiedzi. Przed przekazaniem do algorytmu trzeba usunąć nazwy i metadane oraz przetasować kolejność. Wzorzec i indeks służą wyłącznie do oceny.

## Dodatkowe skany

- [Ranca, UnShredder](https://github.com/RazvanRanca/UnShredder/tree/6bbcc39af00c9f676f9d09d35898b58521d2e472/code/SampleDocs) udostępnia p01.png oraz p01Strips0_p.jpg i p01Strips1_p.png. Oba skany mają 5120 × 7808 pikseli i deklarowane 600 dpi. Wzorzec ma inną rozdzielczość. To materiał do testowania oddzielania papieru od tła.
- [DARPA Shredder Challenge 2011, Puzzle 1, kopia Marca Lepage’a](https://github.com/mlepage/shredder-challenge/tree/045ac1a519ecdcf320d416ed92019f2206a0716f/unshred/puzzle1) zawiera kolorowy skan 4676 × 3609 pikseli, 400 dpi. Wydzielono **219 obszarów**, z czego 6 oznaczono do kontroli ze względu na rozmiar. Część papierków się styka. Liczba obszarów nie jest liczbą potwierdzonych ścinków. Brak zweryfikowanego klucza położeń na pierwotnej stronie.
- [Saboia i Goldenstein, 2014](https://www.ic.unicamp.br/~siome/papers/Saboia-CIARP-2014.pdf) opisują 12 dokumentów po cięciu krzyżowym z rozwiązaniami. [Rekord Figshare](https://doi.org/10.6084/m9.figshare.1136126) prowadzi do PDF. Z [archiwalnej strony](https://web.archive.org/web/20170829205631/http://www.recod.ic.unicamp.br/~psaboia/CCSD.html) odzyskano nazwę CCSD_dataset.zip. Oryginalny adres zwracał HTTP 404, a kopia archiwalna ZIP nie była dostępna. Zbioru nie wliczono.

## Powtórzenie importu

Z katalogu głównego, po pobraniu archiwum i zapisaniu oryginalnego PNG jako darpa.png, wykonaj w pustym katalogu wynikowym następującą próbę.

```sh
python -m pip install -r requirements.txt
python -m unittest discover
python check_s01c.py datasets.zip wyniki --darpa darpa.png
diff docs/S01c/results.json wyniki/results.json
```

[Raport](results.json) zawiera sumy SHA-256 źródeł. Dwa przebiegi wygenerowały identyczne pliki. W strips.csv podano ścieżki w ZIP i wymiary. W regions.csv podano współrzędne na skanie liczone w pikselach od lewego górnego rogu. W katalogu regions są wycinki PNG z oryginalnymi kanałami RGB i automatyczną maską przezroczystości.

Metoda podziału dotyczy tylko tego skanu DARPA. Porównuje kanały zielony i niebieski w celu oddzielenia różowego tła, domyka małe szczeliny, usuwa drobne punkty i wypełnia otwory. Pomija etykietę oraz obszary poniżej 400 pikseli. Oznacza do kontroli obszary większe niż 40 000 pikseli, szersze niż 330 px lub wyższe niż 535 px. Wygładzanie zmienia krawędzie. Do analizy drobnych śladów trzeba wrócić do źródłowych pikseli.

## Wniosek dla hipotezy o odcisku mechanicznym

W S02 porównamy porządek losowy, dopasowanie na podstawie samego obrysu i dopasowanie na podstawie treści. Miarą będzie odsetek poprawnych skierowanych sąsiedztw na odłożonych stronach. D2 i D3 pozwalają badać obrysy. D1 wymaga niezależnego wyznaczenia konturów. Gdy numeracja pasków zaczyna się w różnych miejscach, porównujemy sąsiedztwo wewnątrz strony.

Wynik może zależeć od skanera, sposobu segmentacji i gatunku papieru. Rozpoznanie zbioru danych nie dowodzi identyfikacji egzemplarza niszczarki. Do sprawdzenia powtarzalności śladu konkretnego noża potrzeba kontrolowanych powtórzeń, położenia arkusza względem mechanizmu i porównania różnych egzemplarzy tego samego modelu. Próba S01b pozostaje osobnym zadaniem.

**Kontrola zakresu.** Cel i architektura projektu pozostają bez zmian. Zmieniła się kolejność pozyskania danych. Publiczna część repozytorium zawiera kod, wyniki zbiorcze i odsyłacze. Przed redystrybucją lub zastosowaniem komercyjnym trzeba ustalić uprawnienia dla każdego źródła.
