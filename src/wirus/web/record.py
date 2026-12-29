"""Zapis partii jako lista wpisów, którą można odtworzyć i poprawić.

Każdy wpis to jedna tura w postaci, którą da się zapisać do pliku JSON:

    {"type": "play", "move": [rodzaj, karty, cele], "drawn": [dobrane karty]}
    {"type": "hidden", "count": 2}        inny gracz odrzucił 2 zakryte karty
    {"type": "no_effect", "card": 15}     terapia, która nic nie zmieniła

Stan stołu zawsze powstaje z odtworzenia wpisów przez TableTracker. Dlatego
poprawienie starego wpisu to: podmień go i odtwórz resztę od nowa.
"""

import json

from wirus.cli.text import hand_text, move_text
from wirus.engine.cards import CARD_NAMES, NUM_CARD_TYPES
from wirus.engine.moves import DRAW, Move
from wirus.engine.tracker import TableError, TableTracker

ME = 0  # właściciel telefonu siedzi zawsze na miejscu 0


class Conflict(Exception):
    """Po poprawce starszego wpisu któryś z późniejszych już nie pasuje."""

    def __init__(self, index, reason):
        super().__init__(reason)
        self.index = index
        self.reason = reason


def move_to_json(move):
    return [move.kind, list(move.cards), [list(target) for target in move.targets]]


def move_from_json(data):
    kind, cards, targets = data
    return Move(kind, tuple(cards), tuple(tuple(target) for target in targets))


def check_card(card):
    if type(card) is not int or not 0 <= card < NUM_CARD_TYPES:
        raise TableError("Nie ma takiej karty")
    return card


def is_automatic(tracker):
    """Gracz po Rękawicy tylko dobiera karty, nie ma o co pytać."""
    player = tracker.current
    return tracker.winner is None and player != ME and tracker.hand_sizes[player] == 0


def after_event(tracker, event):
    """Nowy stan stołu po jednym wpisie. Podany stan się nie zmienia."""
    tracker = tracker.copy()
    if event["type"] == "hidden":
        if event["count"] not in (1, 2, 3):
            raise TableError("Można odrzucić od 1 do 3 kart")
        tracker.discard_hidden(event["count"])
    elif event["type"] == "no_effect":
        tracker.play_without_effect(check_card(event["card"]))
    elif event["type"] == "play":
        drawn = [check_card(card) for card in event.get("drawn", [])]
        tracker.play(move_from_json(event["move"]), drawn)
    else:
        raise TableError("Nieznany rodzaj wpisu")
    return skip_automatic(tracker)


def skip_automatic(tracker):
    while is_automatic(tracker):
        tracker.play(Move(DRAW, ()))
    return tracker


class GameRecord:
    def __init__(self, names, first, hand, started=""):
        self.names = list(names)
        self.first = first
        self.hand = list(hand)
        self.started = started  # czas rozpoczęcia, jest też nazwą pliku
        self.events = []
        self.trackers = [self._start()]  # trackers[i]: stół tuż przed wpisem i

    def _start(self):
        if not 2 <= len(self.names) <= 6 or not 0 <= self.first < len(self.names):
            raise TableError("Graczy może być od 2 do 6")
        hand = [check_card(card) for card in self.hand]
        return skip_automatic(TableTracker(len(self.names), ME, hand, self.first))

    @property
    def tracker(self):
        return self.trackers[-1]

    def add(self, event):
        self.trackers.append(after_event(self.tracker, event))
        self.events.append(event)

    def undo(self):
        if not self.events:
            raise TableError("Nie ma czego cofać")
        self.events.pop()
        self.trackers.pop()

    def replace(self, index, event, force=False):
        """Podmienia wpis i odtwarza późniejsze.

        Gdy późniejszy wpis przestaje pasować, zgłasza Conflict i niczego nie
        zmienia. force=True usuwa wtedy ten wpis i wszystkie po nim.
        """
        trackers = [*self.trackers[: index + 1], after_event(self.trackers[index], event)]
        events = [*self.events[:index], event]
        self._replay(trackers, events, self.events[index + 1 :], force)

    def change_start(self, names, first, hand, force=False):
        """Poprawia dane z początku partii, wpisy zostają."""
        fresh = GameRecord(names, first, hand, self.started)
        old = self.events
        fresh._replay(fresh.trackers, [], old, force)
        self.__dict__ = fresh.__dict__

    def _replay(self, trackers, events, rest, force):
        for event in rest:
            try:
                trackers.append(after_event(trackers[-1], event))
            except TableError as error:
                if not force:
                    raise Conflict(len(events), str(error)) from None
                break
            events.append(event)
        self.trackers, self.events = trackers, events

    def event_text(self, index):
        """(numer gracza, opis wpisu)."""
        event = self.events[index]
        player = self.trackers[index].current
        if event["type"] == "hidden":
            return player, f"odrzuca zakryte karty: {event['count']}"
        if event["type"] == "no_effect":
            return player, f"{CARD_NAMES[event['card']]}, bez efektu"
        text = move_text(move_from_json(event["move"]), self.names)
        if event.get("drawn"):
            text += f" (dobrane: {hand_text(event['drawn'])})"
        return player, text

    # --- Plik ---

    def to_json(self):
        winner = self.tracker.winner
        return {
            "names": self.names,
            "first": self.first,
            "hand": self.hand,
            "started": self.started,
            "winner": None if winner is None else self.names[winner],
            "events": self.events,
        }

    def save(self, folder):
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{self.started}.json"
        # Najpierw plik tymczasowy, żeby przerwanie nie zepsuło zapisu.
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.to_json(), ensure_ascii=False, indent=1))
        temporary.replace(path)

    @classmethod
    def load(cls, path):
        data = json.loads(path.read_text())
        record = cls(data["names"], data["first"], data["hand"], data["started"])
        for event in data["events"]:
            record.add(event)
        return record
