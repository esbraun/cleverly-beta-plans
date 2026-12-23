"""No library imports, learner fits or simulations. Exercise the declaration gates."""

import math
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import benchmark as b


class Design(unittest.TestCase):
    def test_order_and_size(self):
        jobs = list(b.schedule("full"))
        smoke = list(b.schedule("smoke"))
        self.assertEqual(smoke, jobs[:15])
        self.assertEqual(len({job["name"] for job in jobs}), 29)
        self.assertEqual(
            jobs[0],
            {
                "name": "H2",
                "revision": "base",
                "mode": "profile",
                "n": 10000,
                "planted": False,
                "reps": 1,
            },
        )
        for block, reps in [(smoke[1:], 2), (jobs[15:], 4)]:
            self.assertEqual(
                [job["revision"] for job in block], ["base"] * 4 + ["candidate"] * 10
            )
            for job in block:
                self.assertEqual(job["reps"], reps)
                self.assertEqual(
                    job["n"], 2000 if reps == 2 else 10000 if job["planted"] else 100000
                )
            for planted in (True, False):
                self.assertEqual(
                    [job["mode"] for job in block if job["planted"] == planted],
                    ["default", "no_refits"] * 2 + ["deferred", "preview", "recovery"],
                )

    def test_planted_miss_bound(self):
        # See declaration. Replays use the same random variables.
        bound = 0.0
        for n in (2000, 10000):
            observed = math.exp(-2 * n * 0.1**2)
            simulated = 2000 * 2 * 2 * math.exp(-n * 0.19**2)
            bound += observed + simulated
        self.assertLess(bound, 1e-16)
        self.assertLess(1 / 2001, 0.05 / 5)

    def test_generic_warning_is_insufficient(self):
        tests = [
            {
                "tested": True,
                "name": str(p),
                "reference": "redraw",
                "groups": [{"n": 2000, "lower": p, "upper": p}],
                "exceedances": 0,
                "draws": 2000,
                "p_value": 1 / 2001,
                "finding": True,
            }
            for p in (0.8, 0.2)
        ]
        report = {
            "attention": [[b.NUISANCE, "warning"]],
            "answer": {
                "codes": ["inverse_weight_finding"],
                "reading": {
                    "seed": 402,
                    "reference": "redraw",
                    "draws": 2000,
                    "tests": tests,
                },
            },
        }
        b.check_full(report, 2000, True)
        report["answer"]["codes"] = ["unrelated"]
        with self.assertRaises(ValueError):
            b.check_full(report, 2000, True)

    def test_deferred_preserves_other_checks(self):
        warning = ["score_equations", "warning"]
        full = {
            "attention": [warning],
            "omissions": [],
            "sensitivity": [],
            "validation": [warning, [b.NUISANCE, "passed"]],
            "diagnostics": [[b.NUISANCE, "passed"]],
        }
        skip = [b.NUISANCE, "deferred"]
        deferred = {
            "attention": [warning],
            "omissions": [skip],
            "sensitivity": [],
            "validation": [warning, skip],
            "diagnostics": [skip],
            "passed": False,
            "answer": None,
        }
        job = {"mode": "deferred", "n": 2000, "planted": True}
        empty = {"fits": {"Q": [], "G": []}, "calls": []}
        row = {
            "ate": 0.5,
            "reports": {"first": deferred, "cached": deferred},
            "phases": {
                "fit": {"fits": {"Q": [1000] * 2, "G": [1000] * 2}, "calls": []},
                "first": empty,
                "cached": deepcopy(empty),
            },
        }
        baseline = {"ate": 0.5, "reports": {"first": full}}
        b.check_row(row, baseline, job)
        for key in ("attention", "diagnostics", "omissions"):
            bad = deepcopy(deferred)
            bad[key] = []
            with self.assertRaises(ValueError):
                b.check_deferred(bad, full)
        empty["calls"].append({"kind": b.DRAW, "rows": 2000, "draws": 2000})
        with self.assertRaises(ValueError):
            b.check_row(row, baseline, job)

    def test_nonfinite_estimate_blocks_resume(self):
        job = {"name": "fixture"}
        pins = {"driver": "fixture"}
        completed = {"ate": 0.5}

        def inject(job, state, save, baseline):
            state["rows"].append(completed)
            save(state)
            row = {}
            state["rows"].append(row)
            if corrupt:
                row["bad_metric"] = math.nan
            row["ate"] = b.checked_estimate(value)

        for value, corrupt in ((math.nan, False), (math.inf, False), (-math.inf, True)):
            with self.subTest(value=value), TemporaryDirectory() as directory:
                out = Path(directory)
                final = out / "fixture.json"
                partial = out / "fixture.partial.json"
                with (
                    patch.object(b, "measure", inject),
                    self.assertRaisesRegex(ValueError, "invalid estimate"),
                ):
                    b.worker(job, pins, out)
                self.assertFalse(final.exists())
                saved = b.read(partial)
                self.assertEqual(
                    saved["error"], f"ValueError: invalid estimate {value!r}"
                )
                self.assertEqual(
                    saved["rows"], [completed] if corrupt else [completed, {}]
                )
                with self.assertRaisesRegex(ValueError, "stop for diagnosis"):
                    b.archive_interruption(final, pins)
                self.assertEqual(b.read(partial), saved)

    def test_comparison(self):
        b.same([0.0, 0.5], [1e-13, 0.5 + 1e-12])
        for value in ([0.0, 0.500001], [0.0, 1], [0.0, 0.5, 1]):
            with self.assertRaises(ValueError):
                b.same([0.0, 0.5], value)
        with self.assertRaises(ValueError):
            b.same(1, True)


if __name__ == "__main__":
    unittest.main()
