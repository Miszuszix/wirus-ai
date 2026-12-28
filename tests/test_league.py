"""Liga: w puli są tylko bot losowy i sieci, nigdy bot regułowy."""

import json

import pytest

from wirus.rl.league import league_opponents, rival_snapshots, spread


def names(count, prefix="own"):
    return [f"{prefix}{i}.npz" for i in range(count)]


def test_first_phase_is_only_random_bot():
    assert league_opponents(0, names(3), [names(3, "r")]) == [("random", 1.0)]


@pytest.mark.parametrize("own", [1, 2, 7, 40])
@pytest.mark.parametrize("rivals", [[], [names(1, "a")], [names(30, "a"), names(5, "b")]])
def test_pool_has_only_networks(own, rivals):
    pool = league_opponents(2, names(own), rivals)
    assert all(name.startswith("sample:") for name, _ in pool)
    assert sum(weight for _, weight in pool) == pytest.approx(1.0)
    assert pool[0][0] == f"sample:own{own - 1}.npz"  # najnowsza wersja
    for rival, prefix in zip(rivals, "ab"):
        share = sum(weight for name, weight in pool if name.startswith(f"sample:{prefix}"))
        assert share == pytest.approx(0.40 / len(rivals))
        assert any(name == f"sample:{rival[-1]}" for name, _ in pool)


def test_spread_takes_newer_half():
    assert spread(names(1), 8) == names(1)
    chosen = spread(names(40), 8)
    assert len(set(chosen)) == 8
    assert chosen[0] == "own20.npz" and chosen[-1] == "own39.npz"


def test_rival_snapshots(tmp_path):
    (tmp_path / "x").mkdir()
    (tmp_path / "x" / "state.json").write_text(json.dumps({"snapshots": names(2)}))
    assert rival_snapshots(["x"], tmp_path) == [names(2)]


def test_hunter_plays_only_newest_rivals():
    rivals = [names(3, "a"), names(5, "b")]
    pool = league_opponents(2, names(9), rivals, hunter=True)
    assert pool == [("sample:a2.npz", 0.5), ("sample:b4.npz", 0.5)]
    assert league_opponents(0, names(1), rivals, hunter=True) == [("random", 1.0)]
