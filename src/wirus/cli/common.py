"""Wspólne drobiazgi programów w terminalu: pytania do użytkownika i model."""

from pathlib import Path

# Kopie najlepszych modeli (skąd się wzięły: docs/dziennik.md). Są dwa, bo model
# uczony na większych stołach gra 1 na 1 trochę słabiej.
MODEL_FOR_TWO = "models/najlepszy.npz"
MODEL_FOR_MANY = "models/najlepszy-3-6.npz"

QUIT_WORDS = ("q", "koniec")


class Quit(Exception):
    """Użytkownik chce skończyć."""


def ask(question):
    """Zadaje pytanie. Wpisanie q (albo Ctrl+C, Ctrl+D) kończy program."""
    try:
        answer = input(question).strip().lower()
    except (EOFError, KeyboardInterrupt):
        raise Quit from None
    if answer in QUIT_WORDS:
        raise Quit
    return answer


def ask_number(question, low, high, extra=()):
    """Pyta do skutku o liczbę od low do high. extra: inne dozwolone odpowiedzi."""
    while True:
        answer = ask(question)
        if answer in extra:
            return answer
        if answer.isascii() and answer.isdigit() and low <= int(answer) <= high:
            return int(answer)
        print(f"  Nie rozumiem. Wpisz liczbę od {low} do {high} (q kończy).")


def default_model(num_players):
    """Najlepszy model dla danej liczby graczy."""
    return MODEL_FOR_TWO if num_players == 2 else MODEL_FOR_MANY


def require_model(path):
    """Sprawdza, czy plik modelu istnieje, i mówi po ludzku, gdy go nie ma."""
    if not Path(path).is_file():
        raise SystemExit(
            f"Nie ma pliku modelu: {path}\n"
            "Modele są poza gitem. Wytrenuj własny (patrz README.md) albo wskaż plik: --model"
        )
    return str(path)
