"""Wykres postępów uczenia z pliku progress.csv.

Użycie: uv run python -m wirus.rl.plot runs/<nazwa>/progress.csv
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # rysowanie do pliku, bez okna
import matplotlib.pyplot as plt  # noqa: E402


def plot_progress(csv_path, png_path):
    with open(csv_path, newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        return
    steps = [int(row["steps"]) / 1e6 for row in rows]

    figure, axis = plt.subplots(figsize=(9, 5))
    axis.plot(steps, [100 * float(r["vs_random"]) for r in rows], label="z botem losowym")
    if rows[-1]["vs_rules"]:
        axis.plot(steps, [100 * float(r["vs_rules"]) for r in rows], label="z botem regułowym")
    if rows[-1].get("vs_start"):
        values = [100 * float(r["vs_start"]) for r in rows]
        axis.plot(steps, values, label="z modelem do porównań")
    for n in range(3, 7):
        if rows[-1].get(f"rules_{n}"):
            values = [100 * float(r[f"rules_{n}"]) for r in rows]
            label = f"{n} graczy, reszta regułowi (równa gra: {100 / n:.0f}%)"
            axis.plot(steps, values, label=label)
        if rows[-1].get(f"old_{n}"):
            values = [100 * float(r[f"old_{n}"]) for r in rows]
            label = f"{n} graczy, reszta to model do porównań"
            axis.plot(steps, values, linestyle=":", label=label)
    axis.axhline(50, color="gray", linewidth=1, linestyle="--", label="równa gra 1 na 1 (50%)")

    # Pionowa kreska tam, gdzie zmieniła się faza curriculum
    height = 2
    for before, now, step in zip(rows, rows[1:], steps[1:]):
        if before["phase"] != now["phase"]:
            axis.axvline(step, color="lightgray", linewidth=1)
            axis.text(step, height, " faza: " + now["phase"], color="gray")
            height += 5  # następny podpis wyżej, żeby na siebie nie nachodziły

    axis.set_ylim(0, 104)
    axis.set_xlabel("kroki treningu (miliony)")
    axis.set_ylabel("wygrane partie (%)")
    axis.set_title("Postępy uczenia")
    # Legenda pod wykresem, żeby nie zasłaniała linii
    axis.legend(fontsize="small", loc="upper center", bbox_to_anchor=(0.5, -0.12), ncols=2)
    axis.grid(alpha=0.3)
    figure.tight_layout()
    figure.savefig(png_path, dpi=120)
    plt.close(figure)


if __name__ == "__main__":
    source = Path(sys.argv[1])
    plot_progress(source, source.with_name("progress.png"))
    print(source.with_name("progress.png"))
