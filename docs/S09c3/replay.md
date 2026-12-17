# Odtworzenie S09c.3

Dane pochodzą z publicznego [projektu umowy, załącznik nr 6](https://www.gov.pl/attachment/bffc8c83-6e37-4259-b000-fe76ee63b879). Numer sprawy 01/2024. SHA-256 w plates.json. W repozytorium pozostają klucze, odpowiedzi i skrypty. Do testów wzięto strony 1–10 z 11, zachowując oryginalny układ tekstu. PDF rasteryzowano na 300 dpi z użyciem PyMuPDF 1.26.6. Biblioteki jak w [S09c.2](../S09c2/replay.md), dodatkowo PyMuPDF. Czcionka etykiet Inter Bold jak w S09c.1.

W katalogu roboczym z kopią kodu i niezmienionymi odpowiedziami można odtworzyć oceny bez zewnętrznych zasobów.

```sh
sha256sum -c docs/S09c3/locked.sha256
python eval_s09c3.py
python -m unittest test_s09c3
```

Aby odtworzyć plansze E i F w kopii repozytorium, użyć podanego PDF. Katalog puzzle_c, jeśli istnieje, pochodzi z pierwszej próby S09c.2. Pełne porównanie obrazów zakłada te same wersje bibliotek i czcionek. Przy zmianie renderera należy osobno opisać nowy test.

```sh
mkdir -p tmp
curl -fLsS https://www.gov.pl/attachment/bffc8c83-6e37-4259-b000-fe76ee63b879 -o tmp/umowa.pdf
python trial_s09c3.py tmp/umowa.pdf tmp/trial_e
python choices_s09c3.py tmp/umowa.pdf tmp/trial_f
sha256sum -c docs/S09c3/locked.sha256
python eval_s09c3.py
# Opcjonalnie po dodaniu do tmp także katalogu puzzle_c z S09c.2
python eval_s09c3.py tmp
```

Do nowych prób przekazać oddzielnym agentom wyłącznie odpowiedni prompt i właściwy katalog PNG, podstawiając lokalną ścieżkę. Odpowiedzi w tekstach zapisano z rozmów agentów. Żaden wynik nie jest gwarancją powtarzalności inferencji. Dane z literami A–E i znakami +/− w comparison.csv oznaczają najlepszy wybór oraz decyzję o jego przyjęciu. W kolumnie truth minus oznacza brak właściwej odpowiedzi. Wyniki łączone są pomocnicze. Kolumna both wymaga wspólnej akceptacji identycznego kandydata. Przy odmowie pozostawia technicznie literę Astry. Kolumny z końcówką _pixel akceptują propozycję danego modelu tylko przy zgodności z minimum różnicy jasności, przy odmowie zostawiają literę modelu. Dla kombinacji należy interpretować decyzje, bez wnioskowania z wymuszonej litery przy odmowie.

Audyt oryginałów i powtórzenie raportu po przygotowaniu plansz E, F oraz katalogu wynikowego są dostępne osobno.

```sh
python audit_s09c3.py tmp/umowa.pdf tmp/trial_f
mkdir -p tmp/output
python report_s09c3.py tmp/umowa.pdf tmp tmp/output
```

Pomocniczą kontrolę na poziomych stykach bez modeli uruchamia polecenie `python slots_s09c3.py tmp/umowa.pdf`.
