# Dziennik

Najnowsze na górze. Tylko to, czego nie widać w `git log`: stan, następny krok, pomiary, wnioski.

## Teraz

- Sesja samodzielna trwa od 2:33, termin 10:00. Budzik co godzinę i blokada usypiania włączone.
- Etapy 2, 3 i 4 zrobione (etap 2 czeka na wynik przeglądu kodu). Trwa etap 5.
- W tle: trening `etap5-a` (start 2:47, 40 minut), log w `runs/etap5-a/log.txt`. Wznowienie: `uv run python -m wirus.rl.train --name etap5-a --minutes 30 --resume`.
- Równolegle: granie w terminalu (etap 6) i doradca (etap 8).

## 2026-12-25

- Środowisko sprawdzone na laptopie Adriana: Python 3.13.13, torch 2.16.0+cpu, `.venv` ok. 1 GB.
- Próbny `MaskablePPO` (2048 kroków, zabawkowe środowisko) trwał 45 s razem z importami. To nie jest miara szybkości treningu Wirusa.
- Dodany `build-system` (uv_build), żeby `import wirus` działał bez kombinowania ze ścieżkami.
- Usunięty przykładowy `main.py` od uv (jest w pierwszym commicie).

- Laptop w chwili sprawdzania: bateria 17% bez ładowarki, ok. 1,7 GB wolnego RAM-u, PyCharm zajmował 1,9 GB.
- Zamknięcie klapy usypia laptopa na baterii, a z ładowarką nie. Aplikacja blokuje usypianie z bezczynności.
- Konto Pro bez dodatkowego użycia: po wyczerpaniu limitu 5-godzinnego praca staje do odnowienia.

## Pomiary

| Data | Co | Wynik |
|---|---|---|
| 12-25 | etap 2: losowe partie 1 na 1 z kontrolą niezmienników po każdym ruchu | 10 000 bez błędu, 21 s na 4 procesach, średnio 115 tur |
| 12-25 | to samo dla 3 i 6 graczy | po 1000 bez błędu |
| 12-25 | losowe partie bez kontroli, 1 proces | ok. 500/s |
| 12-25 | etap 3: regułowy z losowym | 99,6% (95%: 99,4-99,7), 5000 partii |
| 12-25 | etap 3: zapis podglądu sprawdzony niezależnym skryptem | 260 partii, 16 862 ruchy, zero niezgodności |
| 12-25 | etap 4: szybkość treningu, 16 środowisk, 4 wątki | ok. 3000 kroków/s, ok. 15 kroków na partię |
| 12-25 | próba `proba1`, 1 minuta, 180 tys. kroków | 99,4% z losowym, 39,7% z regułowym (1000 partii) |
