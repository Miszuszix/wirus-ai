# Zasady pracy z repo

## Polecenia

```bash
uv run pytest                 # wszystkie testy
uv run pytest -k epidemia     # wybrane testy
uv run python -m wirus.cli.X  # uruchomienie modułu (gdy powstanie)
```

## Commity

- Po każdej małej, działającej zmianie w kodzie robię commit sam, bez pytania. **Push na `main` tylko na koniec etapu.**
- Przed commitem: `uv run pytest` przechodzi i `git status` nie pokazuje niczego obcego.
- Jeden commit to jedna rzecz. Opis po polsku, konkretny: "Silnik: zagrywanie wirusów", nie "poprawki".
- Jeśli w katalogu są niezapisane zmiany Adriana, dodaję tylko swoje pliki po nazwie, bez `git add -A`.
- Cofanie: `git revert`, nie przepisywanie historii. Szczegóły w [tryb-samodzielny.md](tryb-samodzielny.md).
- Po ukończonym etapie lokalny tag `etap-<n>`.

## Styl

- Nazwy po angielsku, komentarze po polsku. Prosty Python, Adrian czyta kod i zna podstawy.
- Zwykłe pętle i jawne warunki zamiast sprytnych skrótów.
- Komentarz tłumaczy, dlaczego (najlepiej z odwołaniem do zasady gry), a nie co robi linia.
- Losowość tylko przez przekazany `random.Random(seed)`, nigdy globalny `random`.

## Gdzie wolno pisać

- Tylko w katalogu projektu. Pliki tymczasowe do `runs/tmp/` (poza gitem), nie do `/tmp` ani katalogu domowego.
- Nowych zależności nie dodaję (patrz D1 w [decyzje.md](decyzje.md)).

## Testy

- Zwykły `uv run pytest` ma trwać kilka sekund, żeby dało się go puszczać przed każdym commitem.
- Długie sprawdziany (tysiące partii) to osobne skrypty, dzielone na równoległe części. Obowiązkowe na końcu etapu i po zmianie w silniku.
- Każdy znaleziony błąd dostaje test, zanim zostanie naprawiony.

## Pułapki środowiska

- Polecenie, które czeka na klawiaturę, wisi w nieskończoność. Programy z `input()` testuj z podanym wejściem i `timeout`.

- `python` w terminalu to systemowy 3.15 z mise. Zawsze `uv run` albo `.venv/bin/python`.
- 7 GiB RAM: mało równoległych środowisk, uważać na wielkość bufora przy treningu.
- Import torch i sb3 trwa. Testy silnika nie mogą ich importować.
- `models/` (oprócz `najlepszy.npz` i `najlepszy-3-6.npz`) i `runs/` są poza gitem, więc po świeżym klonie ich nie ma. Kod ma je tworzyć sam.
