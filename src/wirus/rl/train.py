"""Trening MaskablePPO z coraz trudniejszymi przeciwnikami i coraz większym stołem.

Curriculum:
    1. bot losowy, aż model wygrywa z nim zdecydowaną większość partii,
    2. bot regułowy (z domieszką losowego), aż model gra z nim jak równy,
    3. self-play: starsze wersje modelu plus bot regułowy.

Liga (--league): bot losowy, a potem od razu self-play. Bot regułowy nie jest
wtedy przeciwnikiem, służy tylko do oceny. --rivals dokłada do puli inne sieci.
Z --tables 3 4 5 6 liga gra od początku przy takich stołach, losowanych po równo.

Większe stoły (--big-tables, start z modelu 1 na 1): po kolei 3, 4, 5 i 6
osób z domieszką mniejszych stołów, na końcu losowo od 2 do 6 osób.

Użycie:
    uv run python -m wirus.rl.train --name etap5-a --minutes 60
    uv run python -m wirus.rl.train --name etap5-a --minutes 60 --resume
    uv run python -m wirus.rl.train --name etap5-c --start-from etap5-b ...
    uv run python -m wirus.rl.train --name etap9-1 --league --seed 1 ...
    uv run python -m wirus.rl.train --name etap7-a --start-from etap5-c --big-tables ...

Wyniki: models/<name>/ (checkpointy, latest.zip, best.npz)
        runs/<name>/progress.csv i progress.png
"""

import argparse
import csv
import json
import signal
import time
from pathlib import Path

import torch
from sb3_contrib import MaskablePPO

from wirus.bots.arena import play_match
from wirus.rl.league import league_opponents, rival_snapshots
from wirus.rl.model_bot import export_model
from wirus.rl.parallel import ParallelWirusEnv
from wirus.rl.plot import plot_progress

PHASES = ("losowy", "regułowy", "self-play")
# Próg wygranych w szybkiej ocenie, po którym zaczyna się następna faza
NEXT_PHASE_AT = {0: ("vs_random", 0.90), 1: ("vs_rules", 0.45)}
POOL_SIZE = 12  # ile starszych wersji trzymamy w puli self-play

FIELDS = [
    "steps", "minutes", "phase", "vs_random", "vs_rules", "entropy", "explained_variance",
    "vs_start", "rules_3", "rules_4", "rules_5", "rules_6",
    "old_3", "old_4", "old_5", "old_6",
]  # fmt: skip
# rules_3 do rules_6: stół na tyle osób, gdzie reszta to boty regułowe
# old_3 do old_6: tak samo, ale reszta to model do porównań (--reference)

# Przy większym stole trudniej wygrać nawet z losowymi, więc próg jest niższy.
BIG_TABLE_RANDOM_AT = 0.80


def opponents_for(state, rivals=(), hunter=False):
    """Pula przeciwników w danej fazie: pary (bot, waga)."""
    phase, snapshots = state["phase"], state["snapshots"]
    if state["league"]:
        return league_opponents(phase, snapshots, rival_snapshots(rivals), hunter)
    if phase == 0:
        return [("random", 1.0)]
    if phase == 1:
        return [("rules", 0.9), ("random", 0.1)]
    pool = snapshots[-POOL_SIZE:]
    # Najnowsza wersja gra najczęściej, starsze pilnują, żeby model nie
    # zapomniał, jak z nimi wygrywać. Bot regułowy zostaje jako stały punkt.
    weights = [("rules", 0.30), (f"sample:{pool[-1]}", 0.35)]
    weights += [(f"sample:{path}", 0.35 / len(pool)) for path in pool]
    return weights


def tables_for(minutes, stage_minutes):
    """Etap większych stołów: (opis, pary (liczba graczy, waga losowania))."""
    size = 3 + int(minutes / stage_minutes) if stage_minutes > 0 else 7
    if size > 6:
        return "2-6 graczy", [(n, 1.0) for n in range(2, 7)]
    # Mniejsze stoły zostają w domieszce, żeby model ich nie zapomniał.
    smaller = [(n, 0.4 / (size - 2)) for n in range(2, size)]
    return f"{size} graczy", [*smaller, (size, 0.6)]


def evaluation_matches(state):
    """Mecze szybkiej oceny: pary (kolumna w progress.csv, boty na pozostałych miejscach)."""
    reference = state["reference"]
    if state["tables"]:
        # Ta sieć nie uczy się gry 1 na 1, więc oceniamy ją tylko przy jej stołach.
        matches = [("vs_random", ["random"] * (min(state["tables"]) - 1))]
        matches += [(f"rules_{n}", ["rules"] * (n - 1)) for n in state["tables"]]
        if reference:
            matches += [(f"old_{n}", [reference] * (n - 1)) for n in state["tables"]]
        return matches
    matches = [("vs_random", ["random"]), ("vs_rules", ["rules"])]
    if reference:
        matches.append(("vs_start", [reference]))
    if state["big_tables"]:
        matches += [(f"rules_{n}", ["rules"] * (n - 1)) for n in range(3, 7)]
    return matches


def score_of(row, state):
    """Jedna liczba do wyboru best.npz."""
    if state["tables"]:
        # Ile razy więcej wygranych niż przy równej grze, średnio po stołach
        column = "old" if state["reference"] else "rules"
        ratios = [n * row[f"{column}_{n}"] for n in state["tables"]]
        return sum(ratios) / len(ratios)
    if state["big_tables"]:
        return big_table_score(row)
    # Średnia z meczów z botem regułowym i modelem startowym
    return (row["vs_rules"] + row.get("vs_start", row["vs_rules"])) / 2


def next_phase(row, state):
    """Faza curriculum po tej ocenie."""
    phase = state["phase"]
    if phase not in NEXT_PHASE_AT:
        return phase
    column, threshold = NEXT_PHASE_AT[phase]
    if state["tables"]:
        threshold = BIG_TABLE_RANDOM_AT
    if row[column] < threshold:
        return phase
    # W lidze nie ma fazy z botem regułowym.
    return 2 if state["league"] else phase + 1


def big_table_score(row):
    """Średnia po stołach 2-6: ile razy więcej wygranych niż przy równej grze."""
    ratios = [2 * row["vs_rules"]] + [n * row[f"rules_{n}"] for n in range(3, 7)]
    return sum(ratios) / len(ratios)


def parse_args():
    parser = argparse.ArgumentParser(description="Trening MaskablePPO")
    parser.add_argument("--name", required=True, help="nazwa podejścia, np. etap5-a")
    parser.add_argument("--minutes", type=float, default=60, help="ile trenować")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--resume", action="store_true", help="wznów z latest.zip")
    parser.add_argument("--start-from", help="nazwa podejścia, z którego wziąć sieć i pulę")
    parser.add_argument("--league", action="store_true", help="bez bota regułowego w treningu")
    parser.add_argument("--rivals", nargs="*", default=[], help="podejścia, z którymi też gra")
    parser.add_argument("--hunter", action="store_true", help="gra tylko z rywalami, nie ze sobą")
    parser.add_argument("--reference", help="model .npz do porównań w ocenie")
    parser.add_argument("--envs", type=int, default=64)
    parser.add_argument("--processes", type=int, default=5, help="procesy rozgrywające partie")
    parser.add_argument("--steps", type=int, default=256, help="kroków na środowisko w rundzie")
    parser.add_argument("--batch", type=int, default=1024)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--entropy", type=float, default=0.01)
    # Pod koniec mniejsze kroki i mniej losowania: przy tak losowej grze późny
    # postęp jest mały i łatwo go zgubić w szumie.
    parser.add_argument("--lr-end", type=float, default=None, help="domyślnie bez zmian")
    parser.add_argument("--entropy-end", type=float, default=None, help="domyślnie bez zmian")
    parser.add_argument("--gamma", type=float, default=0.998)
    parser.add_argument("--hidden", type=int, default=256, help="neuronów w warstwie")
    parser.add_argument("--eval-minutes", type=float, default=4, help="co ile ocena")
    parser.add_argument("--eval-games", type=int, default=1000)
    parser.add_argument("--sort-colors", action="store_true", help="kolory w stałej kolejności")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--big-tables", action="store_true", help="stoły 3-6 osób")
    parser.add_argument(
        "--stage-minutes", type=float, default=15, help="ile minut na każdy rozmiar stołu 3-6"
    )
    parser.add_argument(
        "--tables", nargs="+", type=int, choices=range(3, 7), help="stałe rozmiary stołu w lidze"
    )
    args = parser.parse_args()
    if args.league and args.big_tables:
        parser.error("--big-tables gra z botem regułowym, w lidze użyj --tables")
    if args.tables and not args.league:
        parser.error("--tables wymaga --league")
    if args.rivals and not args.league:
        parser.error("--rivals wymaga --league")
    if args.hunter and not args.rivals:
        parser.error("--hunter wymaga --rivals")
    return args


def set_schedule(model, args, progress):
    """Szybkość uczenia i premia za losowość maleją liniowo do wartości końcowych."""
    progress = min(1.0, progress)
    lr_end = args.lr if args.lr_end is None else args.lr_end
    entropy_end = args.entropy if args.entropy_end is None else args.entropy_end
    lr = args.lr + (lr_end - args.lr) * progress
    model.lr_schedule = lambda _: lr
    model.ent_coef = args.entropy + (entropy_end - args.entropy) * progress


def main():
    args = parse_args()
    torch.set_num_threads(args.threads)
    model_dir = Path("models") / args.name
    run_dir = Path("runs") / args.name
    if (model_dir / "latest.zip").exists() and not args.resume:
        raise SystemExit(f"{model_dir} już istnieje. Użyj --resume albo innej nazwy.")
    model_dir.mkdir(parents=True, exist_ok=True)
    run_dir.mkdir(parents=True, exist_ok=True)

    state = {"phase": 0, "snapshots": [], "minutes": 0.0, "best": -1.0}
    state["sort_colors"] = args.sort_colors
    state["reference"] = None  # model, z którego zaczęliśmy, do porównań
    source_dir = None
    if args.start_from and not args.resume:
        source_dir = Path("models") / args.start_from
        source = json.loads((source_dir / "state.json").read_text())
        state["phase"] = source["phase"]
        state["snapshots"] = source["snapshots"]
        state["sort_colors"] = source.get("sort_colors", False)
        state["reference"] = str(source_dir / "best.npz")
    state["big_tables"] = args.big_tables
    state["league"] = args.league
    state["tables"] = args.tables
    if args.resume:
        state = json.loads((model_dir / "state.json").read_text())
        state.setdefault("reference", None)
        state.setdefault("sort_colors", False)
        state.setdefault("big_tables", False)
        state.setdefault("league", False)
        state.setdefault("tables", None)
        if state["league"] != args.league:
            raise SystemExit("--league musi być takie samo jak przy starcie tego podejścia")
        if state["tables"] != args.tables:
            raise SystemExit("--tables musi być takie samo jak przy starcie tego podejścia")
        # To zmienia znaczenie wejścia sieci, więc liczy się zapis, nie opcja.
        # Rozmiar sieci, --gamma, --batch, --epochs i --steps też są z zapisu.
        print(f"Wznawiam, sort_colors={state['sort_colors']}", flush=True)

    if args.reference:
        state["reference"] = args.reference

    tables = [(2, 1.0)]
    if state["tables"]:
        tables = [(size, 1.0) for size in state["tables"]]
    if state["big_tables"]:
        table_name, tables = tables_for(state["minutes"], args.stage_minutes)
    opponents = opponents_for(state, args.rivals, args.hunter)
    # Po wznowieniu inne ziarna, żeby nie powtarzać tych samych partii
    first_seed = args.seed * 1_000_000 + int(state["minutes"] * 100) * 100
    sort_colors = state["sort_colors"]
    env = ParallelWirusEnv(
        args.envs,
        args.processes,
        first_seed,
        opponents=opponents,
        tables=tables,
        sort_colors=sort_colors,
    )

    if args.resume:
        model = MaskablePPO.load(model_dir / "latest.zip", env=env, device="cpu")
    else:
        layers = [args.hidden, args.hidden]
        model = MaskablePPO(
            "MlpPolicy",
            env,
            learning_rate=args.lr,
            n_steps=args.steps,
            batch_size=args.batch,
            n_epochs=args.epochs,
            gamma=args.gamma,
            gae_lambda=0.95,
            ent_coef=args.entropy,
            policy_kwargs={
                "net_arch": {"pi": layers, "vf": layers},
                "activation_fn": torch.nn.ReLU,
            },
            seed=args.seed,
            device="cpu",
        )
        if source_dir is not None:
            source_model = MaskablePPO.load(source_dir / "latest.zip", device="cpu")
            model.policy.load_state_dict(source_model.policy.state_dict())
        if state["big_tables"]:
            # Modele 1 na 1 nie umieją grać przy większym stole, więc pula
            # przeciwników zaczyna się od nowa.
            first = model_dir / "step0000000000.npz"
            export_model(model, first, sort_colors)
            state["snapshots"] = [str(first)]
            state["reference"] = str(first)  # pilnuje, czy gra 1 na 1 nie słabnie
            env.set_opponents(opponents_for(state))
        (run_dir / "settings.json").write_text(json.dumps(vars(args), indent=2))

    csv_path = run_dir / "progress.csv"
    if not csv_path.exists():
        with open(csv_path, "w", newline="") as file:
            csv.writer(file).writerow(FIELDS)
    # Wznawiane podejście mogło zacząć ze starszym, krótszym zestawem kolumn.
    with open(csv_path, newline="") as file:
        columns = next(csv.reader(file))

    # Ctrl+C albo zwykłe zatrzymanie procesu: kończymy rundę i zapisujemy model.
    stopping = []
    for name in (signal.SIGINT, signal.SIGTERM):
        signal.signal(name, lambda *_: stopping.append(True))

    minutes_before = state["minutes"]
    start = time.time()
    while (time.time() - start) / 60 < args.minutes and not stopping:
        # Trening w kawałkach po ok. eval_minutes
        chunk_start = time.time()
        steps_before = model.num_timesteps
        while (time.time() - chunk_start) / 60 < args.eval_minutes and not stopping:
            set_schedule(model, args, (time.time() - start) / 60 / args.minutes)
            model.learn(args.steps * args.envs, reset_num_timesteps=False)
        speed = (model.num_timesteps - steps_before) / (time.time() - chunk_start)

        # Zapis wersji, ocena i ewentualna zmiana fazy
        steps = model.num_timesteps
        snapshot = model_dir / f"step{steps:010d}.npz"
        export_model(model, snapshot, sort_colors)
        state["snapshots"].append(str(snapshot))
        # Ocena na ziarnach innych niż w treningu, co ocenę te same partie
        row = {"steps": steps, "phase": PHASES[state["phase"]]}
        if state["big_tables"]:
            row["phase"] = table_name
        for column, bots in evaluation_matches(state):
            names = [str(snapshot), *bots]
            # Trening w tym czasie stoi, więc ocena może zająć te same rdzenie.
            wins, _ = play_match(names, args.eval_games, seed=500_000, processes=args.processes)
            row[column] = wins[0] / args.eval_games
        logged = model.logger.name_to_value
        row["entropy"] = round(-float(logged.get("train/entropy_loss", 0.0)), 3)
        row["explained_variance"] = round(float(logged.get("train/explained_variance", 0.0)), 3)
        state["minutes"] = minutes_before + (time.time() - start) / 60
        row["minutes"] = round(state["minutes"], 1)

        score = score_of(row, state)
        if score > state["best"]:
            state["best"] = score
            export_model(model, model_dir / "best.npz", sort_colors)
        state["phase"] = next_phase(row, state)
        env.set_opponents(opponents_for(state, args.rivals, args.hunter))
        if state["big_tables"]:
            table_name, tables = tables_for(state["minutes"], args.stage_minutes)
            env.set_tables(tables)

        # Najpierw plik tymczasowy, żeby przerwanie nie zepsuło ostatniego zapisu
        model.save(model_dir / "latest_tmp.zip")
        (model_dir / "latest_tmp.zip").replace(model_dir / "latest.zip")
        (model_dir / "state.json").write_text(json.dumps(state, indent=1))
        with open(csv_path, "a", newline="") as file:
            csv.DictWriter(file, columns, extrasaction="ignore").writerow(row)
        plot_progress(csv_path, run_dir / "progress.png")
        print(row, f"kroków/s: {speed:.0f}", flush=True)
    env.close()


if __name__ == "__main__":
    main()
