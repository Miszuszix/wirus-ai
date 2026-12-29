"""Doradca przy stole jako strona na laptopie i telefonie.

Użycie: uv run python -m wirus.web.server

Telefon musi być w tej samej sieci Wi-Fi. Adres zawiera 4-cyfrowy kod, żeby
ktoś przy stole nie obejrzał Twojej ręki. Każda partia zapisuje się w runs/partie/.
Zasady gry są w silniku: strona pokazuje tylko to, co serwer uzna za dozwolone.
"""

import argparse
import json
import random
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from wirus.cli.text import explain_best, move_text
from wirus.engine.body import healthy_count, organ_state
from wirus.engine.cards import NUM_CARD_TYPES, THERAPY, VIRUS, kind_of
from wirus.engine.moves import PLAY_EPIDEMIC, PLAY_ERROR, PLAY_GLOVE, PLAY_ORGAN
from wirus.engine.tracker import TableError
from wirus.rl.advisor import NETWORK_SAYS_YES, clearly_worse
from wirus.web.advice import AdviceWorker, ModelEvaluator
from wirus.web.record import ME, Conflict, GameRecord, move_from_json, move_to_json

GAMES_DIR = Path("runs/partie")
PAGE = Path(__file__).with_name("page.html")
MAX_BODY = 100_000  # bajtów w jednym zapytaniu
ERRORS = (KeyError, TypeError, IndexError, ValueError, AttributeError)


class App:
    """Stan strony: jedna partia, wspólna dla laptopa i telefonu."""

    def __init__(self, evaluate, folder=GAMES_DIR):
        self.lock = threading.RLock()
        self.folder = folder
        self.record = None
        self.editing = None  # numer poprawianego wpisu
        self.version = 0  # rośnie przy każdej zmianie, strona wie, że ma się odświeżyć
        self.turn = 0  # rośnie przy każdej zmianie partii, chroni przed podwójnym kliknięciem
        self.advice = AdviceWorker(evaluate, self._advice_ready)

    def _advice_ready(self):
        with self.lock:
            self.version += 1

    # --- Polecenia ze strony ---

    def command(self, name, data):
        """Wykonuje polecenie i oddaje nowy stan strony."""
        commands = {
            "new": self.new_game, "resume": self.resume, "event": self.event,
            "undo": self.undo, "edit": self.edit, "close": self.close_game,
        }  # fmt: skip
        with self.lock:
            if name not in commands:
                raise TableError("Nieznane polecenie")
            if data.get("turn") != self.turn:
                raise TableError("Partia zmieniła się w międzyczasie, spójrz jeszcze raz")
            commands[name](data)
            self.version += 1
            self.turn += 1
            return self.state()

    def new_game(self, data):
        names = [str(name).strip()[:20] for name in data["names"]]
        if len(set(names)) != len(names) or "" in names:
            raise TableError("Każdy gracz musi mieć inne imię")
        if data.get("fix_start"):
            self.record.change_start(names, data["first"], data["hand"], bool(data.get("force")))
        else:
            started = time.strftime("%Y-%m-%d_%H-%M-%S")
            self.record = GameRecord(names, data["first"], data["hand"], started)
        self.editing = None
        self.record.save(self.folder)

    def resume(self, data):
        path = self.last_game()
        if path is None:
            raise TableError("Nie ma zapisanej partii")
        self.record = GameRecord.load(path)
        self.editing = None

    def close_game(self, data):
        self.record = None
        self.editing = None

    def event(self, data):
        event = self._clean_event(data["event"])
        if self.editing is None:
            self.record.add(event)
        else:
            self.record.replace(self.editing, event, bool(data.get("force")))
            self.editing = None
        self.record.save(self.folder)

    def _clean_event(self, event):
        """Bierze tylko znane pola i dopisuje do mojego ruchu, co radził doradca."""
        kind = event["type"]
        if kind == "hidden":
            return {"type": kind, "count": event["count"]}
        if kind == "no_effect":
            return {"type": kind, "card": event["card"]}
        move = move_from_json(event["move"])
        clean = {"type": "play", "move": move_to_json(move), "drawn": list(event.get("drawn", []))}
        if self._tracker().current == ME:
            ready, stats = self.advice.get(self._tracker().view())
            if ready and stats:
                clean["advice"] = self._advice_note(stats, move)
        return clean

    @staticmethod
    def _advice_note(stats, move):
        """Do późniejszej analizy: rada i ocena tego, co naprawdę zagrano."""
        played = next((s for s in stats if s.move == move), None)
        return {
            "best": move_to_json(stats[0].move),
            "best_win": round(stats[0].win_share, 4),
            "played_win": None if played is None else round(played.win_share, 4),
        }

    def undo(self, data):
        if self.editing is not None:
            self.editing = None  # rezygnacja z poprawiania
            return
        self.record.undo()
        self.record.save(self.folder)

    def edit(self, data):
        index = data["index"]
        if type(index) is not int or not 0 <= index < len(self.record.events):
            raise TableError("Nie ma takiego wpisu")
        self.editing = index

    def last_game(self):
        """Ostatnia niedokończona partia."""
        for path in sorted(self.folder.glob("*.json"), reverse=True):
            if json.loads(path.read_text())["winner"] is None:
                return path
        return None

    # --- Stan dla strony ---

    def _tracker(self):
        if self.editing is None:
            return self.record.tracker
        return self.record.trackers[self.editing]

    def state(self):
        with self.lock:
            base = {"version": self.version, "turn": self.turn}
            if self.record is None:
                path = self.last_game()
                last = None
                if path is not None:
                    saved = json.loads(path.read_text())
                    last = {"names": saved["names"], "started": saved["started"],
                            "turns": len(saved["events"])}  # fmt: skip
                return {**base, "screen": "setup", "last": last}
            return {**base, "screen": "game", **self._game_state()}

    def _game_state(self):
        record, tracker = self.record, self._tracker()
        state = {
            "names": record.names,
            "start": {"first": record.first, "hand": record.hand},
            "table": [
                {
                    "healthy": healthy_count(body),
                    "cards": tracker.hand_sizes[player],
                    "organs": [
                        None if lying is None else {"state": organ_state(lying), "lying": lying}
                        for lying in body
                    ],
                }
                for player, body in enumerate(tracker.bodies)
            ],
            "deck": tracker.deck_size,
            "discard": tracker.discard_size,
            "hand": tracker.hand,
            "current": tracker.current,
            "winner": tracker.winner,
            "editing": self.editing,
            "history": [
                dict(zip(("player", "text"), record.event_text(i)))
                for i in range(len(record.events))
            ],
        }
        if tracker.winner is None:
            if tracker.current == ME:
                state["mine"] = self._my_turn(tracker)
            else:
                state["cards"] = self._other_turn(tracker)
        return state

    def _my_turn(self, tracker):
        view = tracker.view()
        moves = view.legal_moves()
        ready, stats = (True, None) if len(moves) == 1 else self.advice.get(view)
        rows = []
        for stat in stats or []:
            low, high = stat.interval
            games = max(1, stat.games)
            rows.append({
                "win": stat.win_share, "low": low, "high": high, "network": stat.network,
                "my_healthy": stat.my_healthy / games,
                "other_healthy": stat.best_other_healthy / games,
                "spoiled": stat.spoiled / games,
            })  # fmt: skip
        if stats:
            moves = [stat.move for stat in stats]
        result = []
        for number, move in enumerate(moves):
            draw, wins = tracker.preview(move)
            row = {"move": move_to_json(move), "text": move_text(move, self.record.names),
                   "draw": 0 if wins else draw, "wins": wins}  # fmt: skip
            result.append({**row, "stats": rows[number] if rows else None})
        why = ""
        if stats:
            why = explain_best(stats, self.record.names, clearly_worse, NETWORK_SAYS_YES)
        return {"ready": ready, "moves": result, "why": why}

    def _other_turn(self, tracker):
        """Dla każdej z 20 kart: ile ich może mieć gracz i co może nimi zrobić."""
        unknown = tracker.view().unknown_counts()
        cards = []
        for card in range(NUM_CARD_TYPES):
            moves = tracker.plays_with_card(card) if unknown[card] > 0 else []
            cards.append({
                "left": unknown[card],
                "moves": [
                    {"move": move_to_json(move), "steps": move_steps(tracker, move)}
                    for move in moves
                ],
                "no_effect": unknown[card] > 0
                and kind_of(card) == THERAPY
                and tracker.can_have_no_effect(card),
            })  # fmt: skip
        return cards


def move_steps(tracker, move):
    """Co trzeba kliknąć, żeby wskazać ten ruch, gdy karta jest już wybrana.

    Miejsce na stole to napis "gracz:kolor", cały gracz to "gracz".
    """
    if move.kind in (PLAY_ORGAN, PLAY_GLOVE):
        return []
    if move.kind == PLAY_ERROR:
        return [str(move.targets[0][0])]
    if move.kind == PLAY_EPIDEMIC:
        # Po kolei dla każdego własnego wirusa: dokąd idzie albo "zostaje".
        goals = {own: f"{player}:{color}" for own, player, color in move.targets}
        steps = []
        for own, lying in enumerate(tracker.bodies[tracker.current]):
            if lying is not None and len(lying) == 1 and kind_of(lying[0]) == VIRUS:
                steps.append(goals.get(own, "zostaje"))
        return steps
    return [f"{player}:{color}" for player, color in move.targets]


# --- HTTP ---


def make_handler(app, code):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == f"/{code}":
                self.send_response(301)
                self.send_header("Location", f"/{code}/")
                self.end_headers()
            elif self.path == f"/{code}/":
                self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif self.path == f"/{code}/state":
                self._json(200, app.state())
            elif self.path == f"/{code}/version":
                self._json(200, app.version)
            else:
                self._wrong_address()

        def do_POST(self):
            start = f"/{code}/do/"
            if not self.path.startswith(start):
                self._wrong_address()
                return
            try:
                length = int(self.headers.get("Content-Length", 0))
                if not 0 < length <= MAX_BODY:
                    raise TableError("Złe zapytanie")
                data = json.loads(self.rfile.read(length))
                self._json(200, app.command(self.path.removeprefix(start), data))
            except Conflict as conflict:
                body = {"conflict": conflict.index, "error": conflict.reason}
                self._json(409, body)
            except TableError as error:
                self._json(400, {"error": str(error)})
            except ERRORS:
                self._json(400, {"error": "Strona wysłała coś niezrozumiałego, odśwież ją"})

        def _wrong_address(self):
            time.sleep(0.5)  # utrudnia zgadywanie kodu
            self._send(404, "Zły adres albo kod.".encode(), "text/plain; charset=utf-8")

        def _json(self, status, data):
            text = json.dumps(data, ensure_ascii=False)
            self._send(status, text.encode(), "application/json; charset=utf-8")

        def _send(self, status, body, kind):
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass  # bez wypisywania każdego zapytania

    return Handler


def access_code(folder):
    """Stały kod w adresie, żeby zakładka w telefonie działała następnym razem."""
    path = folder / "kod.txt"
    if not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        path.write_text(f"{random.SystemRandom().randrange(1000, 10_000)}")
    return path.read_text().strip()


def local_address():
    """Adres laptopa w sieci domowej. Nic nie jest wysyłane, pytamy tylko system o trasę."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(("192.0.2.1", 80))
            return probe.getsockname()[0]
        except OSError:
            return None


def main():
    parser = argparse.ArgumentParser(description="Doradca przy stole jako strona")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--seconds", type=float, default=8, help="czas liczenia jednego ruchu")
    parser.add_argument("--processes", type=int, default=6)
    parser.add_argument("--model", help="plik modelu .npz (domyślnie wg liczby graczy)")
    parser.add_argument("--only-laptop", action="store_true", help="bez dostępu z telefonu")
    args = parser.parse_args()

    evaluator = ModelEvaluator(args.seconds, args.processes, args.model)
    app = App(evaluator)
    code = access_code(GAMES_DIR)
    host = "127.0.0.1" if args.only_laptop else "0.0.0.0"
    server = ThreadingHTTPServer((host, args.port), make_handler(app, code))
    server.daemon_threads = True
    print(f"Na laptopie:  http://localhost:{args.port}/{code}/")
    address = None if args.only_laptop else local_address()
    if address:
        print(f"Na telefonie: http://{address}:{args.port}/{code}/ (ta sama sieć Wi-Fi)")
    print("Ctrl+C kończy. Partia zapisuje się sama.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nKoniec.")
    finally:
        evaluator.close()


if __name__ == "__main__":
    main()
