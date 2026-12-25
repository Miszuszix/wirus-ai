# Dziennik

Najnowsze na górze. Tylko to, czego nie widać w `git log`: stan, następny krok, pomiary, wnioski.

## Teraz

- Sesja samodzielna trwa od 2:33, termin 10:00. Budzik co godzinę i blokada usypiania włączone.
- Etapy 2, 3, 4 ukończone. Etap 5 trwa. Granie w terminalu i doradca dla 2 graczy gotowe, po przeglądzie i poprawkach. Brakuje pomiarów na końcowym modelu (etapy 6 i 8 jeszcze nie odhaczone).
- Najlepszy model: `models/najlepszy.npz` = kopia `models/etap5-b/best.npz`.
- W tle: podejście 3 `etap5-c` (start 4:14, 145 minut, koniec ok. 6:40), log `runs/etap5-c/log.txt`. Zaczyna od wag `b`. Po nim limit 4 godzin treningu 1 na 1 jest wyczerpany.
- Po `c`: porównać ostatnie zapisy z `b` w dużych meczach i najlepszy skopiować do `models/najlepszy.npz`.
- W tle z niskim priorytetem: `runs/symulacje/decyzje-b.txt` (start 4:38, 110 minut), czy symulacje poprawiają decyzje sieci. Od wyniku zależy domyślny czas liczenia w doradcy i `--think`.

## Podejścia do treningu (etap 5)

| Podejście | Ustawienia | Kroki, czas | Szybka ocena (1000 partii) |
|---|---|---|---|
| 1 `etap5-a` | domyślne, sieć 256x256, 16 środowisk, ziarno 1 | 6,2 mln, 41 min | regułowy 66,1%, losowy 99,9% |
| 2 `etap5-b` | jak wyżej + `--sort-colors`, 64 środowiska w 5 procesach | 8,1 mln, 41 min | regułowy 67,6%, losowy 99,8% |
| 3 `etap5-c` | start z `b`, rundy 65 tys. kroków, paczki 4096, lr 2,5e-4 -> 2e-5, entropia 0,01 -> 0,002 | trwa | |

Duże mecze na nowych ziarnach (`wirus.cli.match`):

| Mecz | Wynik | Partie |
|---|---|---|
| `a` z regułowym | 64,2% (62,9-65,6) | 5000 |
| `b` z regułowym | 66,0% (64,7-67,3) | 5000 |
| `b` z `a` | 53,8% (52,8-54,7) | 10 000 |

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
