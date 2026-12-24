"""Fixed arithmetic controls only. Run python -B test_former_read.py."""

import math
import unittest

from former_read import FormerPath


def binary(entry, bounds=None, **kwargs):
    return FormerPath([entry], [1], (0, 1), (.01, .99), bounds=bounds, **kwargs)


def group(records, arm=1, name="all", code=None):
    return next(g for g in records if (g["arm"], g["group"], g["stratum"]) == (arm, name, code))


class FormerControls(unittest.TestCase):
    def test_frozen_witnesses(self):
        for p, factor, wall, bounds, ratio in (
            (.01, 4, .03 / 1.02, (.005, .025), 4 / 1.03),
            (.1, 9, .25, (.05, .2), 5),
        ):
            path = binary(p)
            auto = path.read([p], [math.log(factor)])
            self.assertEqual((auto["increment_hit"], auto["ratio_hit"], auto["both"]), (False, True, False))
            self.assertAlmostEqual(group(auto["groups"])["R"], ratio)
            for substituted in (wall, p + .5 * (wall - p)):
                self.assertIsNone(group(path.groups([substituted]))["failure"])
            explicit = binary(p, bounds).read([p], [math.log(factor)])
            self.assertEqual((explicit["increment_hit"], explicit["ratio_hit"]), (True, False))
            self.assertEqual(group(explicit["groups"])["R"], bounds[1] / p)
            self.assertEqual(group(explicit["groups"], 0)["expected_mass"], 1 - bounds[1])

    def test_both_and_increment_boundary(self):
        path = binary(.03125, (.01, .125))
        for delta, hit, equal in [(math.log(3), False, 1), (math.nextafter(math.log(3), math.inf), True, 0)]:
            read = path.read([.125], [delta])
            self.assertEqual((read["increment_hit"], read["ratio_hit"], read["both"]), (hit, True, hit))
            self.assertEqual(read["increment_equal"], equal)
            self.assertEqual(read["increment_exceeded"], int(hit))
            self.assertEqual(group(read["groups"])["failure"], "treatment_ratio_high")

    def test_complement_and_exact_identity(self):
        read = binary(.875).read([.96875], [0])
        self.assertEqual(group(read["groups"], 0)["failure"], "treatment_ratio_low")
        self.assertIsNone(group(read["groups"])["failure"])
        read = binary(.01, (.01, .99)).read([.01], [0])
        self.assertEqual(read["clipped"], 0)
        self.assertEqual(group(read["groups"])["R"], 1)
        self.assertFalse(read["ratio_hit"])

    def test_equality_and_indistinguishable_printed_ratios(self):
        tiny = math.ulp(0.)
        for p, q, direction, outside, inside in (
            (.125, .375, "high", .5, .25), (.375, .125, "low", .0625, .25)
        ):
            path = FormerPath([p, p], [1, tiny], (0, 1), None, bounds=None)
            for last, equality, failure in (
                (q, direction, None), (outside, None, "treatment_ratio_" + direction), (inside, None, None)
            ):
                record = group(path.read([q, last], [0, 0])["groups"])
                self.assertEqual(record["R"], q / p)
                self.assertEqual((record["equality"], record["failure"]), (equality, failure))

    def test_entry_groups_exact_cutoff_ties_and_empty_strata(self):
        path = FormerPath([.125, .25, .25, .5], [1, 1, 2, math.ulp(0.)],
                          (0, 1), (.125, .875), bounds=None, strata=[0, 0, 0, 1],
                          n_strata=3, treatment=[1, 0, 1, 1])
        result = path.read([.5, .25, .25, .5], [0]*4)
        records = result["groups"]
        self.assertEqual(len(records), 64)
        self.assertEqual(group(records, 1, "q25", 0)["n"], 1)
        tied = group(records, 1, "q25")
        self.assertEqual((tied["n"], tied["arm_count"], tied["observed_mass"]), (3, 2, 3))
        self.assertEqual(group(records, 1, "reference_lower")["failure"], "treatment_ratio_high")
        self.assertEqual(group(records, 1, "all", 1)["R"], 1)
        self.assertEqual(group(records, 1, "all", 2)["unavailable"], "zero_mass")
        self.assertIsNone(result["unavailable"])

    def test_missing_and_saturated(self):
        path = binary(.5)
        for kwargs, reason in (
            (dict(reached=False), "unreached"), ({}, "unformed_proposal"),
            (dict(unavailable="zero_fraction"), "zero_fraction"),
            (dict(incoming=[.5], increment=[math.inf]), "nonfinite_increment"),
            (dict(incoming=[math.nan], increment=[0]), "invalid_incoming"),
        ):
            result = path.read(**kwargs)
            self.assertEqual(result["reached"], reason != "unreached")
            self.assertIsNone(result["increment_hit"])
            self.assertIsNone(result["ratio_hit"])
            self.assertEqual(group(result["groups"])["unavailable"], reason)
        result = path.read([.5], [1000])
        self.assertEqual(result["unavailable"], "saturated_proposal")
        self.assertIsNone(result["ratio_hit"])
        self.assertFalse(result["increment_hit"])
        explicit = binary(.5, (.1, .9)).read([.5], [1000])
        self.assertTrue(explicit["both"])

    def test_independent_arm_columns(self):
        path = FormerPath([[.125, .5, .25]], [1], (2, 3, 4), None, bounds=None)
        result = path.read([[.5, .5, .25]], [[0, 0, 0]])
        self.assertEqual([group(result["groups"], j)["R"] for j in (2, 3, 4)], [4, 1, 1])
        with self.assertRaises(ValueError):
            path.read([.5], [0])


if __name__ == "__main__":
    unittest.main()
