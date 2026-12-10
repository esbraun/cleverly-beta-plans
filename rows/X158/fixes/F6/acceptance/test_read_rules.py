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
