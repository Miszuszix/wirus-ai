# Dziennik

Najnowsze na górze. Tylko to, czego nie widać w `git log`: stan, następny krok, pomiary, wnioski.

## Teraz

- Sesja samodzielna zakończona 2026-12-25 ok. 6:50, wcześniej niż termin. Cel (gra 1 na 1 i doradca dla 2 graczy) osiągnięty, limit 4 godzin treningu na sesję wykorzystany. Raport: [raport.md](raport.md).
- Najlepszy model: `models/najlepszy.npz` = `models/etap5-c/step0024903680.npz`. `najlepszy.npz` jest w gicie, reszta modeli tylko na laptopie.
- Zadania w tle: brak.
- Następny krok, po sygnale Adriana: etap 7. Przemyśleć najpierw: `train.py` i `ParallelWirusEnv` mają na stałe 2 graczy (`num_players` w `WirusEnv` już jest), `opponents_for` i `play_match` w ocenie też trzeba rozszerzyć na większe stoły. Wejście i wyjście sieci mają już miejsca na 6 osób, więc można zacząć od wag modelu 1 na 1.
- Do przemyślenia: model bywa zbyt pewny siebie (entropia 0,16) i lubi wyrzucać całą rękę. Symulacje nie pokazują, żeby to szkodziło, ale zakładają, że dalej gra ten sam model.

## Podejścia do treningu (etap 5)

| Podejście | Ustawienia | Kroki, czas | Szybka ocena (1000 partii) |
|---|---|---|---|
| 1 `etap5-a` | domyślne, sieć 256x256, 16 środowisk, ziarno 1 | 6,2 mln, 41 min | regułowy 66,1%, losowy 99,9% |
| 2 `etap5-b` | jak wyżej + `--sort-colors`, 64 środowiska w 5 procesach | 8,1 mln, 41 min | regułowy 67,6%, losowy 99,8% |
| 3 `etap5-c` | start z `b`, rundy 65 tys. kroków, paczki 4096, lr 2,5e-4 -> 2e-5, entropia 0,01 -> 0,002 | 24,9 mln, 148 min | regułowy 72,2%, losowy 100%, `b` 53,6% (2000 partii) |

Duże mecze na nowych ziarnach (`wirus.cli.match`):

| Mecz | Wynik | Partie |
|---|---|---|
| `a` z regułowym | 64,2% (62,9-65,6) | 5000 |
| `b` z regułowym | 66,0% (64,7-67,3) | 5000 |
| `b` z `a` | 53,8% (52,8-54,7) | 10 000 |
| `c` (ostatni zapis) z regułowym | **71,1%** (70,2-72,0) | 10 000 |
| `c` z losowym | **99,9%** (99,8-100,0) | 10 000 |
| `c` z `b` | **55,3%** (54,0-56,7) | 5000 |

`c` wybrany z 5 ostatnich zapisów meczami po 10 000 partii, a wyniki w tabeli są z innych ziaren.

Symulacje względem samej sieci (`scripts/measure_decisions.py`, model `b`, 160 sytuacji), zysk na decyzję w pkt proc.:

| Metoda | Zysk | Inny ruch niż sieć |
|---|---|---|
| 1500 symulacji, najwyższy wynik | -0,15 (±0,36) | 62% |
| 1500 symulacji + zdanie sieci | +0,04 (±0,16) | 6% |
| 8000 symulacji, najwyższy wynik | +0,32 (±0,32) | 55% |
| 8000 symulacji + zdanie sieci | +0,25 (±0,21) | 12% |

Szybkość doradcy na rozgrzanym laptopie (84°C): ok. 880 symulacji/s na 6 procesach.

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
