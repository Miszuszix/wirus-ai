"""Sprawdza zapis partii z podglądu ruch po ruchu, niezależnie od silnika.

Czyta tekst wypisany przez wirus.cli.watch i dla każdego ruchu sam liczy, jak
powinien wyglądać stół. Zasady są tu zapisane drugi raz, na napisach, i nie
importują niczego z silnika. Dzięki temu błąd w silniku nie ukryje się sam.

Użycie:
  uv run python -m wirus.cli.watch rules random --games 20 > runs/tmp/log.txt
  uv run python scripts/check_watch_log.py runs/tmp/log.txt
"""

import collections
import copy
import re
import sys

COLORS = ["czerwony", "zielony", "niebieski", "żółty", "wielokolorowy"]
VACCINE_COLOR = dict(
    zip(["czerwona", "zielona", "niebieska", "żółta", "wielokolorowa"], COLORS)
)
WILD = "wielokolorowy"


def parse_body(text):
    """Zamienia opis ciała na słownik kolor -> (stan, kolor leżącej karty)."""
    body = {}
    for color, state in re.findall(r"(\w+) \[([^\]]+)\]", text):
        if state == "sterylny":
            body[color] = ("sterylny", None)
        elif state == "UODPORNIONY":
            body[color] = ("uodporniony", None)
        elif state.startswith("ZARAŻONY: wirus "):
            body[color] = ("zarażony", state.split()[-1])
        elif state.startswith("zaszczepiony: szczepionka "):
            body[color] = ("zaszczepiony", VACCINE_COLOR[state.split()[-1]])
        else:
            raise ValueError(state)
    assert body or "(puste ciało)" in text
    healthy = sum(1 for state, _ in body.values() if state != "zarażony")
    if body:
        assert f"zdrowe {healthy}/4" in text, text
    return body


def matches(card, organ):
    return card == organ or card == WILD or organ == WILD


def place(body, organ, card, is_virus):
    """Kładzie wirusa lub szczepionkę, pilnując tabeli z zasad."""
    state, lying = body[organ]
    own, other = ("zarażony", "zaszczepiony") if is_virus else ("zaszczepiony", "zarażony")
    assert state != "uodporniony", "ruch na uodporniony organ"
    if state == other:
        # Znoszenie: pasuje do organu albo leżąca karta jest wielokolorowa.
        assert matches(card, organ) or lying == WILD, "zły kolor przy znoszeniu"
        body[organ] = ("sterylny", None)
        return
    assert matches(card, organ), "zły kolor"
    if state == "sterylny":
        body[organ] = (own, card)
    elif is_virus:
        del body[organ]  # drugi wirus niszczy organ
    else:
        body[organ] = ("uodporniony", None)


def max_epidemic(own, others):
    """Największa liczba wirusów do przeniesienia (naiwne sprawdzenie wszystkiego)."""
    viruses = [lying for state, lying in own.values() if state == "zarażony"]
    goals = [c for body in others for c, (state, _) in body.items() if state == "sterylny"]

    def best(index, free):
        if index == len(viruses):
            return 0
        result = best(index + 1, free)
        for i, goal in enumerate(free):
            if matches(viruses[index], goal):
                result = max(result, 1 + best(index + 1, free[:i] + free[i + 1 :]))
        return result

    return best(0, goals)


def expected_table(table, player, hand, text):
    """Stół po ruchu opisanym w text, policzony od nowa z zasad."""
    table = copy.deepcopy(table)
    mine = table[player]
    if text.startswith("odrzuca: "):
        cards = text[len("odrzuca: ") :].split(", ")
        assert 1 <= len(cards) <= 3
        assert not collections.Counter(cards) - collections.Counter(hand)
        return table, "odrzucenie"
    if text.startswith("ma pustą rękę"):
        assert hand == []
        return table, "dobranie"
    if text.startswith("Rękawica"):
        assert "Rękawica lateksowa" in hand
        return table, "Rękawica"
    if text.startswith("Błąd lekarski"):
        assert "Błąd lekarski" in hand
        other = text.split("ciał z: ")[1]
        table[player], table[other] = table[other], table[player]
        return table, "Błąd lekarski"
    if text.startswith("Złodziej"):
        assert "Złodziej organów" in hand
        color, other = re.match(r"Złodziej: kradnie organ (\w+) u: (.+)$", text).groups()
        assert other != player and color not in mine
        assert table[other][color][0] != "uodporniony"
        mine[color] = table[other].pop(color)
        return table, "Złodziej"
    if text.startswith("Przeszczep"):
        assert "Przeszczep" in hand
        first, second = text[len("Przeszczep: ") :].split(" <-> ")
        color1, name1 = re.match(r"organ (\w+) u: (.+)$", first).groups()
        color2, name2 = re.match(r"organ (\w+) u: (.+)$", second).groups()
        assert name1 != name2
        organ1, organ2 = table[name1].pop(color1), table[name2].pop(color2)
        assert "uodporniony" not in (organ1[0], organ2[0])
        assert color2 not in table[name1] and color1 not in table[name2]
        table[name1][color2], table[name2][color1] = organ2, organ1
        return table, "Przeszczep"
    if text.startswith("Epidemia"):
        assert "Epidemia" in hand
        steps = text[len("Epidemia: ") :].split("; ")
        others = [body for name, body in table.items() if name != player]
        assert len(steps) == max_epidemic(mine, others), "Epidemia nie przenosi maksimum"
        for item in steps:
            pattern = r"wirus z własnego organu (\w+) -> organ (\w+) u: (.+)$"
            own, goal, other = re.match(pattern, item).groups()
            state, virus = mine[own]
            assert state == "zarażony" and other != player
            assert table[other][goal][0] == "sterylny" and matches(virus, goal)
            table[other][goal] = ("zarażony", virus)
            mine[own] = ("sterylny", None)
        return table, "Epidemia"
    if text.startswith("kładzie organ"):
        card, target = text[len("kładzie ") :].split(" u: ")
        color = card.split()[1]
        assert card in hand and target == player and color not in mine
        mine[color] = ("sterylny", None)
        return table, "organ"
    pattern = r"((?:wirus|szczepionka) \w+) na organ (\w+) u: (.+)$"
    card, organ, name = re.match(pattern, text).groups()
    assert card in hand
    is_virus = card.startswith("wirus")
    word = card.split()[1]
    place(table[name], organ, word if is_virus else VACCINE_COLOR[word], is_virus)
    return table, "wirus" if is_virus else "szczepionka"


def check_game(text, counts):
    """Sprawdza jedną partię. Zwraca liczbę ruchów."""
    blocks = re.split(r"\nTura \d+.*\n|\nKoniec partii:\n", text)[1:]
    expected = None
    order = None
    last_player = None
    for number, block in enumerate(blocks):
        lines = block.strip().split("\n")
        table = {}
        for line in lines:
            row = re.match(r"\s*(Gracz \d \([^)]*\)): (.*)$", line)
            if row:
                table[row.group(1)] = parse_body(row.group(2))
        order = order or list(table)
        if expected is None:
            assert all(body == {} for body in table.values()), "na starcie stół jest pusty"
        else:
            assert table == expected, f"ruch {number}: jest {table}, ma być {expected}"
        healthy = {n: sum(s != "zarażony" for s, _ in b.values()) for n, b in table.items()}
        winners = [name for name, count in healthy.items() if count >= 4]
        if number == len(blocks) - 1:
            assert lines[-1] == "Wygrywa " + winners[0] and len(winners) == 1
            return len(blocks) - 1
        assert winners == [], "partia trwa, choć ktoś już wygrał"
        player, hand = re.search(r"  (Gracz \d \([^)]*\)) ma: (.*)", block).groups()
        if last_player is not None:
            assert order.index(player) == (order.index(last_player) + 1) % len(order)
        last_player = player
        hand = [] if hand == "(pusta ręka)" else hand.split(", ")
        assert len(hand) in (0, 3)
        move = re.search(r">> (.*)", block).group(1)
        expected, kind = expected_table(table, player, hand, move)
        counts[kind] += 1


def main():
    with open(sys.argv[1], encoding="utf-8") as file:
        games = re.split(r"\n===== Partia .*=====\n", file.read())[1:]
    counts = collections.Counter()
    moves = sum(check_game(game, counts) for game in games)
    print(f"{len(games)} partii, {moves} ruchów, wszystkie zgodne z zasadami")
    print(", ".join(f"{kind}: {count}" for kind, count in counts.most_common()))


if __name__ == "__main__":
    main()
