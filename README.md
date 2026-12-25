# wirus-ai

AI uczące się grać w grę karcianą Wirus! metodą PPO. Na razie gra 1 na 1.

- Zasady gry, ustalenia i etapy: [CLAUDE.md](CLAUDE.md)
- Notatki robocze i pomiary: [docs/](docs/README.md)

Wszystkie polecenia uruchamia się w katalogu projektu. Pierwsze uruchomienie po sklonowaniu: `uv sync`.

## Doradca przy stole

```bash
uv run python -m wirus.cli.advise
```

Podajesz liczbę graczy, swoje karty i ruchy wszystkich po kolei. Gdy przychodzi Twoja tura, dostajesz najlepszy ruch, szansę wygranej i porównanie z innymi ruchami.

Karty wpisuje się skrótami, pierwsza litera to rodzaj, druga to kolor:

| Skrót | Znaczenie |
|---|---|
| `oc` `oz` `on` `oy` `ow` | organ: czerwony, zielony, niebieski, żółty, wielokolorowy |
| `wc` `wz` `wn` `wy` `ww` | wirus, kolory jak wyżej |
| `sc` `sz` `sn` `sy` `sw` | szczepionka, kolory jak wyżej |
| `prz` `zlo` `epi` `rek` `bla` | Przeszczep, Złodziej, Epidemia, Rękawica, Błąd lekarski |
| `- 2` | inny gracz odrzucił 2 zakryte karty |

Zawsze działają też: `cofnij` (cofa ostatni ruch, można kilka razy), `stol`, `pomoc`, `q`.

Opcje: `--seconds 10` (dłuższe i dokładniejsze liczenie, domyślnie 8 sekund).

Szansa wygranej to odsetek wygranych symulacji, w których wszyscy grają jak model. Ludzie mogą grać inaczej, więc traktuj ją jako szacunek.

## Gra z botem

```bash
uv run python -m wirus.cli.play
```

Wybierasz numer ruchu z listy, `p` daje podpowiedź, `q` kończy. Opcje:

- `--think 2`: bot przed ruchem liczy symulacje przez 2 sekundy
- `--bot rules`: gra z botem regułowym
- `--seed 5`: powtarzalne rozdanie

## Podgląd partii botów

```bash
uv run python -m wirus.cli.watch models/najlepszy.npz rules --seed 1 --step
```

`--step` czeka na Enter po każdym ruchu. Bot to `random`, `rules` albo plik modelu `.npz`.

## Mecz na wiele partii

```bash
uv run python -m wirus.cli.match models/najlepszy.npz rules --games 5000
```

## Trening i wykresy

```bash
uv run python -m wirus.rl.train --name moj-model --minutes 60
```

- Modele trafiają do `models/<nazwa>/`, najlepszy w szybkich ocenach to `best.npz`.
- Wykres postępów: `runs/<nazwa>/progress.png`, dane: `progress.csv`.
- `--resume` wznawia przerwany trening o tej samej nazwie.

Domyślny model to `models/najlepszy.npz`. Katalogi `models/` i `runs/` są poza gitem, więc po sklonowaniu repo trzeba je skopiować ręcznie albo trenować od nowa.

## Testy

```bash
uv run pytest
```

Dłuższe sprawdziany silnika:

```bash
uv run python scripts/stress_engine.py 10000 2
```
