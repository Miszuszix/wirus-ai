# Raport, stan na 2026-12-30

Silnik, boty, modele, granie w terminalu i doradca (terminal i strona) działają dla 2-6 graczy. Poniżej jest opis etapów 0-8, a etapy 9-12 podsumowuje dopisek na końcu.

## Co możesz uruchomić

| Co | Polecenie |
|---|---|
| Doradca przy stole, 2-6 osób | `uv run python -m wirus.cli.advise` |
| Gra z botem | `uv run python -m wirus.cli.play` |
| Gra z pięcioma botami | `uv run python -m wirus.cli.play --players 6` |
| Podgląd partii botów | `uv run python -m wirus.cli.watch models/najlepszy.npz rules --step` |
| Mecz na wiele partii | `uv run python -m wirus.cli.match models/najlepszy.npz rules --games 5000` |
| Wykresy postępów | pliki `runs/etap5-c/progress.png` (1 na 1) i `runs/etap7-a/progress.png` (3-6 osób) |

Skróty kart i opcje są w [README.md](../README.md).

## Wyniki przy 3-6 osobach

Jeden model przeciw reszcie stołu, po 10 000 partii. Błąd to najwyżej ok. 1 punkt procentowy.

| Graczy | Równa gra | Reszta: boty regułowe | Reszta: boty losowe | Reszta: stary model 1 na 1 |
|---|---|---|---|---|
| 3 | 33,3% | 46,0% | 99,1% | 44,1% |
| 4 | 25,0% | 38,4% | 98,3% | 38,9% |
| 5 | 20,0% | 32,6% | 97,7% | 38,8% |
| 6 | 16,7% | 28,4% | 96,3% | 36,1% |

- W 6 osób z botami regułowymi model wygrywa więc ok. 1,7 raza częściej, niż wynikałoby z równej gry.
- Trening trwał 2,5 godziny (22 mln kroków), wystarczyło jedno podejście z czterech dozwolonych.
- **Są dwa modele.** Po nauce większych stołów gra 1 na 1 lekko osłabła (48,9% ze starym modelem), więc dla 2 graczy został poprzedni. Programy wybierają same.
- **Słaby punkt:** przy 6 osobach 85% ataków trafia w gracza siedzącego tuż za modelem, często także wtedy, gdy bliżej wygranej jest ktoś inny. Sprawdziłem, ile to kosztuje: ok. 2 punkty procentowe z botami regułowymi. Przy stole z ludźmi zwracaj sam uwagę na kogoś, kto ma już 3 zdrowe organy.

## Wyniki końcowego modelu, 1 na 1

| Przeciwnik | Wygrane | 95% przedział | Partie |
|---|---|---|---|
| bot losowy | 99,9% | 99,8-100,0% | 10 000 |
| bot regułowy | 71,1% | 70,2-72,0% | 10 000 |
| poprzedni najlepszy model (`b`) | 55,3% | 54,0-56,7% | 5000 |

Bot regułowy sam wygrywa z losowym w 99,5% partii, więc nie jest łatwym przeciwnikiem. Z człowiekiem doradca rozegrał na razie jedną partię i ją przegrał. To za mało, żeby ocenić jego siłę, ale pokazało słaby punkt: czeka na zamianę ciał i nie ma planu B, gdy przeciwnik trzyma Błąd lekarski. Szczegóły są w [dzienniku](dziennik.md).

Trening 1 na 1 trwał razem ok. 3 godziny 50 minut w trzech podejściach (39 mln kroków). W ostatnich 2 godzinach postęp był już mały.

## Jak gra model 1 na 1

Porównanie z uwagami o strategii z CLAUDE.md (3000 partii modelu z samym sobą):

- **Uodparnianie:** wykorzystuje tylko 4% okazji do uodpornienia własnego organu. Instrukcja radzi odwrotnie. Bot regułowy robi to w 45%.
- **Cierpliwość:** prawie połowa ruchów to odrzucanie, najczęściej całej ręki. Organ kładzie tylko w 35% sytuacji, w których może.
- **Szczepienie cudzych organów** (Twój pomysł pod Złodzieja): ok. 1% ruchów, czyli rzadko.
- Zaczynający wygrywa w ok. 53% partii.

To opis jego stylu, nie dowód, że tak gra się najlepiej z ludźmi.

## O czym pamiętać przy doradcy

- **Szansa wygranej to szacunek.** Zakłada, że obie strony dalej grają jak model.
- **Niektóre rady wyglądają dziwnie,** np. wyrzucenie całej ręki razem z organem przy pustym ciele. Sprawdziłem taką sytuację: wyrzucenie i położenie organu dały po 49% (ok. 1500 partii na ruch). Gdy doradca pisze, że symulacje nie rozróżniają ruchów, możesz spokojnie wybrać ten, który wolisz.
- **Symulacje poprawiają samą sieć tylko trochę:** o ok. 0,25 punktu procentowego na decyzję (±0,21), przy 8000 symulacji. Na rozgrzanym laptopie w domyślne 8 sekund mieści się ich ok. 7000, na początku partii mniej.
- **Im więcej osób, tym mniej dokładne liczby.** Przy 6 graczach w 8 sekund mieści się ok. 5400 symulacji. Szansa wygranej ma zwykle niepewność ok. ±3 punkty, a przy bardzo wielu możliwych ruchach nawet ±9. Różnica 2-3 punktów między ruchami nic wtedy nie znaczy.
- Partia zapisuje się po każdej turze, do przerwanej wraca się przez `--resume`.
- **Przy 6 osobach symulacje pomagają bardziej:** ok. 0,8 punktu procentowego na decyzję (±0,7, 134 sytuacje).

## Jak to sprawdzałem

- Silnik: 10 000 losowych partii bez błędu po ostatniej zmianie, osobny przegląd porównał ruchy z drugą, niezależną wersją zasad na 150 000 sytuacji, a zapis 480 partii sprawdził osobny skrypt.
- Doradca: całe zapisane partie wpisane przez terminal, z pomyłkami i cofaniem, zgadzały się z silnikiem przed każdym ruchem.
- Większe stoły: po 3000 losowych partii dla 3, 4, 5 i 6 graczy z kontrolą zasad oraz cała partia 6-osobowa wpisana do doradcy (128 tur, 9 cofnięć), zgodna z silnikiem. Najdłuższa zmierzona odpowiedź to 9,1 s.
- Testy: 183, wszystkie przechodzą.
- Przeglądy kodu 1 na 1 znalazły 9 prawdziwych błędów. Wszystkie są naprawione, większość ma też swoje testy.

## Decyzje, które zapadły bez Ciebie

Pełny opis i sposób zmiany jest w [decyzje.md](decyzje.md):

- **D2:** co liczy się jako terapia bez efektu, np. zamiana dwóch identycznych organów.
- **D3:** nagroda tylko za wygraną i przegraną, bez punktów za organy.
- **D4:** kolejność przeciwników i ustawienia treningu.
- **D5:** gdy symulacje nie widzą różnicy między ruchami, doradca słucha sieci, o ile ta któryś z nich naprawdę poleca (poprawione 2026-12-28).
- **D6:** osobny model dla 2 graczy i osobny dla 3-6.

## Czego nie ma

- Porządnego sprawdzenia z ludźmi. Poza jedną partią wszystkie wyniki pochodzą z gry z botami.
- Kopii pozostałych modeli poza laptopem. W repo są tylko dwa używane: `najlepszy.npz` i `najlepszy-3-6.npz`.
- Osobnego, świeżego przeglądu kodu z etapu 7. Przejrzałem zmiany sam.

## Co sprawdź sam

1. Zagraj kilka partii z botem i zobacz, czy ruchy wyglądają zgodnie z zasadami, w które gracie.
2. Obejrzyj podgląd jednej partii (`watch --step`).
3. Spróbuj wpisać do doradcy prawdziwą partię. Czy skróty kart są wygodne przy stole?
4. Zerknij na D2 i na "Pytania otwarte" w CLAUDE.md (pusta talia i pusty stos).

## Dopisek 2026-12-30: etapy 9-12

- **Etap 9 (nowy model 1 na 1):** remis z obecnym (50,6%), z botem regułowym trochę słabszy. Obecny zostaje.
- **Etap 10 (strategie bota):** opis w `docs/strategie.md`.
- **Etap 11 (doradca jako strona):** działa na laptopie, na prawdziwym telefonie niesprawdzony.
- **Etap 12 (nowy model na 3-6 osób):** cel nieosiągnięty, remis przy 5-6 osobach i słabszy przy 3-4. Obecny zostaje. Nowy miał ok. połowę jego nauki.
- Szczegóły i liczby są w `docs/dziennik.md`.
