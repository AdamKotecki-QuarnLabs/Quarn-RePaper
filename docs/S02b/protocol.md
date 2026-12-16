# Plan pomiaru S02b • 16 grudnia 2026

**Pytanie.** Czy na drugim arkuszu obrys cięcia w odpowiadającym miejscu lepiej pasuje do pierwszego niż obrys odległy? H2 dotyczy powtarzalności między arkuszami. S02 badał dwie strony tego samego cięcia. Dane nie podają numerów noży, przesunięcia arkusza ani numeru seryjnego.

## Próby

- Oddzielnie D2 (próba techniczna) i D3 (próba główna). W każdej grupie sortujemy identyfikatory dokumentów, losujemy permutację NumPy default_rng(20261216) i łączymy kolejne dwa dokumenty. Każda strona występuje w jednej parze. Bez dopasowywania par według wyników. Ocenę uśredniamy po obu kierunkach w parze, a następnie po parach z równą wagą.
- Tylko maski z archiwum sprawdzonego w S01c. Wykorzystujemy odtworzoną kolejność źródłową do testowania położeń. Nie jest to ślepa rekonstrukcja. Cięcie i leży między paskami i oraz i+1. Dla pary arkuszy bierzemy wspólny zakres numerów cięć od lewej i pomijamy po cztery na obu krańcach. Każda próba przesunięcia korzysta z tych samych numerów po stronie A.
- Zgodność to maksymalna znormalizowana korelacja profili przy przesunięciu pionowym do 160 pikseli, jak w S02. Używamy profilu prawego brzegu paska i na A i lewego brzegu paska j+1 na B. Obie części obrysu obrabiamy niezależnie. Długość ograniczamy do wspólnego minimum w parze. Oddzielamy górną i dolną część przerwą co najmniej 160 pikseli.
- Na górze wybieramy jeden wspólny dla strony offset d od −3 do +3 pasków, maksymalizując średnią zgodność i z i+d. Na dole oceniamy wyłącznie ten wybór. W razie remisu pierwszeństwo ma mniejsza wartość bezwzględna, potem ujemna. Nie korygujemy wyniku po obejrzeniu dolnej części.

## Kryterium główne

Dla każdego i liczymy, jak często kandydat j=i+d wygrywa z innymi przesuniętymi kandydatami k+d odległymi od niego o co najmniej cztery pozycje i o tej samej parzystości. Ograniczenie parzystości kontroluje proste naprzemienne wzory. Dla każdego dopuszczalnego porównania uwzględniamy także zamianę i z k. Wygrana daje 1, remis 0,5. W kierunku A→B uśredniamy po wszystkich dopuszczalnych porównaniach. Brak przewagi odpowiada 50%.

Warunkiem uznania przewagi w D3 jest dolna granica dwustronnego 95% przedziału powyżej 50% przy 20 000 losowań całych par ze zwracaniem. To test położenia w tym zbiorze. Dodatkowo podamy średni wynik korelacji właściwego i odległego dopasowania, przewagę w porównaniu z odległością dwóch pozycji i udział pierwszych miejsc wśród wszystkich kandydatów o tej samej parzystości.

## Kontrole i granice

- **Dodatnia** • porównujemy z faktyczną drugą stroną cięcia na A i odległymi cięciami na A.
- **Bez korekty** • przyjmujemy d=0 między stronami.
- **Zniszczona zgodność pozycji** • dla ustalonego d tasujemy położenia kandydatów B w obrębie parzystości, 200 powtórzeń. Nie zmieniamy profili.
- **Ta sama strona krawędzi** • powtarzamy porównanie prawego brzegu z prawym, wybierając przesunięcie na górze dla tego wariantu.
- **Kontrola lokalności** • dwie pozycje od oczekiwanego miejsca. Rozróżnienie pozycji sąsiednich w tej samej klasie parzystości wzmacnia interpretację o konkretnym nożu.

Nie przypisujemy położenia konkretnej tarczy. Podobieństwo może też wynikać z podawania papieru, skanowania lub przygotowania masek. Brak przewagi nie wyklucza śladów zależnych od fazy obrotu, większych przesunięć i sygnału poniżej rozdzielczości skanu.
