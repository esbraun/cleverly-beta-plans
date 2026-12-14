"""Unit checks of read.py's band merge and clustered MCSE.  python -m pytest test_read_rules.py"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import read  # noqa: E402


def arr(kish, R=None):
    kish = np.asarray(kish, dtype=float)
    n = kish.size
    return dict(rep=np.arange(n) % (R or n), kish=kish, ct=np.ones(n, bool),
                below=np.zeros(n, bool), above=np.zeros(n, bool), R=R or n)


def test_thin_band_merges_up_and_never_below_floor():
    k = [50] * 5000 + [65] * 100 + [90] * 1000 + [150] * 1000 + [300] * 1000
    assert read.merged_bands(arr(k), 60) == [(60, 120), (120, 200), (200, np.inf)]


def test_thin_top_band_merges_down():
    k = [65] * 1000 + [90] * 1000 + [150] * 1000 + [300] * 10
    assert read.merged_bands(arr(k), 60) == [(60, 80), (80, 120), (120, np.inf)]


def test_floor_between_edges_starts_a_band():
    k = [70] * 1000 + [90] * 1000
    assert read.merged_bands(arr(k), 70)[0][0] == 70


def test_all_thin_gives_one_band():
    assert read.merged_bands(arr([65] * 10 + [300] * 10), 60) == [(60, np.inf)]


def test_clustered_reduces_to_binomial_for_one_row_per_replicate():
    rng = np.random.default_rng(1)
    c = (rng.random(5000) < 0.93).astype(float)
    p, se = read.clustered(c, np.ones_like(c))
    assert abs(se - np.sqrt(p * (1 - p) / c.size)) < 1e-4


def test_clustered_widens_under_within_replicate_correlation():
    rng = np.random.default_rng(2)
    one = (rng.random(4000) < 0.93).astype(float)
    p, se = read.clustered(3 * one, 3 * np.ones_like(one))  # three identical rows per replicate
    assert se > 1.5 * np.sqrt(p * (1 - p) / (3 * one.size))


def _fake_cell(name, kish, covered, seeds):
    from read import CellData
    fits = []
    for sd, k, c in zip(seeds, kish, covered):
        T = 0.5
        lo, hi = (0.4, 0.6) if c else (0.55, 0.65)
        fits.append(dict(seed=int(sd), rows=[dict(h=0.8, a0=2.5, stratum=None, T=T, lo=lo,
                                                  hi=hi, kish=float(k), label="supported")]))
    return CellData(name, fits, [])


def test_band_rule_pools_by_seed_and_skips_reading_only():
    from read import band_rule
    rng = np.random.default_rng(1)
    seeds = np.arange(4000)
    good = _fake_cell("alarm-a-2000", np.full(4000, 100.0), rng.random(4000) < 0.95, seeds)
    lin = _fake_cell("alarm-a-lin", np.full(4000, 100.0), np.zeros(4000, bool), seeds)
    out, bad = band_rule({"alarm-a-2000": good, "alarm-a-lin": lin}, 60.0, "test")
    assert out == "pass", bad


def test_band_rule_no_fits_above_floor_is_inconclusive():
    from read import band_rule
    cd = _fake_cell("alarm-a-2000", np.full(1000, 40.0), np.ones(1000, bool), np.arange(1000))
    out, bad = band_rule({"alarm-a-2000": cd}, 60.0, "test")
    assert out.startswith("inconclusive") and any("no fits" in b for b in bad)


def test_band_rule_pooled_shortfall_fails():
    from read import band_rule
    rng = np.random.default_rng(2)
    cd = _fake_cell("alarm-a-2000", np.full(20000, 100.0), rng.random(20000) < 0.92,
                    np.arange(20000))
    out, bad = band_rule({"alarm-a-2000": cd}, 60.0, "test")
    assert out == "fails" and any(b.startswith("pooled") for b in bad)
