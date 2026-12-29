"""Liczenie porad w tle, żeby strona nie czekała na symulacje."""

import threading

from wirus.cli.common import default_model, require_model
from wirus.rl.advisor import Advisor


def view_key(view):
    """Ta sama sytuacja na stole daje ten sam klucz, więc nie liczymy jej dwa razy."""
    known = (view.known_discards, view.public_discards)
    return repr((view.bodies, view.hand, known, view.deck_size, view.hand_sizes))


class ModelEvaluator:
    """Ocena prawdziwym modelem. Trzyma procesy dla jednej liczby graczy naraz."""

    def __init__(self, seconds, processes, model=None):
        self.seconds = seconds
        self.processes = processes
        self.model = model
        self.advisor = None
        self.path = None

    def __call__(self, view):
        path = require_model(self.model or default_model(view.num_players))
        if path != self.path:
            self.close()
            self.advisor = Advisor(path, self.processes)
            self.path = path
        return self.advisor.evaluate(view, self.seconds)

    def close(self):
        if self.advisor is not None:
            self.advisor.close()
        self.advisor = None
        self.path = None


class AdviceWorker:
    """Jeden wątek liczy ostatnio zamówioną sytuację, starsze pomija."""

    def __init__(self, evaluate, on_ready):
        self.evaluate = evaluate  # funkcja: widok gracza -> lista MoveStats
        self.on_ready = on_ready  # wołane po każdym skończonym liczeniu
        self.results = {}  # klucz -> lista MoveStats albo None, gdy się nie udało
        self.wanted = None
        self.condition = threading.Condition()
        threading.Thread(target=self._work, daemon=True).start()

    def get(self, view):
        """(czy gotowe, wynik). Jeśli nie ma wyniku, zamawia go."""
        key = view_key(view)
        with self.condition:
            if key in self.results:
                return True, self.results[key]
            if self.wanted is None or self.wanted[0] != key:
                self.wanted = (key, view)
                self.condition.notify()
            return False, None

    def _work(self):
        while True:
            with self.condition:
                while self.wanted is None or self.wanted[0] in self.results:
                    self.condition.wait()
                key, view = self.wanted
            try:
                stats = self.evaluate(view)
            except (Exception, SystemExit) as error:
                # Bez porady da się dalej zapisywać partię.
                print(f"Nie udało się policzyć porady: {error}", flush=True)
                stats = None
            with self.condition:
                self.results[key] = stats
            self.on_ready()
