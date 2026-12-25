# Zasady pracy z repo

## Polecenia

```bash
uv run pytest                 # wszystkie testy
uv run pytest -k epidemia     # wybrane testy
uv run python -m wirus.cli.X  # uruchomienie modułu (gdy powstanie)
uv add PAKIET                 # nowa zależność, najpierw zapytać Adriana
```

## Commity

- Po każdej małej, działającej zmianie w kodzie robię commit sam, bez pytania. **Bez pusha.**
- Przed commitem: `uv run pytest` przechodzi i `git status` nie pokazuje niczego obcego.
- Jeden commit to jedna rzecz. Opis po polsku, konkretny: "Silnik: zagrywanie wirusów", nie "poprawki".
- Jeśli w katalogu są niezapisane zmiany Adriana, dodaję tylko swoje pliki po nazwie, bez `git add -A`.
- Cofanie: `git revert`, nie przepisywanie historii. `reset --hard` i podobne tylko za zgodą Adriana.

## Styl

- Nazwy po angielsku, komentarze po polsku. Prosty Python, Adrian czyta kod i zna podstawy.
- Zwykłe pętle i jawne warunki zamiast sprytnych skrótów.
- Komentarz tłumaczy, dlaczego (najlepiej z odwołaniem do zasady gry), a nie co robi linia.
- Losowość tylko przez przekazany `random.Random(seed)`, nigdy globalny `random`.

## Pułapki środowiska

- `python` w terminalu to systemowy 3.15 z mise. Zawsze `uv run` albo `.venv/bin/python`.
- 7 GiB RAM: mało równoległych środowisk, uważać na wielkość bufora przy treningu.
- Import torch i sb3 trwa. Testy silnika nie mogą ich importować.
- `models/` i `runs/` są poza gitem, więc po świeżym klonie ich nie ma. Kod ma je tworzyć sam.
