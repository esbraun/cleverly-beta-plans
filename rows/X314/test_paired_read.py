"""Tiny fixed examples only. Run python -B test_paired_read.py."""

from dataclasses import replace
import json
from math import log, sqrt
import unittest

from paired_read import Report, read_pair


def example(n):
    # Alternating points, unit B, inclusive coverage at both endpoints.
    p = [-.1, .1] * (n // 2)
    return Report(p, [.1 * sqrt(n / (n - 1))] * n,
                  [-.2, 0.] * (n // 2), [0., .2] * (n // 2))


def read(x, y, **kwargs):
    n = len(y.point)
    args = dict(mask=[True] * n, min_keys=n, truth=0., target="ATE",
                indices=[list(range(n)), list(reversed(range(n)))])
    return read_pair(x, y, **(args | kwargs))


class TestPair(unittest.TestCase):
    def test_fixed_discordance(self):
        ref = example(44)
        indices = [list(range(44)), [0, 0, 0, *range(3, 44)]]
        same = read(ref, ref, indices=indices)
        json.dumps(same, allow_nan=False)
        self.assertTrue(same["paired_ok"] and same["gross_ok"])
        self.assertEqual(same["contrasts"]["H"]["ci"], [0, 0])
        self.assertEqual(same["contrasts"]["rms"]["ci"], [1, 1])
        self.assertAlmostEqual(same["discordance"]["either"]["ci"][1],
                               1 - .005 ** (1 / 44))
        miss = replace(ref, upper=[-.01, *ref.upper[1:]])
        changed = read(miss, ref, indices=indices)
        self.assertEqual(changed["discordance"]["y_only"]["offsets"], [0])
        self.assertEqual(changed["discordance"]["x_only"]["count"], 0)
        h = changed["contrasts"]["H"]
        self.assertTrue(h["observed_ok"])
        self.assertAlmostEqual(h["ci"][0], -2.99 / 44)
        self.assertFalse(h["interval_ok"])
        self.assertFalse(changed["paired_ok"])

    def test_fixed_benchmark(self):
        ref = example(10)
        for factor in (.70, 1.40):
            distorted = replace(ref, se=[factor * s for s in ref.se])
            common = read(distorted, distorted)
            self.assertTrue(common["paired_ok"])
            self.assertFalse(common["gross_ok"])
            result = read(distorted, ref)
            for name in ("mean", "median", "rms"):
                self.assertAlmostEqual(result["contrasts"][name]["value"], factor)
                self.assertFalse(result["contrasts"][name]["observed_ok"])
                self.assertFalse(result["contrasts"][name]["interval_ok"])
        drop = replace(ref, upper=[-.01, *ref.upper[1:]])
        self.assertTrue(read(drop, drop)["paired_ok"])
        self.assertFalse(read(drop, ref)["paired_ok"])
        self.assertFalse(read(drop, ref)["contrasts"]["H"]["observed_ok"])

    def test_arm_transform_and_separate_sds(self):
        x = Report([.25, .5, .75], [.1875, .25, .1875], [0.] * 3, [1.] * 3)
        y = replace(x, point=[.1, .5, .9], se=[.09, .25, .09])
        for target in ("EY0", "EY1"):
            result = read(x, y, truth=.5, target=target)
            self.assertAlmostEqual(result["inference"]["x"]["sd"], log(3))
            self.assertAlmostEqual(result["inference"]["y"]["sd"], log(9))
            self.assertAlmostEqual(result["original"]["x"]["sd"], .25)
            self.assertAlmostEqual(result["original"]["x"]["B"]["median"], .75)
            for name in ("mean", "median", "rms"):
                self.assertAlmostEqual(result["contrasts"][name]["value"], 2)

    def test_reselect_mask_and_recompute(self):
        ref = example(6)
        x = replace(ref, se=[.3, .1, .1, .1, .1, .1],
                    point=[-.2, .1, -.1, .1, -.1, .1])
        y = replace(ref, se=[.1] * 6)
        result = read(x, y, mask=[True] * 3 + [False] * 3, min_keys=3,
                      indices=[[0, 1, 3, 4, 5, 5], [1, 2, 1, 2, 4, 5]])
        # Selected sets (0,1), (1,2,1,2). Mean SE ratios 2,1 and SD ratios 1.5,1.
        self.assertAlmostEqual(result["contrasts"]["mean"]["ci"][1], 1 + .995 / 3)
        self.assertAlmostEqual(result["contrasts"]["median"]["value"], 2 / sqrt(7))
        self.assertAlmostEqual(result["bootstrap_sd"]["log_sd_ratio"], log(1.5) / sqrt(2))
        self.assertAlmostEqual(result["bootstrap_sd"]["log_se_ratio"]["mean"],
                               log(2) / sqrt(2))
        self.assertEqual(result["original"]["new_tail"]["offsets"], [0])
        self.assertAlmostEqual(result["original"]["x"]["se_summary"]["rms"],
                               sqrt(.11 / 3))

    def test_full_panel_point_support_and_interval_alignment(self):
        ref = example(10)
        shifted = replace(ref, point=[p + 2 for p in ref.point])
        with self.assertRaisesRegex(ValueError, r"x invalid ATE point at offsets \[0, 1, .*9\]"):
            read(shifted, ref)
        masked = dict(mask=[True] * 9 + [False], min_keys=9)
        low = replace(ref, point=[*ref.point[:-1], -1.1], lower=[*ref.lower[:-1], -1.2])
        with self.assertRaisesRegex(ValueError, r"y invalid ATE point at offsets \[9\]"):
            read(ref, low, **masked)
        swapped = replace(ref, lower=ref.lower[::-1], upper=ref.upper[::-1])
        with self.assertRaisesRegex(ValueError, r"x point outside interval at offsets \[0, 1, .*9\]"):
            read(swapped, ref, **masked)
        edges = replace(ref, point=[-1., 1.] * 5, lower=[-1.] * 10, upper=[1.] * 10)
        self.assertTrue(read(edges, edges)["paired_ok"])

    def test_invalid_never_dropped(self):
        ref = example(4)
        for bad in (replace(ref, point=ref.point[:-1]), replace(ref, se=[1, 1, 1, 0]),
                    replace(ref, lower=[0, 0, 0, .3]),
                    replace(ref, upper=[0, 1, 1, float("nan")])):
            with self.assertRaises(ValueError):
                read(bad, ref, mask=[True, True, False, False], min_keys=2)
        for bad_args in (dict(mask=[False] * 4), dict(mask=[True] * 3 + [False]),
                         dict(indices=[[0, 1, 2, 3], [0, 1, 2, -1]]),
                         dict(indices=[[0, 1], [1, 2]]), dict(target="EY0", truth=.5)):
            with self.assertRaises(ValueError):
                read(ref, ref, **bad_args)
        for row in ([2, 3, 2, 3], [0, 3, 2, 3], [1, 1, 1, 3]):
            with self.assertRaisesRegex(ValueError, "resample 1"):
                read(ref, ref, indices=[[0, 1, 2, 3], row],
                     mask=[True, True, False, False], min_keys=2)


if __name__ == "__main__":
    unittest.main()
