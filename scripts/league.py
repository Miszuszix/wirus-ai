"""Prowadzi ligę z etapu 9: rundy 1 i 2, trening po treningu.

Runda 1: każda sieć uczy się osobno od zera (bot losowy, potem self-play).
Runda 2: sieci grają też między sobą. Trenują na zmianę po kawałku, żeby
         każda miała w puli świeże wersje pozostałych.

Użycie: .venv/bin/python scripts/league.py etap9
        .venv/bin/python scripts/league.py etap12 --tables 3 4 5 6 \\
            --reference models/najlepszy-3-6.npz
Po przerwaniu to samo polecenie kończy zaczęty kawałek i idzie dalej.
"""

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

SEEDS = (1, 2, 3)
# Szybkość uczenia i premia za losowość w kolejnych kolejkach rundy 2
ROTATIONS = ((2.5e-4, 0.010), (1.8e-4, 0.008), (1.2e-4, 0.006))


def minutes_done(name):
    path = Path("models") / name / "state.json"
    return json.loads(path.read_text())["minutes"] if path.exists() else 0.0


def train(code, name, target_minutes, options, eval_options):
    """Doprowadza podejście do target_minutes łącznego czasu."""
    left = target_minutes - minutes_done(name)
    if left < 0.05 * target_minutes:
        print(f"{name}: {target_minutes:g} min już zrobione", flush=True)
        return
    # Nowe podejście startuje z --start-from, zaczęte wznawiamy z zapisu.
    if (Path("models") / name / "latest.zip").exists():
        if "--start-from" in options:
            place = options.index("--start-from")
            options = options[:place] + options[place + 2 :]
        options = [*options, "--resume"]
    print(f"{name}: trenuję {left:.1f} min", flush=True)
    command = [sys.executable, "-m", "wirus.rl.train", "--name", name, "--minutes", str(left)]
    command += ["--league", "--reference", "models/najlepszy.npz", *options, *eval_options]
    run_dir = Path("runs") / name
    run_dir.mkdir(parents=True, exist_ok=True)
    environment = dict(os.environ, PYTHONPATH=str(code.resolve()))
    with open(run_dir / "log.txt", "a") as log:
        process = subprocess.Popen(command, env=environment, stdout=log, stderr=log)
        # Zatrzymanie skryptu ma najpierw zapisać trwający trening.
        signal.signal(signal.SIGTERM, lambda *_: (process.terminate(), process.wait(), sys.exit(1)))
        try:
            # Zapas na ocenę i start. Dłużej znaczy, że trening zawisł.
            exit_code = process.wait(timeout=left * 60 * 1.5 + 600)
        except subprocess.TimeoutExpired:
            process.kill()
            raise
    if exit_code != 0:
        raise SystemExit(f"{name}: trening zakończył się błędem, patrz {run_dir}/log.txt")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("prefix", help="początek nazw podejść, np. etap9")
    parser.add_argument("--solo-minutes", type=float, default=45)
    parser.add_argument("--turn-minutes", type=float, default=15)
    parser.add_argument("--eval-minutes", type=float, default=3)
    parser.add_argument("--eval-games", type=int, default=1000)
    parser.add_argument("--reference", default="models/najlepszy.npz")
    parser.add_argument("--tables", nargs="+", help="rozmiary stołu, domyślnie 1 na 1")
    args = parser.parse_args()
    eval_options = ["--eval-minutes", str(args.eval_minutes), "--eval-games", str(args.eval_games)]
    # Podane drugi raz --reference zastępuje to domyślne z train().
    eval_options += ["--reference", args.reference]
    if args.tables:
        eval_options += ["--tables", *args.tables]

    # Trening działa na kopii kodu, więc w trakcie można zmieniać src/.
    code = Path("runs") / f"{args.prefix}-liga" / "code"
    if not code.exists():
        shutil.copytree("src", code)

    solo = {seed: f"{args.prefix}-solo-{seed}" for seed in SEEDS}
    league = {seed: f"{args.prefix}-liga-{seed}" for seed in SEEDS}
    for seed in SEEDS:
        options = ["--seed", str(seed), "--sort-colors"]
        train(code, solo[seed], args.solo_minutes, options, eval_options)

    for number, (lr, entropy) in enumerate(ROTATIONS, start=1):
        for seed in SEEDS:
            rivals = []
            for other in SEEDS:
                if other != seed:
                    started = (Path("models") / league[other] / "state.json").exists()
                    rivals.append(league[other] if started else solo[other])
            # Większe rundy i paczki niż na początku: wynik partii jest bardzo
            # losowy, a w etapie 5 to pomogło w późnej fazie uczenia.
            options = ["--seed", str(10 + seed), "--start-from", solo[seed], "--rivals", *rivals]
            options += ["--steps", "1024", "--batch", "4096"]
            options += ["--lr", str(lr), "--entropy", str(entropy)]
            train(code, league[seed], number * args.turn_minutes, options, eval_options)
    print("Liga skończona", flush=True)


if __name__ == "__main__":
    main()
