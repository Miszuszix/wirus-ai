"""Runda 3 ligi z etapu 9: najlepsza sieć kontra łowcy, potem trening końcowy.

1. Łowca 1 uczy się wyłącznie ogrywać najlepszą sieć.
2. Najlepsza sieć uczy się dalej, mając w puli łowcę i pozostałe sieci.
3. Łowca 2 szuka dziur w tym, co z tego wyszło.
4. Długi trening końcowy z malejącą szybkością uczenia i losowością.

Nikt nie mówi łowcy, czego szukać: dostaje tylko +1 za wygraną i -1 za przegraną.

Użycie: .venv/bin/python scripts/league_final.py etap9 etap9-liga-1 etap9-liga-2 etap9-liga-3
        (najpierw najlepsza sieć, potem pozostałe od lepszej do gorszej)
To samo polecenie wznawia. Przerwany punkt 4 zaczyna wtedy malenie od nowa,
na czas, który został.
"""

import argparse
import json
import shutil
from pathlib import Path

from league import train


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("prefix")
    parser.add_argument("best", help="podejście z najlepszą siecią, np. etap9-liga-1")
    parser.add_argument("others", nargs="+", help="pozostałe podejścia z rundy 2")
    parser.add_argument("--hunter-minutes", type=float, default=30)
    parser.add_argument("--first-minutes", type=float, default=45)
    parser.add_argument("--last-minutes", type=float, default=120)
    parser.add_argument("--eval-minutes", type=float, default=5)
    parser.add_argument("--eval-games", type=int, default=1000)
    parser.add_argument("--reference", default="models/najlepszy.npz")
    parser.add_argument("--tables", nargs="+", type=str, help="takie same jak w rundach 1 i 2")
    args = parser.parse_args()
    eval_options = ["--eval-minutes", str(args.eval_minutes), "--eval-games", str(args.eval_games)]
    if args.tables:
        eval_options += ["--tables", *args.tables]
    code = Path("runs") / f"{args.prefix}-final" / "code"
    if not code.exists():
        shutil.copytree("src", code)

    final = f"{args.prefix}-final"
    hunters = [f"{args.prefix}-lowca-1", f"{args.prefix}-lowca-2"]
    big_rounds = ["--steps", "1024", "--batch", "4096"]

    def hunt(name, prey, seed):
        # Start z innej sieci niż ofiara i więcej losowości, żeby łowca szukał
        # czegoś nowego, a nie poprawiał kopii ofiary.
        state = json.loads((Path("models") / prey / "state.json").read_text())
        options = ["--hunter", "--rivals", prey, "--start-from", args.others[0]]
        # W ocenie patrzymy, jak często łowca wygrywa z ofiarą.
        options += ["--reference", state["snapshots"][-1]]
        options += ["--seed", str(seed), "--lr", "2.5e-4", "--entropy", "0.015", *big_rounds]
        train(code, name, args.hunter_minutes, options, eval_options)

    def improve(target_minutes, rivals, lr, lr_end, entropy, entropy_end):
        options = ["--rivals", *rivals, "--start-from", args.best, "--seed", "31", *big_rounds]
        options += ["--lr", str(lr), "--lr-end", str(lr_end)]
        options += ["--entropy", str(entropy), "--entropy-end", str(entropy_end)]
        options += ["--reference", args.reference]
        train(code, final, target_minutes, options, eval_options)

    # train() pomija to, co już zrobione, więc kolejność działa też po wznowieniu.
    hunt(hunters[0], args.best, 21)
    improve(args.first_minutes, [hunters[0], *args.others], 1.5e-4, 1.2e-4, 0.007, 0.006)
    hunt(hunters[1], final, 22)
    total = args.first_minutes + args.last_minutes
    improve(total, [*hunters, *args.others], 1.2e-4, 2e-5, 0.006, 0.002)
    print("Runda 3 skończona", flush=True)


if __name__ == "__main__":
    main()
