# wirus-ai

AI uczące się grać w grę karcianą Wirus! metodą PPO. Działa dla 2-6 graczy.

- Zasady gry, ustalenia i etapy: [CLAUDE.md](CLAUDE.md)
- Notatki robocze i pomiary: [docs/](docs/README.md)

Wszystkie polecenia uruchamia się w katalogu projektu. Pierwsze uruchomienie po sklonowaniu: `uv sync`.

## Doradca przy stole: strona (laptop i telefon)

```bash
uv run python -m wirus.web.server
```

Program wypisze dwa adresy: na laptop i na telefon. Laptop musi być włączony, bo to on liczy. Kod w adresie jest zawsze ten sam, więc stronę można dodać w telefonie do zakładek.

**Telefon:** musi być w tej samej sieci Wi-Fi. Zapora laptopa domyślnie blokuje takie połączenia, więc raz trzeba ją otworzyć dla tego programu (`wlo1` to karta Wi-Fi):

```bash
sudo ufw allow in on wlo1 to any port 8000 proto tcp
```

Gdy Wi-Fi nie pozwala urządzeniom się widzieć (np. sieć dla gości), połącz laptopa z hotspotem telefonu i uruchom program od nowa.

- **Ruch innego gracza:** kliknij kartę, a potem podświetlony cel na stole. Odrzucenie to jedno kliknięcie w liczbę kart.
- **Twój ruch:** kliknij na liście to, co zagrałeś, potem dobrane karty.
- **Pomyłka:** "Cofnij ostatni" albo "Popraw starszy wpis". Po poprawce późniejsze ruchy przeliczają się same.
- Każda partia zapisuje się w `runs/partie/`, a niedokończoną można wznowić.

Opcje: `--seconds 10` (dłuższe liczenie), `--only-laptop` (bez dostępu z telefonu), `--port 8001`.

## Doradca w terminalu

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

- `--players 6`: Ty i pięć botów (od 2 do 6 graczy)
- `--think 2`: bot przed ruchem liczy symulacje przez 2 sekundy
- `--bot rules`: gra z botem regułowym
- `--seed 5`: powtarzalne rozdanie

## Podgląd partii botów

```bash
uv run python -m wirus.cli.watch models/najlepszy.npz rules --seed 1 --step
uv run python -m wirus.cli.watch models/najlepszy-3-6.npz rules rules rules --seed 1 --step
```

`--step` czeka na Enter po każdym ruchu. Bot to `random`, `rules` albo plik modelu `.npz`.

## Mecz na wiele partii

```bash
uv run python -m wirus.cli.match models/najlepszy.npz rules --games 5000
```

Ocena przy wszystkich stołach 2-6 osób naraz:

```bash
uv run python scripts/evaluate_tables.py models/najlepszy-3-6.npz --against rules --games 5000
```

## Trening i wykresy

```bash
uv run python -m wirus.rl.train --name moj-model --minutes 60
```

- Modele trafiają do `models/<nazwa>/`, najlepszy w szybkich ocenach to `best.npz`.
- Wykres postępów: `runs/<nazwa>/progress.png`, dane: `progress.csv`.
- `--resume` wznawia przerwany trening o tej samej nazwie.

- `--big-tables` razem z `--start-from <nazwa>` uczy model 1 na 1 gry przy stołach 3-6 osób.
- Długi trening uruchamiaj przez `scripts/train.sh <nazwa> <limit_minut> [opcje]`: działa na kopii kodu, więc zmiany w `src/` go nie zepsują.

Modele w repo są dwa i programy same wybierają właściwy: `models/najlepszy.npz` dla 2 graczy, `models/najlepszy-3-6.npz` dla 3-6. Po sklonowaniu od razu działają. Pozostałe modele i katalog `runs/` są poza gitem.

## Testy

```bash
uv run pytest
```

Dłuższe sprawdziany silnika:

```bash
uv run python scripts/stress_engine.py 10000 2
```

Cała 6-osobowa partia wpisana do prawdziwego doradcy i porównana z silnikiem:

```bash
uv run python scripts/check_advisor.py 6
```
