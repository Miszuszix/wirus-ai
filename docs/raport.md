# Raport z sesji 2026-12-25 (2:33 - 6:50)

Gra 1 na 1 jest gotowa: silnik, boty, wytrenowany model, granie w terminalu i doradca. Gry dla 3-6 graczy (etap 7) nie zaczynałem, tak jak ustaliliśmy na tę sesję.

## Co możesz uruchomić

| Co | Polecenie |
|---|---|
| Doradca przy stole | `uv run python -m wirus.cli.advise` |
| Gra z botem | `uv run python -m wirus.cli.play` |
| Podgląd partii botów | `uv run python -m wirus.cli.watch models/najlepszy.npz rules --step` |
| Mecz na wiele partii | `uv run python -m wirus.cli.match models/najlepszy.npz rules --games 5000` |
| Wykres postępów | plik `runs/etap5-c/progress.png` |

Skróty kart i opcje są w [README.md](../README.md).

## Wyniki końcowego modelu, 1 na 1

| Przeciwnik | Wygrane | 95% przedział | Partie |
|---|---|---|---|
| bot losowy | 99,9% | 99,8-100,0% | 10 000 |
| bot regułowy | 71,1% | 70,2-72,0% | 10 000 |
| poprzedni najlepszy model (`b`) | 55,3% | 54,0-56,7% | 5000 |

Bot regułowy sam wygrywa z losowym w 99,5% partii, więc nie jest łatwym przeciwnikiem. **Z człowiekiem model jeszcze nie grał**, więc nie wiadomo, jak wypadnie z Tobą.

Trening trwał razem ok. 3 godziny 50 minut w trzech podejściach (39 mln kroków). W ostatnich 2 godzinach postęp był już mały.

## Jak gra model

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
- Przy 3-6 graczach doradca da się uruchomić, ale model się tego nie uczył. Program o tym ostrzega.
- Partia zapisuje się po każdej turze, do przerwanej wraca się przez `--resume`.

## Jak to sprawdzałem

- Silnik: 10 000 losowych partii bez błędu po ostatniej zmianie, osobny przegląd porównał ruchy z drugą, niezależną wersją zasad na 150 000 sytuacji, a zapis 480 partii sprawdził osobny skrypt.
- Doradca: całe zapisane partie wpisane przez terminal, z pomyłkami i cofaniem, zgadzały się z silnikiem przed każdym ruchem.
- Testy: 178, wszystkie przechodzą.
- Przeglądy kodu znalazły 9 prawdziwych błędów. Wszystkie są naprawione, większość ma też swoje testy.

## Decyzje, które zapadły bez Ciebie

Pełny opis i sposób zmiany jest w [decyzje.md](decyzje.md):

- **D2:** co liczy się jako terapia bez efektu, np. zamiana dwóch identycznych organów.
- **D3:** nagroda tylko za wygraną i przegraną, bez punktów za organy.
- **D4:** kolejność przeciwników i ustawienia treningu.
- **D5:** gdy symulacje nie widzą różnicy między ruchami, doradca słucha sieci.

## Czego nie ma

- Gry i dobrego doradcy dla 3-6 graczy (etap 7 i druga część etapu 8). To następny krok.
- Kopii modelu poza laptopem: `models/` jest poza gitem. Najważniejszy plik to `models/najlepszy.npz`.
- Niczego nie wypchnąłem na GitHuba, wszystko jest w lokalnych commitach.

## Co sprawdź sam

1. Zagraj kilka partii z botem i zobacz, czy ruchy wyglądają zgodnie z zasadami, w które gracie.
2. Obejrzyj podgląd jednej partii (`watch --step`).
3. Spróbuj wpisać do doradcy prawdziwą partię. Czy skróty kart są wygodne przy stole?
4. Zerknij na D2 i na "Pytania otwarte" w CLAUDE.md (pusta talia i pusty stos).
