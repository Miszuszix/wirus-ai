"""Karty do gry Wirus!: kolory, rodzaje i budowa talii 68 kart.

Karta to zwykła liczba od 0 do 19, bo jest tylko 20 różnych wzorów kart.
Dwie czerwone serca to ta sama liczba dwa razy w talii. Dzięki temu silnik
jest szybki, a karty łatwo zamienić na wejście dla sieci.

    0-4    organy        (czerwony, zielony, niebieski, żółty, wielokolorowy)
    5-9    wirusy        (ta sama kolejność kolorów)
    10-14  szczepionki   (ta sama kolejność kolorów)
    15-19  terapie
"""

# Kolory
RED = 0
GREEN = 1
BLUE = 2
YELLOW = 3
WILD = 4  # wielokolorowy
NUM_COLORS = 5

# Rodzaje kart
ORGAN = 0
VIRUS = 1
VACCINE = 2
THERAPY = 3

# Terapie (gotowe numery kart)
TRANSPLANT = 15  # Przeszczep
THIEF = 16  # Złodziej organów
EPIDEMIC = 17  # Epidemia
GLOVE = 18  # Rękawica lateksowa
MEDICAL_ERROR = 19  # Błąd lekarski

NUM_CARD_TYPES = 20
DECK_SIZE = 68

# Ile sztuk każdej karty jest w talii (indeks = numer karty)
CARD_COUNTS = (
    5, 5, 5, 5, 1,  # organy
    4, 4, 4, 4, 1,  # wirusy
    4, 4, 4, 4, 4,  # szczepionki
    3, 3, 2, 1, 1,  # terapie: przeszczep, złodziej, epidemia, rękawica, błąd
)  # fmt: skip

COLOR_NAMES = ("czerwony", "zielony", "niebieski", "żółty", "wielokolorowy")
CARD_NAMES = (
    "organ czerwony (serce)",
    "organ zielony (żołądek)",
    "organ niebieski (mózg)",
    "organ żółty (kość)",
    "organ wielokolorowy",
    "wirus czerwony",
    "wirus zielony",
    "wirus niebieski",
    "wirus żółty",
    "wirus wielokolorowy",
    "szczepionka czerwona",
    "szczepionka zielona",
    "szczepionka niebieska",
    "szczepionka żółta",
    "szczepionka wielokolorowa",
    "Przeszczep",
    "Złodziej organów",
    "Epidemia",
    "Rękawica lateksowa",
    "Błąd lekarski",
)


def organ_card(color):
    return color


def virus_card(color):
    return 5 + color


def vaccine_card(color):
    return 10 + color


def kind_of(card):
    """Rodzaj karty: ORGAN, VIRUS, VACCINE albo THERAPY."""
    return card // 5


def color_of(card):
    """Kolor karty. Terapie nie mają koloru, więc nie wolno o nie pytać."""
    if card >= TRANSPLANT:
        raise ValueError("Terapia nie ma koloru")
    return card % 5


def build_deck():
    """Zwraca nową, niepotasowaną talię 68 kart."""
    deck = []
    for card, count in enumerate(CARD_COUNTS):
        for _ in range(count):
            deck.append(card)
    return deck
