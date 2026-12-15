"""X158 A1: the reader's declared decision rules on constructed inputs (fast)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pytest  # noqa: E402

import read as R  # noqa: E402

T, N, I, C = "tail-attributed", "not tail-attributed", "inconclusive", "conflicting"


@pytest.mark.parametrize("d,ds,expected", [
    (0.06, 0.07, T), (0.06, 0.04, T), (0.06, 0.01, C),
    (0.03, 0.07, T), (0.03, 0.04, I), (0.03, 0.01, N),
    (0.01, 0.07, C), (0.01, 0.04, N), (0.01, 0.01, N),
    (0.05, 0.06, T), (0.02, 0.02, I), (-0.03, -0.05, N),
])
def test_tail_pair_nine_cases(d, ds, expected):
    assert R.pair_outcome(d, ds) == expected
    assert R.pair_outcome(d, ds, enough=False) == I


@pytest.mark.parametrize("outs,expected", [
    ([N, N], "no tail-specific gap shown"),
    ([N, I], "no tail-specific gap shown"),
    ([I, I], "inconclusive"),
    ([T, T], "finding"), ([T, N], "finding"), ([C, I], "finding"), ([C, C], "finding"),
])
def test_tail_reading_across_pairs(outs, expected):
    assert R.tail_reading(outs).startswith(expected)


@pytest.mark.parametrize("outs,expected", [
    (["general", "general"], "general"),
    (["not general", "not general"], "not general"),
    (["inconclusive", "inconclusive"], "inconclusive"),
    (["not general", "inconclusive"], "mixed (not general + inconclusive) -> no general"),
    (["general", "inconclusive"], "mixed (general + inconclusive) -> general defect"),
    (["general", "not general"], "mixed (general + not general) -> general defect"),
])
def test_band_reading(outs, expected):
    assert R.band_reading(outs).startswith(expected)


def test_classify_thresholds():
    assert R.classify(0.05, 0.05, 0.02, "y", "n") == "y"
    assert R.classify(0.0199, 0.05, 0.02, "y", "n") == "n"
    assert R.classify(0.02, 0.05, 0.02, "y", "n") == "inconclusive"
