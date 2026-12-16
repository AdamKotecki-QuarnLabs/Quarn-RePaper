# Decyzja po 10 mieszankach D3, przed pomiarem na pozostałych 15 i D2

Wybór główny to w1. Zachowujemy wszystkie grupy S08 i dodajemy kandydatów według znormalizowanej zgodności nadruku z pojedynczej linii skrajnych pikseli po obu stronach. W 10 próbach rozwojowych w1 dało 1558/6292 poprawnych połączeń bez błędów wobec 1154 w S08. Najlepszy szerszy wariant bezbłędny w12 dał 1475. W24 uzyskało 1571, ale też 7 błędów. W1 sprawdzamy bez zmian również na D2.

Osobna analiza dodatkowa po wyniku rozwojowym. Sprawdzamy, czy po zamrożeniu w1 szersze pasy uzupełniają braki. Wariant dodaje styki wskazane równocześnie przez pasy do 4 i do 12 pikseli (kolejność w4) z powtórną kontrolą cykli. Nie zmieniamy wyboru głównego. Raportujemy też próbę bez usuwania ścinków jako kontrolę ryzyka błędów.
