"""Liga: kilka sieci uczonych od zera, które grają same ze sobą i między sobą.

Przeciwnikami są tylko bot losowy (na sam początek) i inne sieci. Bota
regułowego celowo tu nie ma: ma ręcznie pisane reguły, a sieć ma sama
odkryć, jak grać. Służy wyłącznie do oceny.
"""

import json
from pathlib import Path

OWN_POOL = 8  # ile własnych starszych wersji gra w puli
RIVAL_POOL = 4  # ile wersji każdego rywala


def spread(snapshots, count):
    """Najwyżej count wersji, równo rozłożonych po nowszej połowie listy.

    Pierwsze wersje grają prawie losowo, więc partie z nimi niewiele uczą.
    Najnowsza wersja jest w wyniku zawsze.
    """
    newer = snapshots[len(snapshots) // 2 :]
    if len(newer) <= count:
        return list(newer)
    last = len(newer) - 1
    return [newer[round(i * last / (count - 1))] for i in range(count)]


def rival_snapshots(names, models_dir="models"):
    """Zapisane wersje innych sieci: jedna lista na każdego rywala."""
    result = []
    for name in names:
        state = json.loads((Path(models_dir) / name / "state.json").read_text())
        result.append(state["snapshots"])
    return result


def league_opponents(phase, snapshots, rivals=(), hunter=False):
    """Pula przeciwników: pary (bot, waga). Faza 0 to bot losowy.

    snapshots: własne wersje od najstarszej, rivals: takie same listy innych sieci.
    hunter: łowca, czyli sieć, która gra wyłącznie z najnowszymi wersjami rywali.
    Uczy się ich ogrywać, więc sam znajduje ich słabe strony.
    """
    if phase == 0:
        return [("random", 1.0)]
    if hunter:
        return [(f"sample:{rival[-1]}", 1.0 / len(rivals)) for rival in rivals]
    # Bez rywali połowa partii jest z najnowszą wersją, połowa ze starszymi.
    # Z rywalami 40% partii jest z innymi sieciami, po równo z każdą.
    newest, older, others = (0.35, 0.25, 0.40) if rivals else (0.5, 0.5, 0.0)
    own = spread(snapshots, OWN_POOL)
    pool = [(f"sample:{own[-1]}", newest)]
    pool += [(f"sample:{path}", older / len(own)) for path in own]
    for rival in rivals:
        versions = spread(rival, RIVAL_POOL)
        pool += [(f"sample:{path}", others / len(rivals) / len(versions)) for path in versions]
    return pool
