# Architektura

Aktualizuj ten plik w tym samym commicie, w którym powstaje moduł. Odejście od planu jest w porządku, jeśli powód trafi do [decyzje.md](decyzje.md).

## Kierunek zależności

```
cli  ->  rl  ->  bots  ->  engine
```

Strzałka znaczy "może importować", także z pominięciem środkowych. Nigdy w drugą stronę.

- `engine`: tylko biblioteka standardowa. Żadnego numpy, torch, gymnasium, żadnego `print`.
- `bots`: losowy i regułowy bez bibliotek AI. Bot z modelem importuje sb3 dopiero przy użyciu.
- `rl`: tłumaczy stan gry na liczby i z powrotem. Zasad gry tu nie ma.
- `cli`: tylko wyświetlanie i wczytywanie.

## Pliki

| Plik | Zawartość |
|---|---|
| `engine/cards.py` | kolory, rodzaje kart, budowa talii 68 kart |
| `engine/body.py` | ciało gracza, stany organów, dopasowanie kolorów |
| `engine/moves.py` | opis ruchu i lista legalnych ruchów |
| `engine/effects.py` | co ruch robi ze stołem (bez rąk i talii) |
| `engine/game.py` | partia, widok gracza (`PlayerView`), kopia, losowanie nieznanych kart (`sample_game`), niezmienniki |
| `engine/tracker.py` | prawdziwa partia oczami jednego gracza, dla doradcy |
| `bots/simple.py` | bot losowy i regułowy |
| `bots/arena.py` | wiele partii na kilku procesach, przedział ufności, bot z nazwy |
| `rl/actions.py` | ruch <-> numery akcji, `Decision` (wybór w kilku krokach) |
| `rl/observation.py` | widok gracza -> wejście sieci |
| `rl/symmetry.py` | kolory w stałej kolejności |
| `rl/advisor.py` | ocena ruchów symulacjami, wybór polecanego ruchu |
| `rl/parallel.py` | środowiska w kilku procesach |
| `rl/env.py` | środowisko gymnasium z przeciwnikami w środku |
| `rl/train.py`, `rl/plot.py` | trening z curriculum, wykres postępów |
| `rl/league.py` | pula przeciwników w lidze: tylko bot losowy i sieci |
| `rl/model_bot.py` | sieć w numpy: bot i ocena sytuacji, eksport z sb3 |
| `cli/common.py` | pytania do użytkownika, wybór modelu według liczby graczy |
| `cli/text.py` | opis stołu i ruchów po polsku |
| `cli/play.py`, `cli/advise.py` | gra z botem, doradca przy stole |
| `cli/watch.py`, `cli/match.py` | podgląd partii, mecz na wiele partii |
| `web/record.py` | partia jako lista wpisów: odtwarzanie, cofanie, poprawianie starych, plik JSON |
| `web/advice.py` | liczenie porad w tle |
| `web/server.py`, `web/page.html` | strona doradcy: serwer z biblioteki standardowej i jeden plik strony |
| `scripts/` | długie sprawdziany: silnik na losowych partiach, niezależna kontrola zapisu, ile dają symulacje, ocena przy stołach 2-6, cała partia przez doradcę; turniej sieci, gra przeciw trzymanemu Błędowi, styl gry modeli; `train.sh` uruchamia długi trening, `league.py` całą ligę |

## Ustalenia, których pilnować

- Gracze to lista, bez skrótów typu "ja" i "przeciwnik", także w trybie 1 na 1.
- Legalność ruchu ustala jedno miejsce (`engine/moves.py`). Boty, maska dla PPO i terminal korzystają z tej samej listy.
- Bot nie dostaje pełnego stanu, tylko widok gracza: ciała wszystkich, własna ręka, karty, które widział. Inaczej podglądałby ręce i talię.
- Przełącznik "organ u przeciwnika" to ustawienie partii, domyślnie wyłączone.
- Silnik musi umieć skopiować stan i podmienić nieznane karty, bo doradca (etap 8) rozgrywa z niego symulacje.
