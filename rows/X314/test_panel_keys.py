"""Offline metadata fixtures only. Run python -B test_panel_keys.py."""

import unittest
from unittest.mock import patch

import panel_keys as pk


CANDIDATE = "68579f9b8f072983fda64a1fa2a3c109cfbe8614"


def fixture(key):
    commits = dict(R=pk.HARNESS, D=pk.DEFAULT, C=CANDIDATE)
    expected = {"shared": {name: f"{i:064x}" for i, name in enumerate(pk.SHARED)}}
    records = []
    for j, role in enumerate(key.roles):
        expected[role] = dict(modules=f"{10+j:064x}", resolved=f"{20+j:064x}")
        records.append(dict(
            role=role, commit=commits[role], cell=key.cell, phase=key.phase, i=key.i, n=key.n,
            harness=pk.HARNESS, probe=None if key.cell in pk.SCENARIOS else pk.PROBE,
            draw_seed=key.draw_seed, fold_seed=key.fold_seed, requested=key.requested,
            digests=expected["shared"] | expected[role], failure="retained",
        ))
    return records, dict(candidate=CANDIDATE, expected=expected)


class Schedule(unittest.TestCase):
    def test_order_and_limits(self):
        self.assertEqual(pk.CELLS, ("M1000", "M2000", "outcome_correct",
                                    "treatment_correct", "both_correct"))
        for j, cell in enumerate(pk.CELLS):
            start = 200 if j < 2 else 800
            keys = pk.panel(cell)
            self.assertEqual([k.i for k in keys], list(range(start, start + 800)))
            diagnostic = pk.panel(cell, "diagnostic")
            self.assertEqual([k.i for k in diagnostic], list(range(200 if j < 2 else 20)))
            self.assertEqual(diagnostic[0].roles, ("R", "D", "C"))
            self.assertEqual(keys[0].roles, ("D", "C"))
        for args in (("M1000", "stress_b01", 0), ("S", "diagnostic", 0),
                     ("M2000", "acceptance", 199), ("M2000", "diagnostic", False),
                     ("both_correct", "acceptance", 799), ("both_correct", "acceptance", 1600)):
            with self.assertRaises(ValueError):
                pk.Key(*args)

    def test_complete_requests_from_pinned_calls(self):
        # e48ebdc75465 fit_probe.job, ordinary sample i=207.
        ordinary = {
            "model": "DRTMLE", "nogate": False,
            "estimands": ["ate", "ey1"], "cross_fit": True, "random_state": 940207,
            "reduced_crossfit": "foldwise", "reduction": "univariate",
            "outcome_learner": {"name": "LogisticRegression", "C": 10000.0, "max_iter": 1000},
            "treatment_learner": {"name": "LogisticRegression", "C": 10000.0, "max_iter": 1000},
            "reduced_outcome_learner": "LinearRegression",
            "reduced_mechanism_residual_learner": "LinearRegression",
            "g_bounds": "auto",
            "treatment": "A", "outcome": "Y", "covariates": ["w1", "w2", "w3"],
        }
        self.assertEqual(pk.Key("M1000", "acceptance", 207).requested, ordinary)

        # e8935ffeb594 canonical_drtmle.fit_cleverly and _learners.
        canonical = {
            "model": "FixedFoldDRTMLE", "nogate": False, "assignment": "fold",
            "outcome_learner": {"name": "ColumnLogistic", "columns": None},
            "treatment_learner": {"name": "ColumnLogistic", "columns": [0, 1]},
            "reduced_outcome_learner": "LinearRegression",
            "reduced_mechanism_residual_learner": "LinearRegression",
            "reduced_treatment_learner": {"name": "ColumnLogistic", "columns": None},
            "cross_fit": True, "n_folds": 10, "stratify_folds": "none",
            "estimands": ["ey0", "ey1", "ate"], "simultaneous": False,
            "g_bounds": [0.01, 0.99], "max_outer": 100, "max_iter": 100,
            "tol": 1e-10, "random_state": 0, "guard": ["Q", "g"],
            "reduction": "univariate", "reduced_crossfit": "pooled", "update_order": "drtmle",
            "outcome": "Y", "treatment": "A", "covariates": ["W1", "W2", "W12"],
        }
        self.assertEqual(pk.Key("outcome_correct", "acceptance", 800).requested, canonical)

    def test_stress_is_separate(self):
        b = pk.panel("M2000", "stress_b01")
        loose = pk.panel("M2000", "stress_loose")
        auto = pk.Key("M2000", "diagnostic", 39)
        self.assertEqual((len(b), len(loose)), (40, 200))
        keys = (auto, b[39], loose[39])
        self.assertEqual(len(set(keys)), 3)
        self.assertEqual([k.requested["g_bounds"] for k in keys],
                         ["auto", [.01, .99], [.0001, .9999]])
        for key in keys:
            self.assertEqual((key.n, key.draw_seed, key.fold_seed), (2000, 930039, 940039))
            self.assertEqual(key.requested["random_state"], 940039)

    def test_registered_seed_and_learners(self):
        for cell, phase, i, seed, q, g in (
            ("outcome_correct", "diagnostic", 0, 3321241228, None, [0, 1]),
            ("treatment_correct", "acceptance", 800, 3098078031, [0, 1, 2], None),
            ("both_correct", "acceptance", 1599, 1173983373, None, None),
        ):
            key = pk.Key(cell, phase, i)
            self.assertEqual((key.n, key.draw_seed, key.fold_seed), (3000, seed, seed + 1))
            self.assertEqual(key.requested["random_state"], 0)
            self.assertEqual(key.requested["outcome_learner"]["columns"], q)
            self.assertEqual(key.requested["treatment_learner"]["columns"], g)

    def test_overlap_preserves_self_and_cross_use(self):
        def seeds(cell, i):
            if i == 800:
                return 101
            return 100 + 4*i + pk.SCENARIOS.index(cell)*10000

        with patch.object(pk, "_canonical_seed", seeds):
            hits = pk.registration_overlaps([pk.Key("outcome_correct", "diagnostic", 0),
                                             pk.Key("both_correct", "acceptance", 800)])
        self.assertEqual([(h["i"], h["use"], h["registered_cell"], h["registered_i"],
                           h["registered_use"]) for h in hits], [
            (0, "draw", "outcome_correct", 0, "draw"),
            (0, "fold", "outcome_correct", 0, "fold"),
            (800, "draw", "outcome_correct", 0, "fold"),
        ])


class Inputs(unittest.TestCase):
    key = pk.Key("M2000", "diagnostic", 0)

    def test_roles_and_failure_retention(self):
        for key in (self.key, pk.Key("both_correct", "acceptance", 800)):
            records, kwargs = fixture(key)
            paired = pk.verify_inputs(key, reversed(records), **kwargs)
            self.assertEqual(tuple(paired), key.roles)
            self.assertEqual(paired["C"]["failure"], "retained")
            for bad in (records[1:], records + records[:1], fixture(self.key)[0][:1] + records):
                with self.assertRaises(ValueError):
                    pk.verify_inputs(key, bad, **kwargs)

    def test_mutated_identity_and_settings(self):
        records, kwargs = fixture(self.key)
        other = pk.Key("M2000", "stress_b01", 0)
        for name, wrong in dict(
            phase=other.phase, cell="M1000", i=False, n=1000, draw_seed=940000,
            fold_seed=930000, harness=pk.DEFAULT, probe=None, commit=pk.HARNESS,
            role="R", requested=other.requested,
        ).items():
            with self.subTest(name=name), self.assertRaises(ValueError):
                pk.verify_inputs(self.key, [*records[:-1], dict(records[-1], **{name: wrong})],
                                 **kwargs)
        for record in records:
            record["requested"]["nogate"] = True
        with self.assertRaisesRegex(ValueError, "requested"):
            pk.verify_inputs(self.key, records, **kwargs)

    def test_wrong_or_missing_hash(self):
        for field in (*pk.SHARED, *pk.PER_ROLE):
            records, kwargs = fixture(self.key)
            for record in records:
                record["digests"][field] = "e"*64
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                pk.verify_inputs(self.key, records, **kwargs)
            del records[0]["digests"][field]
            with self.assertRaises(ValueError):
                pk.verify_inputs(self.key, records, **kwargs)
        records, kwargs = fixture(self.key)
        d = records[-1]["digests"]
        d["raw_q"], d["raw_g"] = d["raw_g"], d["raw_q"]
        with self.assertRaisesRegex(ValueError, "raw_q"):
            pk.verify_inputs(self.key, records, **kwargs)


if __name__ == "__main__":
    unittest.main()
