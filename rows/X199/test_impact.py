"""Synthetic controls only. Run from the library checkout."""

from collections import Counter
from unittest.mock import patch

import impact
import numpy as np
import pytest


def test_disappearing_additive_zero_pattern():
    u = impact.Unit("few", "synthetic", "additive", 6, 1, ((2, 11, False),))
    zero = np.array([1, 1, 0, 0, 0, 0], dtype=bool)
    ok = np.array([0, 1, 0, 1, 0, 1])
    lost = np.array([0, 0, 1, 1, 0, 1])
    with (
        patch.object(impact, "candidates", return_value=range(33)),
        patch.object(impact, "regular", side_effect=[ok] * 32 + [lost]),
        pytest.raises(ValueError, match="loss"),
    ):
        impact.folds(u, None, 99, [zero], Counter())


def test_capacity_and_zero():
    u = impact.Unit("base", "synthetic", "H", 5, 1, ((2, 1, False),))
    stats = Counter()
    with (
        patch.object(impact, "candidates", return_value=[1]),
        patch.object(impact, "regular", return_value=np.array([0, 0, 0, 1, 1])),
    ):
        impact.folds(u, None, 99, [np.arange(5) < 4], stats)
        assert stats["capacity"] == 1
        with pytest.raises(ValueError, match="loss"):
            impact.folds(u, None, 99, [np.arange(5) < 3], stats)


def test_legacy_information_and_singular():
    stats = Counter()
    cells = np.array([[1, 0], [1, 1]])
    impact.information(cells, np.array([[0, 32], [1, 2]]), stats, decision=False)
    assert stats["helper"] == 1
    impact.information(np.ones((1, 1)), np.array([[10, 10]]), stats)
    assert stats["exact"] == 1


def test_changed_helper_or_decision():
    from cleverly.longitudinal import structural as s

    cells = np.ones((1, 1))
    counts = np.array([[9, 9]])
    with (
        patch.object(s, "_cell_information", return_value=(4.500000000000001, 0, 1)),
        pytest.raises(ValueError, match="helper"),
    ):
        impact.information(cells, counts, Counter())
    with (
        patch.object(s, "_cell_measure", side_effect=[(4.5, 0, 1), (5, 0, 1)]),
        pytest.raises(ValueError, match="floor"),
    ):
        impact.information(cells, counts, Counter())


def test_seed_pool():
    # Synthetic seed, no study draw or split.
    seeds = impact.candidates(2, 11, 834728, False)
    assert len(seeds) == len(set(seeds)) == 33


@pytest.mark.parametrize("package", ["scipy", "sklearn", "pyarrow"])
def test_resume_version(tmp_path, package):
    import json
    from importlib import import_module

    module = import_module(package)
    unit = impact.Unit("few", "synthetic", "additive", 6, 1)
    with (
        patch.object(impact, "six", return_value=[unit]),
        patch.object(impact, "structural", return_value=[]),
        patch.object(impact, "ProcessPoolExecutor") as executor,
    ):
        pool = executor.return_value.__enter__.return_value
        pool.map.side_effect = lambda _, tasks: [Counter(draws=1) for task in tasks]
        impact.audit(tmp_path, 1, "HEAD")
        impact.audit(tmp_path, 1, "HEAD")
        assert pool.map.call_args.args[1] == []
        with (
            patch.object(module, "__version__", "changed"),
            pytest.raises(ValueError, match="checkpoint drift"),
        ):
            impact.audit(tmp_path, 1, "HEAD")
        summary = json.loads((tmp_path / "summary.json").read_text())
        assert summary["environment"][package] == module.__version__
