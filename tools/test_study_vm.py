"""Offline checks for placement and aggregate VM reservations."""
import unittest

from study_vm import reserve, wave


class StudyVMTest(unittest.TestCase):
    def test_waves_keep_driver_indices(self):
        a = wave("row-a", 6, [1, 2, 3, 4])
        b = wave("row-a", 6, [5, 6])
        self.assertEqual(a + b, [f"study-row-a-s{i}-of-6" for i in range(1, 7)])
        self.assertEqual(wave("row-b", 1, None), ["study-row-b-s1-of-1"])

    def test_bad_wave(self):
        for indices in (None, [], [1, 1], [0], [7], [1, 2, 3, 4, 5]):
            with self.subTest(indices=indices), self.assertRaises(ValueError):
                wave("row", 6, indices)
        with self.assertRaises(ValueError):
            wave("../x", 2, None)

    def test_budget_is_for_whole_wave(self):
        names = wave("row", 4, None)
        old = {"previous": {"p": 100}, "current": {"other": 52}}
        new, left = reserve(old, "current", names, 12)
        self.assertEqual(left, 0)
        self.assertEqual(new["previous"], old["previous"])
        self.assertEqual(old["current"], {"other": 52})
        with self.assertRaises(ValueError):
            reserve({"current": {"other": 53}}, "current", names, 12)

    def test_no_duplicate_or_unbounded_launch(self):
        for hours in (0, 13):
            with self.assertRaises(ValueError):
                reserve({}, "current", ["a"], hours)
        with self.assertRaises(ValueError):
            reserve({"current": {"a": 1}}, "current", ["a", "b"], 1)
