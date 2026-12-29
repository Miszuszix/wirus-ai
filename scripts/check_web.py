"""Cała zapisana partia wprowadzona prawdziwymi kliknięciami na stronie doradcy.

Uruchamia stronę próbną z losową partią. W przeglądarce trzeba dołączyć skrypt,
który klika za człowieka (w konsoli strony):

    const s = document.createElement("script"); s.src = "driver.js"; document.head.append(s);

Serwer po każdym ruchu porównuje stół z silnikiem i na końcu wypisuje wynik.
Szanse wygranej są tu zmyślone, chodzi tylko o wpisywanie.

Użycie: uv run python scripts/check_web.py [graczy] [ziarno] [port]
"""

import sys
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, "tests")
from test_advise import ME, record_game, snapshot  # noqa: E402
from test_web import fake_evaluate  # noqa: E402

from wirus.engine.moves import DISCARD, DRAW  # noqa: E402
from wirus.web.record import move_to_json  # noqa: E402
from wirus.web.server import App, make_handler, move_steps  # noqa: E402

DRIVER = r"""
(async () => {
  const pause = ms => new Promise(done => setTimeout(done, ms));
  const find = async selector => {
    for (let i = 0; i < 400; i++) {
      const node = document.querySelector(selector);
      if (node && !node.disabled && !busy) return node;
      await pause(10);
    }
    throw new Error("nie ma na stronie: " + selector);
  };
  let clicks = 0;
  const click = async selector => { (await find(selector)).click(); clicks++; };
  const plan = await (await fetch("plan")).json();
  window.result = {done: 0, worst: 0, all: plan.turns.length};
  try {
    for (const button of document.querySelectorAll("#app button"))
      if (button.textContent === String(plan.players)) { button.click(); break; }
    await click(`[data-first="${plan.first}"]`);
    for (const card of plan.hand) await click(`[data-card="${card}"]`);
    [...document.querySelectorAll("button")].find(b => b.textContent === "Zacznij partię").click();
    while (state.screen !== "game" || busy) await pause(10);
    for (const turn of plan.turns) {
      const before = state.turn;
      clicks = 0;
      if (turn.discard) await click(`[data-discard="${turn.discard}"]`);
      else if (turn.mine) {
        if (turn.kind !== "draw") {
          while (!state.mine.ready) await pause(10);
          const all = [...document.querySelectorAll("button")].find(b => b.textContent.startsWith("Wszystkie ruchy"));
          if (all) all.click();
          await click(`[data-move='${JSON.stringify(turn.move)}']`);
        }
        for (const card of turn.drawn) await click(`[data-card="${card}"]`);
      } else {
        await click(`[data-card="${turn.move[1][0]}"]`);
        for (const place of turn.steps) {
          while (busy) await pause(10);
          if (!picked) break;  // została jedna możliwość, strona już ją zapisała
          await click(`[data-place="${place}"]`);
        }
        while (busy) await pause(10);
        if (picked) [...document.querySelectorAll("button")].find(b => b.textContent === "Zmieniła coś na stole").click();
        if (turn.kind !== "epidemic") result.worst = Math.max(result.worst, clicks);
      }
      for (let i = 0; state.turn === before; i++) {
        if (i > 500) throw new Error("strona nie zapisała ruchu: " + JSON.stringify(turn) + " " + error);
        await pause(10);
      }
      result.done++;
    }
    result.end = document.querySelector("h2").textContent;
  } catch (problem) { result.problem = String(problem); }
})();
"""


class CheckedApp(App):
    """Po każdym poleceniu porównuje stół z silnikiem."""

    def __init__(self, expected):
        super().__init__(fake_evaluate, Path("runs/tmp/partie-proba"))
        self.expected = expected  # stan stołu po każdym wpisie
        self.checked = 0

    def command(self, name, data):
        answer = super().command(name, data)
        if self.record is not None and self.editing is None:
            number = len(self.record.events)
            same = snapshot(self.record.tracker.view()) == self.expected[number]
            self.checked += 1
            if not same:
                print(f"NIEZGODNE po wpisie {number}", flush=True)
            elif number == len(self.expected) - 1:
                print(f"ZGODNE: wpisów {number}, sprawdzeń {self.checked}", flush=True)
        return answer


def main():
    given = [int(value) for value in sys.argv[1:]]
    players, seed, port = given + [6, 4, 8123][len(given) :]
    (hand, first), turns, final, _ = record_game(players, seed)
    plan = {"players": players, "first": first, "hand": hand, "turns": []}
    expected = []
    for number, (before, move, drawn) in enumerate(turns):
        mine = (first + number) % players == ME
        if move.kind == DRAW and not mine:
            continue  # zapisuje się samo
        expected.append(before)
        entry = {"mine": mine, "kind": move.kind, "move": move_to_json(move), "drawn": drawn}
        if move.kind == DISCARD and not mine:
            entry["discard"] = len(move.cards)
        elif not mine:

            class Table:  # move_steps potrzebuje tylko ciał i gracza na ruchu
                bodies = before[0]
                current = (first + number) % players

            entry["steps"] = move_steps(Table, move)
        plan["turns"].append(entry)
    app = CheckedApp([*expected, final])
    base = make_handler(app, "1234")

    class Handler(base):
        def do_GET(self):
            if self.path == "/1234/plan":
                self._json(200, plan)
            elif self.path == "/1234/driver.js":
                self._send(200, DRIVER.encode(), "text/javascript; charset=utf-8")
            else:
                super().do_GET()

    print(f"http://localhost:{port}/1234/  tur do wpisania: {len(expected)}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
