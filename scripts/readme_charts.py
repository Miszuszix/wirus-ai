"""Rysuje wykresy do README.md, każdy w wersji jasnej i ciemnej.

Krzywa nauki bierze się z runs/ (poza gitem), a pozostałe liczby są przepisane
z docs/dziennik.md i docs/strategie.md. Po nowych pomiarach popraw je tutaj.

Użycie: uv run python scripts/readme_charts.py
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # rysowanie do pliku, bez okna
import matplotlib.pyplot as plt  # noqa: E402

FOLDER = Path("docs/img")

# Model 1 na 1 uczył się najpierw jako etap5-b, a potem dalej jako etap5-c.
TRAININGS = ["etap5-b", "etap5-c"]

# Liczba graczy -> procent wygranych, gdy reszta stołu to boty regułowe (po 10 000 partii).
TABLES = {2: 71.1, 3: 46.0, 4: 38.4, 5: 32.6, 6: 28.4}

# Czego zabraniamy -> procent wygranych z samym sobą bez zakazu (model najlepszy.npz).
HABITS = [
    ("nie wolno zagrać Błędu lekarskiego", 26.7),
    ("musi kłaść organ, gdy tylko może", 40.6),
    ("nie wolno odrzucać, gdy może położyć organ", 46.7),
    ("musi uodparniać organ, gdy tylko może", 48.3),
    ("nie wolno szczepić przeciwnika", 49.0),
    ("nie wolno dać wirusa na swój organ", 49.1),
]

THEMES = {
    "light": {"back": "#ffffff", "ink": "#191919", "mute": "#666666", "grid": "#e4e4e4",
              "blue": "#257de0", "orange": "#f47230"},
    "dark": {"back": "#0d1117", "ink": "#efefef", "mute": "#9c9c9c", "grid": "#2a3038",
             "blue": "#338ced", "orange": "#e76624"},
}  # fmt: skip


def new_chart(theme, title, subtitle, height):
    figure, axis = plt.subplots(figsize=(8, height), facecolor=theme["back"])
    axis.set_facecolor(theme["back"])
    for side in ("top", "right", "left"):
        axis.spines[side].set_visible(False)
    axis.spines["bottom"].set_color(theme["grid"])
    axis.tick_params(colors=theme["mute"], length=0, labelsize=11)
    axis.set_axisbelow(True)
    figure.text(0.02, 0.97, title, color=theme["ink"], fontsize=15, weight="bold", va="top")
    figure.text(0.02, 0.97 - 0.36 / height, subtitle, color=theme["mute"], fontsize=11, va="top")
    return figure, axis


def percent(value):
    return f"{value:.0f}%"


def draw_learning(theme):
    steps, random_bot, rule_bot = [], [], []
    before = 0  # ile decyzji było we wcześniejszych treningach
    for name in TRAININGS:
        with open(f"runs/{name}/progress.csv", newline="") as file:
            rows = list(csv.DictReader(file))
        for row in rows:
            steps.append((before + int(row["steps"])) / 1e6)
            random_bot.append(100 * float(row["vs_random"]))
            rule_bot.append(100 * float(row["vs_rules"]))
        before += int(rows[-1]["steps"])

    figure, axis = new_chart(
        theme, "Od pierwszych partii do 33 milionów decyzji",
        "Procent wygranych 1 na 1 w kolejnych sprawdzianach w trakcie nauki", 4.6,
    )  # fmt: skip
    axis.grid(axis="y", color=theme["grid"], linewidth=1)
    axis.axhline(50, color=theme["mute"], linewidth=1.5, linestyle=(0, (4, 3)))
    axis.text(steps[-1], 48, "równa gra 50%", color=theme["mute"], fontsize=11, ha="right", va="top")
    series = [(random_bot, "blue", "z botem\nlosowym"), (rule_bot, "orange", "z botem\nregułowym")]
    for values, color, label in series:
        axis.plot(steps, values, color=theme[color], linewidth=2, solid_capstyle="round")
        axis.plot(steps[-1], values[-1], "o", color=theme[color], markersize=9,
                  markeredgecolor=theme["back"], markeredgewidth=2)  # fmt: skip
        axis.text(steps[-1] + 0.7, values[-1], f"{percent(values[-1])} {label}",
                  color=theme["ink"], fontsize=11, va="center")  # fmt: skip
    axis.set_xlim(0, steps[-1] + 0.3)
    axis.set_ylim(0, 103)
    axis.set_yticks([0, 25, 50, 75, 100], ["0", "25%", "50%", "75%", "100%"])
    axis.set_xlabel("miliony decyzji podjętych w treningu", color=theme["mute"], fontsize=11)
    figure.subplots_adjust(left=0.08, right=0.84, top=0.8, bottom=0.13)
    return figure


def draw_tables(theme):
    figure, axis = new_chart(
        theme, "Wygrywa częściej, niż wynikałoby z liczby graczy",
        "Procent wygranych, gdy resztę stołu zajmują boty regułowe", 4.4,
    )  # fmt: skip
    axis.bar(list(TABLES), list(TABLES.values()), width=0.42, color=theme["blue"], label="bot")
    for players, value in TABLES.items():
        text = f"{value:.1f}%".replace(".", ",")
        axis.text(players, value + 1.5, text, color=theme["ink"], fontsize=12, weight="bold", ha="center")
        # Równa gra: przy n graczach każdy wygrywałby 1/n partii.
        label = "gdyby wszyscy grali tak samo" if players == 2 else None
        axis.plot([players - 0.33, players + 0.33], [100 / players] * 2,
                  color=theme["orange"], linewidth=3, label=label)  # fmt: skip
        axis.text(players + 0.36, 100 / players, percent(100 / players), color=theme["mute"], fontsize=10, va="center")
    axis.set_xticks(list(TABLES), [f"{n} graczy" for n in TABLES])
    axis.set_xlim(1.55, 6.65)
    axis.set_ylim(0, 80)
    axis.set_yticks([])  # każdy słupek ma swoją liczbę
    axis.legend(frameon=False, labelcolor=theme["ink"], fontsize=11, loc="upper right")
    figure.subplots_adjust(left=0.02, right=0.98, top=0.8, bottom=0.09)
    return figure


def draw_habits(theme):
    figure, axis = new_chart(
        theme, "Które zwyczaje bota naprawdę są coś warte",
        "Bot gra sam ze sobą, ale jedna strona dostaje zakaz lub nakaz. Procent jej wygranych", 4.2,
    )  # fmt: skip
    names = [name for name, _ in HABITS]
    values = [value for _, value in HABITS]
    axis.barh(names, values, height=0.5, color=theme["blue"])
    axis.invert_yaxis()
    for row, value in enumerate(values):
        text = f"{value:.1f}%".replace(".", ",")
        axis.text(value - 0.8, row, text, color="#ffffff", fontsize=11, weight="bold", ha="right", va="center")
    axis.axvline(50, color=theme["mute"], linewidth=1.5, linestyle=(0, (4, 3)))
    axis.text(53, -0.62, "bez zmian 50%", color=theme["mute"], fontsize=11, ha="right")
    axis.set_xlim(0, 54)
    axis.set_xticks([])
    axis.spines["bottom"].set_visible(False)
    axis.tick_params(axis="y", labelcolor=theme["ink"])
    figure.subplots_adjust(left=0.47, right=0.98, top=0.76, bottom=0.03)
    return figure


def main():
    FOLDER.mkdir(exist_ok=True)
    charts = {"nauka": draw_learning, "stoly": draw_tables, "zwyczaje": draw_habits}
    for name, draw in charts.items():
        for mode, theme in THEMES.items():
            figure = draw(theme)
            figure.savefig(FOLDER / f"{name}-{mode}.png", dpi=200, facecolor=theme["back"])
            plt.close(figure)


if __name__ == "__main__":
    main()
