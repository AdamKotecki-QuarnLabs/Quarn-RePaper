# Kontrole techniczne przed treningiem i rankingami

Przy odtwarzaniu pomiarów S09 kontrola wymiarów zatrzymała obliczenia. Jedna maska wejściowa miała intensywności 0 i 255. Przed sumowaniem szerokości zamieniamy każdą maskę na binarną jak w S09. Sprawdzamy zgodność ze wszystkimi wcześniejszymi wymiarami.

Przy budowie danych pierwsza symulacja kontrolna 301 dała 188 obiektów po selekcji. Potrzeba 189, aby w każdym porównaniu pozostało 376 innych końców. Zwiększamy wszystkie pięć arkuszy kontrolnych do 3000 × 2400 px, zachowujemy ziarna i podział. Arkusze treningowe i próba odtworzenia S09 pozostają 2600 × 2100 px. Nie powtarzamy obiektów w puli. Zmiana przed uruchomieniem sieci.

Kontrola jednoznaczności zatrzymała generowanie puli kontrolnej 301. Dwa długie, pofalowane styki boczne dały 46 i 47 pionowych kontaktów przy odstępach poziomych 67,5 i 66,5 px. Dodano do klucza wymóg odległości środków poniżej 30 px w poziomie (mniej niż pół typowej szerokości). Dla 201–212 największa odległość była 6,5 px. Pierwsze uczenie skorzystało z gotowych danych 201–212, a próba obliczania rankingów zatrzymała się na braku wejścia 301. Kontrola SHA-256 po poprawce porównuje wszystkie tensory i klucze treningowe z tymi użytymi przy uczeniu. Nie zmieniano wag ani ustawień uczenia.
