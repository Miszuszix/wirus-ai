"""Doradca: cała partia wpisana przez terminal musi zgadzać się z silnikiem."""

import copy
import pickle
import random

import pytest
from helpers import B, G, R, vac, vir

from wirus.cli import advise
from wirus.cli.advise import CODE_OF_CARD, Session, parse_cards
from wirus.engine.cards import EPIDEMIC, GLOVE, MEDICAL_ERROR, THIEF, organ_card
from wirus.engine.game import Game
from wirus.engine.moves import DISCARD, Move
from wirus.engine.tracker import TableError, TableTracker
from wirus.rl.advisor import MoveStats

ME = 0


def snapshot(view):
    return copy.deepcopy(
        (
            view.bodies, view.hand, view.hand_sizes, view.deck_size, view.discard_size,
            view.known_discards, view.public_discards,
        )
    )  # fmt: skip


def record_game(num_players, seed):
    """Losowa partia: ruchy, karty dobrane przeze mnie i mój widok przed każdą turą."""
    rng = random.Random(seed)
    game = Game(num_players, rng)
    start = (sorted(game.hands[ME]), game.current)
    turns = []
    while game.winner is None:
        move = rng.choice(game.legal_moves())
        before = snapshot(game.view(ME))
        left = list(game.hands[ME])
        mine = game.current == ME
        game.play(move)
        drawn = []
        if mine and game.winner is None:
            for card in move.cards:
                left.remove(card)
            drawn = list(game.hands[ME])
            for card in left:
                drawn.remove(card)
        turns.append((before, move, drawn))
    return start, turns, snapshot(game.view(ME)), game.winner


class Typist:
    """Udaje Adriana: czyta pytania i wpisuje zapisaną partię.

    Czasem wpisuje bzdurę albo cofa ruch i wpisuje go jeszcze raz.
    """

    def __init__(self, turns, final, seed):
        self.turns = turns
        self.final = final
        self.rng = random.Random(seed)
        self.session = None
        self.undone = 0
        self.checked = 0

    def answer(self, question=""):
        number = len(self.session.history)
        if question.startswith("Enter kończy"):
            assert snapshot(self.session.tracker.view()) == self.final
            return ""
        before, move, drawn = self.turns[number]
        if question.startswith("  Numer"):
            return str(self.index_of_goal + 1)
        if question.startswith("Dobrane"):
            return " ".join(CODE_OF_CARD[card] for card in drawn)

        # Pierwsze pytanie w turze: stan doradcy musi zgadzać się z silnikiem.
        assert snapshot(self.session.tracker.view()) == before
        self.checked += 1
        chance = self.rng.random()
        if chance < 0.05:
            return self.rng.choice(["bzdura", "", "- 7", "999", "oc oc"]) or "x"
        if chance < 0.12 and number > 0:
            self.undone += 1
            return "cofnij"
        if question.startswith("Co zagrałeś"):
            moves = self.session.tracker.view().legal_moves()
            return str(moves.index(move) + 1)
        assert question.startswith("Co zrobił")
        if move.kind == DISCARD:
            return f"- {len(move.cards)}"
        return CODE_OF_CARD[move.cards[0]]


class CheckedSession(Session):
    """Session, która mówi Typistowi, który numer z listy celów jest właściwy."""

    typist = None

    def ask_option(self, title, labels):
        move = self.typist.turns[len(self.history)][1]
        if labels[0].startswith("zmieniła"):
            self.typist.index_of_goal = 0  # zapisane ruchy zawsze coś zmieniają
            return super().ask_option(title, labels)
        right = self.target_labels(move)
        self.typist.index_of_goal = [label in right for label in labels].index(True)
        return super().ask_option(title, labels)


def no_simulations(view):
    return [MoveStats(move, games=1) for move in view.legal_moves()]


@pytest.mark.parametrize("num_players, seed", [(2, 1), (2, 2), (2, 3), (2, 4), (3, 5), (6, 6)])
def test_recorded_game_matches_engine(monkeypatch, capsys, num_players, seed):
    (hand, first), turns, final, winner = record_game(num_players, seed)
    typist = Typist(turns, final, seed)
    monkeypatch.setattr("builtins.input", typist.answer)
    names = ["Ty"] + [f"Gracz {i}" for i in range(2, num_players + 1)]
    session = CheckedSession(no_simulations, names, TableTracker(num_players, ME, hand, first))
    session.typist = typist
    typist.session = session
    session.run()
    assert session.tracker.winner == winner
    assert len(session.history) == len(turns)
    assert typist.undone > 0
    assert typist.checked > len(turns) * 0.8
    assert f"wygrywa: {names[winner]}" in capsys.readouterr().out


def test_undo_goes_past_automatic_turn(monkeypatch):
    # Ja: Rękawica. Przeciwnik tylko dobiera (samo się zapisuje). Potem "cofnij"
    # musi wrócić do mojej Rękawicy, a nie do automatycznej tury.
    tracker = TableTracker(2, ME, [GLOVE, vir(R), vir(G)], first_player=ME)
    session = Session(no_simulations, ["Ty", "Ola"], tracker)
    glove = [m.kind for m in tracker.view().legal_moves()].index("glove") + 1
    answers = iter([str(glove), "oc", "cofnij", "q"])
    monkeypatch.setattr("builtins.input", lambda _question="": next(answers))
    with pytest.raises(advise.Quit):
        session.run()
    assert session.history == []
    assert GLOVE in session.tracker.hand


def test_parse_cards():
    assert parse_cards("oc, wz prz") == [organ_card(R), vir(G), 15]
    assert parse_cards("sż złó") is None
    assert parse_cards("oż sy ww zło") == [3, 13, 9, THIEF]
    assert parse_cards("rękawica") is None
    assert parse_cards("") == []


# --- Tracker odrzuca niemożliwe dane i niczego wtedy nie zmienia ---


def test_impossible_cards():
    with pytest.raises(TableError):
        TableTracker(2, ME, [GLOVE, GLOVE, vir(R)], ME)  # Rękawica jest jedna
    with pytest.raises(TableError):
        TableTracker(2, ME, [GLOVE], ME)


def test_opponent_cannot_play_card_i_hold():
    tracker = TableTracker(2, ME, [GLOVE, vir(R), vir(G)], first_player=1)
    before = snapshot(tracker.view())
    with pytest.raises(TableError):
        tracker.play(tracker.plays_with_card(GLOVE)[0])
    assert snapshot(tracker.view()) == before and tracker.current == 1


def test_wrong_drawn_cards_change_nothing():
    tracker = TableTracker(2, ME, [GLOVE, vir(R), vir(G)], first_player=ME)
    move = Move(DISCARD, (vir(R),))
    before = snapshot(tracker.view())
    for drawn in ([], [vir(B), vir(B)], [GLOVE]):
        with pytest.raises(TableError):
            tracker.play(move, drawn)
        assert snapshot(tracker.view()) == before
    tracker.play(move, [vac(B)])
    assert tracker.hand == sorted([GLOVE, vir(G), vac(B)])


def test_therapy_without_effect():
    tracker = TableTracker(2, ME, [GLOVE, vir(R), vir(G)], first_player=1)
    assert tracker.plays_with_card(EPIDEMIC) == []
    tracker.play_without_effect(EPIDEMIC)
    assert tracker.view().known_discards[EPIDEMIC] == 1
    assert tracker.current == ME


# --- Błędy znalezione w przeglądzie doradcy ---


def run_session(monkeypatch, tracker, names, answers):
    """Uruchamia rozmowę z gotowymi odpowiedziami, na końcu wpisuje q."""
    session = Session(no_simulations, names, tracker)
    iterator = iter([*answers, "q"])
    monkeypatch.setattr("builtins.input", lambda _question="": next(iterator))
    with pytest.raises(advise.Quit):
        session.run()
    return session


def test_therapy_that_swapped_identical_things(monkeypatch):
    # Ola gra Błąd lekarski z Janem: oba ciała puste. Moje ciało ma zostać moje.
    tracker = TableTracker(3, ME, [GLOVE, vir(R), vir(G)], first_player=1)
    tracker.bodies[ME][B] = ()
    tracker.hand_sizes = [3, 3, 3]
    session = run_session(monkeypatch, tracker, ["Ty", "Ola", "Jan"], ["bla", "2"])
    assert session.tracker.bodies[ME][B] == ()
    assert session.tracker.known_discards[MEDICAL_ERROR] == 1
    assert session.tracker.current == 2


def test_transplant_of_identical_organs(monkeypatch):
    tracker = TableTracker(2, ME, [GLOVE, vir(R), vir(G)], first_player=1)
    tracker.bodies[0][R] = tracker.bodies[1][R] = ()
    tracker.bodies[0][G] = (vir(G),)
    tracker.bodies[1][G] = ()
    before = copy.deepcopy(tracker.bodies)
    session = run_session(monkeypatch, tracker, ["Ty", "Ola"], ["prz", "2"])
    assert session.tracker.bodies == before
    assert session.tracker.current == ME


def test_undo_in_the_middle_of_turn_keeps_previous_turn(monkeypatch):
    # Mój organ zapisany. Ola: "wc" i "cofnij" przy wyborze celu. Mój ruch zostaje.
    tracker = TableTracker(2, ME, [organ_card(R), vir(B), vir(G)], first_player=ME)
    tracker.bodies[1][R] = ()
    session = run_session(monkeypatch, tracker, ["Ty", "Ola"], ["1", "sn", "wc", "cofnij", "- 1"])
    assert session.tracker.bodies[ME][R] == ()
    assert len(session.history) == 2
    assert session.tracker.discard_size == 1


def test_undo_at_drawn_cards_keeps_previous_turn(monkeypatch):
    tracker = TableTracker(2, ME, [organ_card(R), vir(B), vir(G)], first_player=1)
    session = run_session(monkeypatch, tracker, ["Ty", "Ola"], ["on", "2", "cofnij", "1"])
    assert len(session.history) == 1
    assert session.tracker.bodies[1][B] == ()


def test_typo_on_final_screen_does_not_end(monkeypatch):
    tracker = TableTracker(2, ME, [organ_card(R), vir(B), vir(G)], first_player=1)
    tracker.bodies[1][:3] = [(), (), ()]
    answers = ["oy", "cofnjj", "cofnij", "- 1"]
    session = run_session(monkeypatch, tracker, ["Ty", "Ola"], answers)
    assert session.tracker.winner is None
    assert session.tracker.current == ME


def test_ctrl_c_during_simulations_keeps_the_game(monkeypatch):
    tracker = TableTracker(2, ME, [organ_card(R), vir(B), vir(G)], first_player=1)
    session = Session(no_simulations, ["Ty", "Ola"], tracker)
    calls = []

    def interrupted_once(view):
        calls.append(1)
        if len(calls) == 1:
            raise KeyboardInterrupt
        return no_simulations(view)

    session.evaluate = interrupted_once
    answers = iter(["on", "", "q"])
    monkeypatch.setattr("builtins.input", lambda _question="": next(answers))
    with pytest.raises(advise.Quit):
        session.run()
    assert len(calls) == 2
    assert len(session.history) == 1


def test_game_is_saved_after_each_turn(monkeypatch, tmp_path):
    tracker = TableTracker(2, ME, [organ_card(R), vir(B), vir(G)], first_player=1)
    path = tmp_path / "partia.pkl"
    session = Session(no_simulations, ["Ty", "Ola"], tracker, path)
    answers = iter(["on", "q"])
    monkeypatch.setattr("builtins.input", lambda _question="": next(answers))
    with pytest.raises(advise.Quit):
        session.run()
    names, saved, history = pickle.loads(path.read_bytes())
    assert names == ["Ty", "Ola"] and saved.bodies[1][B] == () and len(history) == 1
