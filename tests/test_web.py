"""Strona doradcy: cała partia wpisana kliknięciami musi zgadzać się z silnikiem."""

import json
import random
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest
from test_advise import ME, record_game, snapshot

from wirus.engine.cards import organ_card, vaccine_card, virus_card
from wirus.engine.moves import DISCARD, DRAW, PLAY_EPIDEMIC, PLAY_TRANSPLANT, Move
from wirus.engine.tracker import TableError
from wirus.rl.advisor import MoveStats
from wirus.web.record import Conflict, GameRecord, move_from_json, move_to_json
from wirus.web.server import App, make_handler


def fake_evaluate(view):
    return [MoveStats(move, games=100, wins=50) for move in view.legal_moves()]


def names_for(count):
    return ["Ty"] + [f"Gracz {i}" for i in range(2, count + 1)]


class Clicker:
    """Robi to, co człowiek na stronie, i liczy kliknięcia. Zna tylko stan strony."""

    def __init__(self, app):
        self.app = app

    def send(self, name, **data):
        return self.app.command(name, {"turn": self.app.turn, **data})

    def other_move(self, move):
        """Ruch innego gracza. Zwraca (wpis, liczba kliknięć)."""
        if move.kind == DISCARD:
            return {"type": "hidden", "count": len(move.cards)}, 1
        options = self.app.state()["cards"][move.cards[0]]
        clicks = 1
        left = options["moves"]
        wanted = next(o for o in left if o["move"] == move_to_json(move))
        step = 0
        while len(left) > 1:
            goal = wanted["steps"][step]
            if move.kind == PLAY_TRANSPLANT:  # dwa organy, w dowolnej kolejności
                left = [o for o in left if goal in o["steps"]]
            else:
                left = [o for o in left if o["steps"][step] == goal]
            clicks += 1
            step += 1
        assert left == [wanted]
        return {"type": "play", "move": wanted["move"]}, clicks


@pytest.mark.parametrize("players,seed", [(2, 1), (3, 2), (4, 3), (6, 4), (6, 5)])
def test_whole_game_by_clicks(tmp_path, players, seed):
    (hand, first), turns, final, winner = record_game(players, seed)
    app = App(fake_evaluate, tmp_path)
    clicker = Clicker(app)
    rng = random.Random(seed)
    clicker.send("new", names=names_for(players), first=first, hand=hand)
    for number, (before, move, drawn) in enumerate(turns):
        player = (first + number) % players
        if move.kind == DRAW and player != ME:
            continue  # cudza tura po Rękawicy zapisała się sama
        assert snapshot(app.record.tracker.view()) == before
        assert app.state()["current"] == player
        if player == ME:
            rows = app.state()["mine"]["moves"]
            row = next(r for r in rows if r["move"] == move_to_json(move))
            assert row["draw"] == len(drawn)
            event = {"type": "play", "move": row["move"], "drawn": drawn}
        else:
            event, clicks = clicker.other_move(move)
            if move.kind != PLAY_EPIDEMIC:
                assert clicks <= 3
        clicker.send("event", event=event)
        if rng.random() < 0.2:  # pomyłka: cofnij i wpisz jeszcze raz
            clicker.send("undo")
            clicker.send("event", event=event)
    assert snapshot(app.record.tracker.view()) == final
    assert app.state()["winner"] == winner

    # Plik z partii odtwarza dokładnie to samo.
    path = next(tmp_path.glob("*.json"))
    assert snapshot(GameRecord.load(path).tracker.view()) == final


def small_game():
    """Zaczyna Ala: kładzie organ czerwony, a ja go zarażam."""
    record = GameRecord(["Ty", "Ala"], 1, [organ_card(0), virus_card(0), vaccine_card(1)], "t")
    record.add({"type": "play", "move": ["organ", [organ_card(0)], [[1, 0]]]})
    mine = Move("virus", (virus_card(0),), ((1, 0),))
    record.add({"type": "play", "move": move_to_json(mine), "drawn": [organ_card(1)]})
    return record


def test_fixing_old_entry_replays_the_rest():
    record = small_game()
    # Ala położyła jednak zielony, więc mój czerwony wirus nie miałby gdzie leżeć.
    with pytest.raises(Conflict) as conflict:
        record.replace(0, {"type": "play", "move": ["organ", [organ_card(1)], [[1, 1]]]})
    assert conflict.value.index == 1
    assert len(record.events) == 2 and record.tracker.bodies[1][0] is not None  # bez zmian

    fixed = {"type": "play", "move": ["organ", [organ_card(1)], [[1, 1]]]}
    record.replace(0, fixed, force=True)
    assert record.events == [fixed] and len(record.trackers) == 2


def test_fixing_entry_that_still_fits_keeps_later_ones():
    record = small_game()
    record.add({"type": "hidden", "count": 1})
    record.replace(2, {"type": "hidden", "count": 3})
    assert record.tracker.discard_size == 3
    record.change_start(["Ty", "Ola"], 1, record.hand)
    assert len(record.events) == 3 and record.names[1] == "Ola"


def test_undo_during_edit_only_cancels_edit(tmp_path):
    app = App(fake_evaluate, tmp_path)
    app.record = small_game()
    clicker = Clicker(app)
    clicker.send("edit", index=0)
    assert app.state()["current"] == 1 and app.state()["editing"] == 0
    clicker.send("undo")
    assert app.state()["editing"] is None and len(app.record.events) == 2


def test_double_click_is_refused(tmp_path):
    app = App(fake_evaluate, tmp_path)
    app.record = small_game()
    data = {"turn": app.turn, "event": {"type": "hidden", "count": 1}}
    app.command("event", data)
    with pytest.raises(TableError):
        app.command("event", data)
    assert len(app.record.events) == 3


def test_advice_is_saved_with_my_move(tmp_path):
    app = App(fake_evaluate, tmp_path)
    clicker = Clicker(app)
    hand = [organ_card(0), virus_card(0), vaccine_card(1)]
    clicker.send("new", names=["Ty", "Ala"], first=ME, hand=hand)
    deadline = time.time() + 5
    while not app.state()["mine"]["ready"] and time.time() < deadline:
        time.sleep(0.01)
    row = app.state()["mine"]["moves"][0]
    drawn = [organ_card(1)] * row["draw"]
    clicker.send("event", event={"type": "play", "move": row["move"], "drawn": drawn})
    note = app.record.events[0]["advice"]
    assert note["best"] == row["move"] and note["played_win"] == 0.5


def test_page_works_without_model(tmp_path):
    def broken(view):
        raise RuntimeError("brak modelu")

    app = App(broken, tmp_path)
    Clicker(app).send("new", names=["Ty", "Ala"], first=ME, hand=[0, 1, 2])
    deadline = time.time() + 5
    while not app.state()["mine"]["ready"] and time.time() < deadline:
        time.sleep(0.01)
    mine = app.state()["mine"]
    assert mine["ready"] and mine["moves"] and mine["moves"][0]["stats"] is None


def test_http_needs_code_and_reports_errors(tmp_path):
    app = App(fake_evaluate, tmp_path)
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(app, "1234"))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    address = f"http://127.0.0.1:{server.server_port}"

    def call(path, data=None):
        body = None if data is None else json.dumps(data).encode()
        try:
            with urllib.request.urlopen(address + path, body, timeout=5) as answer:
                return answer.status, answer.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    good = {"turn": 1, "event": {"type": "hidden", "count": 2}}
    try:
        assert call("/9999/state")[0] == 404
        assert call("/1234/")[0] == 200
        assert json.loads(call("/1234/state")[1])["screen"] == "setup"
        start = {"turn": 0, "names": ["Ty", "Ala"], "first": 1, "hand": [0, 1, 2]}
        assert call("/1234/do/new", start)[0] == 200
        for event in ({"type": "hidden", "count": 7}, {"type": "no_effect", "card": -1}, {}, 5):
            assert call("/1234/do/event", {"turn": 1, "event": event})[0] == 400
        assert call("/1234/do/event", good)[0] == 200
    finally:
        server.shutdown()


def test_move_survives_json():
    move = Move("medical_error", (19,), ((1, None),))
    assert move_from_json(json.loads(json.dumps(move_to_json(move)))) == move
