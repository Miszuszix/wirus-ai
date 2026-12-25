"""Cała zapisana partia wpisana do prawdziwego doradcy z prawdziwym modelem.

Przed każdym ruchem stan stołu w doradcy jest porównywany z silnikiem. Udawany
użytkownik czasem się myli i cofa ruchy (klasa Typist z tests/test_advise.py).

Użycie: uv run python scripts/check_advisor.py [graczy] [ziarno] [sekund_na_ruch] [procesów] [model]
"""

import builtins
import sys
import time

sys.path.insert(0, "tests")
from test_advise import ME, CheckedSession, Typist, record_game  # noqa: E402

from wirus.cli.common import default_model  # noqa: E402
from wirus.engine.tracker import TableTracker  # noqa: E402
from wirus.rl.advisor import Advisor  # noqa: E402


class AdvisorTypist(Typist):
    """Doradca układa ruchy od najlepszego, więc numer bierzemy z jego listy."""

    listed_moves = ()

    def answer(self, question=""):
        answer = super().answer(question)
        if question.startswith("Co zagrałeś") and answer.isdigit() and answer != "999":
            move = self.turns[len(self.session.history)][1]
            return str(self.listed_moves.index(move) + 1)
        return answer


class AdvisorSession(CheckedSession):
    def ask_my_move(self, stats):
        self.typist.listed_moves = [s.move for s in stats]
        return super().ask_my_move(stats)


def main():
    given = sys.argv[1:]
    defaults = ["6", "1", "1", "6", None]
    players, seed, seconds, processes, model = given + defaults[len(given) :]
    players, seed, seconds = int(players), int(seed), float(seconds)
    model = model or default_model(players)

    (hand, first), turns, final, winner = record_game(players, seed)
    times = []
    games = []
    with Advisor(model, int(processes)) as advisor:

        def evaluate(view):
            start = time.time()
            stats = advisor.evaluate(view, seconds)
            times.append(time.time() - start)
            games.append(sum(s.games for s in stats))
            return stats

        names = ["Ty"] + [f"Gracz {i}" for i in range(2, players + 1)]
        session = AdvisorSession(evaluate, names, TableTracker(players, ME, hand, first))
        typist = AdvisorTypist(turns, final, seed)
        session.typist, typist.session = typist, session
        builtins.input = typist.answer
        session.run()
    assert session.tracker.winner == winner and len(session.history) == len(turns)
    print(
        f"\nZGODNE: graczy {players}, ziarno {seed}, tur {len(turns)}, cofnięć {typist.undone}, "
        f"ocen {len(times)}, najdłuższa {max(times):.1f} s, "
        f"symulacji na ocenę średnio {sum(games) / len(games):.0f}"
    )


if __name__ == "__main__":
    main()
