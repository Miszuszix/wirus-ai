# 🦠 wirus-ai

**Sztuczna inteligencja, która sama nauczyła się grać w karciankę Wirus! i podpowiada ruchy przy prawdziwym stole.**

Nikt nie powiedział jej, jak się wygrywa. Dostała zasady i nagrodę za wygraną partię, a resztę odkryła, grając miliony tur. Wszystko policzył zwykły laptop, bez karty graficznej.

| | |
|---|---|
| 🎲 z botem grającym losowo | **99,9%** wygranych |
| 🤖 z botem, któremu człowiek napisał reguły | **71%** wygranych (równa gra to 50%) |
| 👥 liczba graczy | od 2 do 6 |
| 🧠 nauka | 33 mln decyzji 1 na 1, potem 22 mln przy większych stołach |

## Co potrafi

- **Doradza przy stole.** Klikasz w telefonie, co się dzieje w grze, a po ok. 10 sekundach widzisz najlepszy ruch ze swoich kart i szansę wygranej.
- **Gra z Tobą** w terminalu, także przy stole z kilkoma botami.
- **Pokazuje partie botów** ruch po ruchu.

<p align="center"><img src="docs/img/doradca.jpg" alt="Strona doradcy na telefonie: Ala ma trzy zdrowe organy, a doradca poleca Błąd lekarski z szansą wygranej 95%" width="300"></p>

Na obrazku Ala ma już trzy zdrowe organy i brakuje jej jednego do wygranej, a Ty nie masz nic. Doradca poleca Błąd lekarski, czyli zamianę całych ciał, i daje na wygraną 95%. Doradca wie tylko to, co widzisz przy stole: cudzych kart nie zna, więc losuje je i rozgrywa wiele wersji dalszej gry.

## Jak szło mu uczenie

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/nauka-dark.png">
  <img src="docs/img/nauka-light.png" alt="Wykres: wygrane z botem losowym od początku blisko 100%, z botem regułowym rosną z 41% do ok. 72%" width="760">
</picture>

Losowego przeciwnika ogrywał po kilku minutach. Z botem regułowym na początku przegrywał, a po ok. 2 milionach decyzji zaczął wygrywać. Potem postęp był coraz wolniejszy: w tej grze dużo zależy od szczęścia w kartach.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/stoly-dark.png">
  <img src="docs/img/stoly-light.png" alt="Wykres: przy 2, 3, 4, 5 i 6 graczach bot wygrywa 71,1%, 46,0%, 38,4%, 32,6% i 28,4%, a równa gra to 50%, 33%, 25%, 20% i 17%" width="760">
</picture>

Im więcej osób, tym rzadziej wygrywa ktokolwiek konkretny, dlatego bota porównujemy z pomarańczową kreską. Każdy słupek to 10 000 partii.

## Jakie strategie odkrył sam

To najciekawsza część projektu. Bot nie buduje ciała jak najszybciej. Woli przerzucać karty, czekać na mocną terapię i **zabrać przeciwnikowi gotowe ciało**.

- **Poluje na Błąd lekarski.** Trzyma tę kartę średnio 6 tur i czeka, aż przeciwnik zbuduje za niego organy.
- **Szczepi organy przeciwnika.** Wygląda jak pomyłka, ale w 98% przypadków ma wtedy na ręce Błąd lekarski i za chwilę zabierze te organy razem ze szczepionkami.
- **Nie słucha instrukcji gry.** Ona radzi jak najszybciej uodparniać organy. Bot prawie tego nie robi, a zmuszony do tego wygrywa trochę rzadziej.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/zwyczaje-dark.png">
  <img src="docs/img/zwyczaje-light.png" alt="Wykres: bez Błędu lekarskiego bot wygrywa 26,7% partii, zmuszony do kładzenia organów 40,6%, pozostałe zakazy dają od 46,7% do 49,1%" width="760">
</picture>

Trzy sieci uczone osobno od zera doszły do tych samych zwyczajów. Wszystkie sześć, z liczbami i przykładowymi partiami, opisuje [docs/strategie.md](docs/strategie.md).

## Jak to działa

1. **Silnik gry** zna wszystkie zasady i wie, które ruchy są dozwolone. Pilnuje go ponad 200 testów.
2. **Sieć neuronowa** widzi to samo co gracz przy stole i wybiera jeden z dozwolonych ruchów.
3. **Uczenie ze wzmocnieniem** (metoda PPO): po wygranej sieć trochę częściej gra tak jak w tej partii, po przegranej trochę rzadziej. Najpierw grała z botem losowym, potem z regułowym, a na końcu z własnymi starszymi wersjami.
4. **Doradca** łączy sieć z symulacjami: sprawdza każdy sensowny ruch w wielu wylosowanych wersjach dalszej gry i liczy wygrane.

Python 3.13, PyTorch, Stable-Baselines3 (`MaskablePPO`), Gymnasium, NumPy. Strona doradcy to jeden plik HTML i serwer z biblioteki standardowej.

## Na jakim etapie jest projekt

| | Etap |
|---|---|
| ✅ | silnik gry i boty do porównań |
| ✅ | model 1 na 1 i model na 3-6 osób |
| ✅ | doradca w terminalu i jako strona na telefon |
| ✅ | opis strategii odkrytych przez bota |
| ⚖️ | druga wersja modelu 1 na 1, uczona wyłącznie na grze z innymi sieciami: wyszedł remis z obecną |
| ⚖️ | druga wersja modelu na 3-6 osób, uczona tak samo: remis przy 5-6 osobach, słabsza przy 3-4, więc zostaje obecna |
| 🔜 | sprawdzian na ludziach |
| 💡 | pomysł: sieć, która pamięta, co kto robił w poprzednich turach |

**Czego jeszcze nie wiemy:** jak bot radzi sobie z ludźmi. Zapisana jest dopiero jedna taka partia i bot ją przegrał, bo przeciwnik przejrzał jego plan i do końca trzymał Błąd lekarski na ręce.

## Wypróbuj

Potrzebny jest [uv](https://docs.astral.sh/uv/), a Pythona pobierze on sam. Wytrenowane modele są w repo, więc nie trzeba niczego uczyć.

```bash
git clone https://github.com/Miszuszix/wirus-ai.git
cd wirus-ai
uv sync
uv run python -m wirus.cli.play
```

Doradca jako strona w przeglądarce:

```bash
uv run python -m wirus.web.server
```

## Instrukcja obsługi

Wszystkie polecenia uruchamia się w katalogu projektu.

### Doradca przy stole: strona (laptop i telefon)

```bash
uv run python -m wirus.web.server
```

Program wypisze dwa adresy: na laptop i na telefon. Laptop musi być włączony, bo to on liczy. Kod w adresie jest zawsze ten sam, więc stronę można dodać w telefonie do zakładek.

**Telefon:** musi być w tej samej sieci Wi-Fi. Zapora laptopa domyślnie blokuje takie połączenia, więc raz trzeba ją otworzyć dla tego programu (`wlo1` to karta Wi-Fi, na innym komputerze może nazywać się inaczej):

```bash
sudo ufw allow in on wlo1 to any port 8000 proto tcp
```

Gdy Wi-Fi nie pozwala urządzeniom się widzieć (np. sieć dla gości), połącz laptopa z hotspotem telefonu i uruchom program od nowa.

- **Ruch innego gracza:** kliknij kartę, a potem podświetlony cel na stole. Odrzucenie to jedno kliknięcie w liczbę kart.
- **Twój ruch:** kliknij na liście to, co zagrałeś, potem dobrane karty.
- **Pomyłka:** "Cofnij ostatni" albo "Popraw starszy wpis". Po poprawce późniejsze ruchy przeliczają się same.
- Każda partia zapisuje się w `runs/partie/`, a niedokończoną można wznowić.

Opcje: `--seconds 10` (dłuższe liczenie), `--only-laptop` (bez dostępu z telefonu), `--port 8001`.

### Doradca w terminalu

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

### Gra z botem

```bash
uv run python -m wirus.cli.play
```

Wybierasz numer ruchu z listy, `p` daje podpowiedź, `q` kończy. Opcje:

- `--players 6`: Ty i pięć botów (od 2 do 6 graczy)
- `--think 2`: bot przed ruchem liczy symulacje przez 2 sekundy
- `--bot rules`: gra z botem regułowym
- `--seed 5`: powtarzalne rozdanie

### Podgląd partii botów

```bash
uv run python -m wirus.cli.watch models/najlepszy.npz rules --seed 1 --step
uv run python -m wirus.cli.watch models/najlepszy-3-6.npz rules rules rules --seed 1 --step
```

`--step` czeka na Enter po każdym ruchu. Bot to `random`, `rules` albo plik modelu `.npz`.

### Mecz na wiele partii

```bash
uv run python -m wirus.cli.match models/najlepszy.npz rules --games 5000
```

Ocena przy wszystkich stołach 2-6 osób naraz:

```bash
uv run python scripts/evaluate_tables.py models/najlepszy-3-6.npz --against rules --games 5000
```

### Trening i wykresy

```bash
uv run python -m wirus.rl.train --name moj-model --minutes 60
```

- Modele trafiają do `models/<nazwa>/`, najlepszy w szybkich ocenach to `best.npz`.
- Wykres postępów: `runs/<nazwa>/progress.png`, dane: `progress.csv`.
- `--resume` wznawia przerwany trening o tej samej nazwie.

- `--big-tables` razem z `--start-from <nazwa>` uczy model 1 na 1 gry przy stołach 3-6 osób.
- Długi trening uruchamiaj przez `scripts/train.sh <nazwa> <limit_minut> [opcje]`: działa na kopii kodu, więc zmiany w `src/` go nie zepsują.

Modele w repo są dwa i programy same wybierają właściwy: `models/najlepszy.npz` dla 2 graczy, `models/najlepszy-3-6.npz` dla 3-6. Po sklonowaniu od razu działają. Pozostałe modele i katalog `runs/` są poza gitem.

### Testy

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

## Więcej

- [CLAUDE.md](CLAUDE.md): zasady gry, ustalenia i plan
- [docs/](docs/README.md): notatki robocze, decyzje i wszystkie pomiary
- Wykresy z tej strony rysuje `scripts/readme_charts.py`

To nieoficjalny projekt hobbystyczny, niezwiązany z wydawcami gry Wirus! (Tranjis Games, Muduko).
