# Dziennik

Najnowsze na górze. Tylko to, czego nie widać w `git log`: stan, następny krok, pomiary, wnioski.

## Teraz

- **Etap 7 w toku** (start na sygnał Adriana 2026-12-25 ok. 13:45). Limit etapu: 4 podejścia, 10 godzin treningu.
- Gotowe: losowa liczba graczy w środowisku, `train.py --big-tables`, `scripts/evaluate_tables.py`, `scripts/check_advisor.py`, `play --players N`.
- W tle: `etap7-a` (podejście 1), start 15:20, 150 minut, limit 165. Log: `runs/etap7-a/log.txt`.
- Następny krok: wybrać najlepszy z ostatnich zapisów (`scripts/evaluate_tables.py`), porównać 1 na 1 z `najlepszy.npz`, potem doradca dla 3-6 osób.
- Najlepszy model 1 na 1: `models/najlepszy.npz` = `models/etap5-c/step0024903680.npz`. Tylko on jest w gicie.

## Etap 7

Punkt wyjścia, model 1 na 1 przy większym stole (2000 partii na wynik):

| Graczy | Z losowymi | Z regułowymi | Równa gra |
|---|---|---|---|
| 3 | 96,0% | 33,4% | 33,3% |
| 4 | 93,7% | 28,4% | 25,0% |
| 5 | 90,1% | 20,2% | 20,0% |
| 6 | 86,9% | 13,2% | 16,7% |

- Silnik: po 3000 losowych partii dla 3, 4, 5 i 6 graczy z kontrolą niezmienników, zero błędów.
- Model 1 na 1 atakuje prawie tylko gracza na miejscu 1 (757 z 794 ataków przy 6 osobach), bo innych miejsc nigdy nie widział.
- Samo skopiowanie wag na miejsca 2-5, bez uczenia, pogarsza grę (4 osoby, regułowi: 27,4% -> 11,7%, 3000 partii). Gry 1 na 1 nie zmienia.
- Próba 2 x 6 minut (po 0,5 mln kroków, stoły 2-6, ocena 2500 partii z regułowymi): start z kopiowaniem wag jest wyraźnie gorszy, więc usunięty z kodu.

| Start | 2 | 3 | 4 | 5 | 6 graczy |
|---|---|---|---|---|---|
| zwykły | 71,0% | 36,1% | 31,9% | 23,8% | 18,5% |
| z kopiowaniem | 70,8% | 29,6% | 13,5% | 9,3% | 8,7% |

- Pierwsza próba treningu wisiała 75 minut i nie dała wyniku: w jej trakcie zmieniłem nazwę funkcji w `arena.py`, procesy oceny padły, a `multiprocessing.Pool` czekał bez końca. Teraz pada z błędem, a długie treningi startują przez `scripts/train.sh` (kopia kodu, limit czasu).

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
