# Architektura

Moduły poza `__init__.py` to plan, nie stan. Aktualizuj ten plik w tym samym commicie, w którym powstaje moduł. Odejście od planu jest w porządku, jeśli powód trafi do [decyzje.md](decyzje.md).

## Kierunek zależności

```
cli  ->  rl  ->  bots  ->  engine
```

Strzałka znaczy "może importować", także z pominięciem środkowych. Nigdy w drugą stronę.

- `engine`: tylko biblioteka standardowa. Żadnego numpy, torch, gymnasium, żadnego `print`.
- `bots`: losowy i regułowy bez bibliotek AI. Bot z modelem importuje sb3 dopiero przy użyciu.
- `rl`: tłumaczy stan gry na liczby i z powrotem. Zasad gry tu nie ma.
- `cli`: tylko wyświetlanie i wczytywanie.

## Plan plików silnika (etap 2)

| Plik | Zawartość |
|---|---|
| `cards.py` | kolory, rodzaje kart, budowa talii 68 kart |
| `state.py` | organ z leżącymi kartami, ciało, gracz, stan partii |
| `moves.py` | opis ruchu i lista legalnych ruchów |
| `game.py` | rozdanie, wykonanie ruchu, dobieranie, wygrana |

## Ustalenia, których pilnować

- Gracze to lista, bez skrótów typu "ja" i "przeciwnik", także w trybie 1 na 1.
- Legalność ruchu ustala jedno miejsce (`moves.py`). Boty, maska dla PPO i terminal korzystają z tej samej listy.
- Bot nie dostaje pełnego stanu, tylko widok gracza: ciała wszystkich, własna ręka, karty, które widział. Inaczej podglądałby ręce i talię.
- Przełącznik "organ u przeciwnika" to ustawienie partii, domyślnie wyłączone.
- Silnik musi umieć skopiować stan i podmienić nieznane karty, bo doradca (etap 8) rozgrywa z niego symulacje.
