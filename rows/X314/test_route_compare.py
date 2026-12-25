"""Synthetic route records only. No library, estimator or probe imports."""

import json
import unittest

from route_compare import BANDS, KINDS, TARGETS, compare, validate


def record(kind, i):
    def output():
        return dict(psi=.4, se=.05, ci=[.3, .5], status="ok", supplies_inference=True,
                    support="supported", band=[.25, .55] if kind in BANDS else None,
                    band_member=True, band_omission=None if kind in BANDS else "disabled",
                    band_support="supported" if kind in BANDS else None)

    return dict(
        sc=kind, i=i, input_hash=f"{i:064x}", truth_hash="1"*64, fold_hash="2"*64,
        prediction_hash="3"*64, config_hash="4"*64, error=None, warnings=[],
        band_names=sorted(TARGETS[kind]) if kind in BANDS else [],
        targets={name: output() for name in TARGETS[kind]},
        exits=[dict(name="A", exit="tolerance", conv=True)],
        scores=[dict(name="A", kind="fluctuation", score=.0, threshold=1e-6, failure=False)],
    )


def refuse(row):
    row.update(targets={}, band_names=[], exits=[], scores=[], error=dict(
        category="CleverlyError", message_hash="b"*64, reason="solver",
        step="closing", component="outcome", equation="10", scale=.01, score=.02,
    ))


def panel(draws=2):
    return {role: [record(kind, i) for kind in KINDS for i in range(draws)]
            for role in "RDC"}


class RouteComparison(unittest.TestCase):
    def setUp(self):
        self.data = panel()

    def row(self, role="C", kind="mar", i=0):
        return next(r for r in self.data[role] if (r["sc"], r["i"]) == (kind, i))

    def read(self, kind="mar"):
        report = compare(self.data, draws=2)
        self.assertTrue(report["requires_review"])
        return report["routes"][kind]

    def test_requested_families(self):
        means = {"ey0", "ey1", "ate"}
        multi = {"ey[high]", "ey[low]", "ey[mid]"} | {
            f"{stem}[{arm} vs high]" for stem in ("ate", "rr", "or") for arm in ("low", "mid")
        }
        composite = {"comp:binary_observational_mar", "comp:binary_mar_outcome_and_treatment"}
        ordinary = {"ord_g_only", "ord_Q_only"}
        canonical = {"canon:both_correct", "canon:outcome_correct", "canon:treatment_correct"}
        expected = {name: means for name in canonical | {"mar"}}
        expected.update({name: means | {"rr", "or"} for name in composite})
        expected.update({name: {"ate", "ey1"} for name in ordinary})
        expected["multimar"] = multi
        self.assertEqual(set(KINDS), expected.keys())
        self.assertEqual(len(KINDS), 9)
        self.assertEqual(BANDS, composite | ordinary | {"multimar"})
        self.assertEqual({k: set(v) for k, v in TARGETS.items()}, expected)

    def test_full_schedule_joins_by_key(self):
        data = panel(40)
        data["D"].reverse()
        summary = compare(data)
        json.dumps(summary, sort_keys=True, allow_nan=False)
        self.assertTrue(summary["complete"])
        self.assertFalse(summary["shape_defects"])
        self.assertFalse(summary["requires_review"])
        for route in summary["routes"].values():
            self.assertEqual(route["verified_triples"]["keys"], list(range(40)))
            for pair in route["pairs"].values():
                self.assertEqual(pair["losses"]["union"]["count"], 0)

    def test_missing_duplicate_and_bad_index(self):
        self.data["D"].remove(self.row("D"))
        result = compare(self.data, draws=2)
        self.assertFalse(result["complete"])
        self.assertEqual(self.read()["roles"]["D"]["missing_keys"]["keys"], [0])
        self.data["R"].append(self.row("R"))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            compare(self.data, draws=2)
        for i in (True, 2, -1):
            self.data = panel()
            self.row()["i"] = i
            with self.assertRaises(ValueError):
                compare(self.data, draws=2)

    def test_mismatched_pair_is_never_verified(self):
        for field in ("input_hash", "truth_hash", "fold_hash", "prediction_hash", "config_hash"):
            self.data = panel()
            self.row()[field] = "e"*64
            result = compare(self.data, draws=2)
            self.assertFalse(result["complete"])
            route = self.read()
            self.assertEqual(route["verified_triples"]["keys"], [1])
            self.assertEqual(route["pairs"]["D_to_C"]["unverified"], {0: [field]})
            self.assertEqual(route["pairs"]["R_to_D"]["paired"]["count"], 2)

    def test_missing_contrast_and_individual_losses(self):
        targets = self.row(kind="multimar")["targets"]
        del targets["or[mid vs high]"]
        targets["ey[mid]"].update(se=None, ci=None)
        targets["ey[low]"].update(psi=None)
        route = self.read("multimar")
        self.assertEqual(route["roles"]["C"]["target_discrepancies"][0]["missing"],
                         ["or[mid vs high]"])
        for name in ("R_to_C", "D_to_C"):
            losses = route["pairs"][name]["losses"]
            self.assertEqual(losses["union"], dict(count=1, keys=[0]))
            self.assertEqual(losses["fit"]["count"], 0)
            self.assertTrue(all(v["keys"] == [0] for v in losses["targets"]["or[mid vs high]"].values()))
            self.assertEqual(losses["targets"]["ey[mid]"]["ci"]["keys"], [0])
            self.assertEqual(losses["targets"]["ey[mid]"]["se"]["keys"], [0])
            self.assertEqual(losses["targets"]["ey[low]"]["psi"]["keys"], [0])

    def test_band_exchange_does_not_cancel(self):
        for role, i in (("C", 0), ("D", 1)):
            self.row(role, "ord_g_only", i)["targets"]["ate"].update(band=None, band_support=None)
        pairs = self.read("ord_g_only")["pairs"]
        self.assertEqual(pairs["D_to_C"]["losses"]["targets"]["ate"]["band"]["keys"], [0])
        self.assertEqual(pairs["D_to_C"]["gains"]["union"]["keys"], [1])
        self.assertEqual(pairs["R_to_D"]["losses"]["union"]["keys"], [1])

    def test_retained_refusal_even_before_all_hashes(self):
        refuse(self.row())
        self.assertEqual(self.read()["pairs"]["D_to_C"]["losses"]["fit"]["keys"], [0])
        self.row()["prediction_hash"] = None
        route = self.read()
        self.assertEqual(route["roles"]["C"]["refusals"][0]["equation"], "10")
        self.assertEqual(route["pairs"]["D_to_C"]["unverified_losses"]["fit"]["keys"], [0])
        self.assertFalse(compare(self.data, draws=2)["complete"])

    def test_baseline_and_warning_changes_without_numerical_loss(self):
        self.row("D")["targets"]["ate"]["psi"] = .41
        self.row()["warnings"].append(dict(category="UserWarning", message_hash="f"*64))
        self.row()["exits"][0].update(exit="stall", conv=False)
        self.row()["targets"]["ate"].update(status="qualified", support="experimental")
        route = self.read()
        self.assertEqual(route["pairs"]["R_to_D"]["changes"][0]["values"], {"ate": ["psi"]})
        pair = route["pairs"]["R_to_C"]
        self.assertEqual(pair["losses"]["union"]["count"], 0)
        self.assertEqual(pair["changes"][0]["fields"], ["warnings", "exits"])
        self.assertEqual(pair["changes"][0]["qualifications"]["ate"]["support"],
                         ["supported", "experimental"])

    def test_withheld_inference_does_not_reuse_diagnostic_numbers(self):
        self.row(kind="ord_Q_only")["targets"]["ey1"]["supplies_inference"] = False
        losses = self.read("ord_Q_only")["pairs"]["D_to_C"]["losses"]
        self.assertEqual(losses["union"]["keys"], [0])
        self.assertEqual(losses["targets"]["ey1"]["psi"]["count"], 0)
        self.assertEqual(losses["targets"]["ey1"]["band"]["count"], 0)
        for field in ("supplies_inference", "se", "ci"):
            self.assertEqual(losses["targets"]["ey1"][field]["keys"], [0])

    def test_identity_band_loss_and_gain_under_unchanged_marginal_withholding(self):
        kind = "multimar"
        for role in "RDC":
            for i in (0, 1):
                target = self.row(role, kind, i)["targets"]["ey[mid]"]
                target.update(status="out_of_range_plugin", supplies_inference=False,
                              psi=1.02, se=None, ci=None, band=[.9, 1.1])
                if (role == "C") == (i == 0):
                    self.row(role, kind, i)["band_names"].remove("ey[mid]")
                    target.update(band=None, band_support=None, band_member=False,
                                  band_omission="node")
        self.assertFalse(compare(self.data, draws=2)["shape_defects"])
        route = self.read(kind)
        for pair in ("D_to_C", "R_to_C"):
            for direction, key in (("losses", 0), ("gains", 1)):
                totals = route["pairs"][pair][direction]
                self.assertEqual(totals["union"]["keys"], [key])
                self.assertEqual(totals["targets"]["ey[mid]"]["band"]["keys"], [key])
                for field in ("supplies_inference", "se", "ci"):
                    self.assertEqual(totals["targets"]["ey[mid]"][field]["count"], 0)

    def test_automatic_band_omission_requires_a_reason_even_if_unchanged(self):
        for role in "RDC":
            rec = self.row(role, "ord_Q_only")
            rec["band_names"] = []
            for target in rec["targets"].values():
                target.update(band=None, band_support=None, band_omission="constant_arm")
        result = compare(self.data, draws=2)
        self.assertFalse(result["shape_defects"])
        self.assertTrue(result["requires_review"])
        for role in "RDC":
            self.row(role, "ord_Q_only")["targets"]["ate"]["band_omission"] = "unexplained"
        result = compare(self.data, draws=2)
        self.assertTrue(result["shape_defects"])
        roles = result["routes"]["ord_Q_only"]["roles"]
        self.assertEqual(roles["C"]["band_omissions"][0]["ate"], "unexplained")

    def test_unexpected_band_member_is_a_shape_defect(self):
        self.row("C", "multimar")["band_names"].append("unexpected")
        self.assertTrue(compare(self.data, draws=2)["shape_defects"])

    def test_identical_missing_contrast_is_a_shape_defect(self):
        for role in "RDC":
            del self.row(role, "multimar")["targets"]["or[mid vs high]"]
        report = compare(self.data, draws=2)
        self.assertTrue(report["complete"])
        self.assertTrue(report["shape_defects"])
        self.assertTrue(report["requires_review"])

    def test_malformed_or_unusable_output(self):
        for value in (float("nan"), float("inf"), True):
            self.row()["targets"]["ate"]["se"] = value
            with self.assertRaises(ValueError):
                validate(self.row(), "mar", 0)
        self.row()["targets"]["ate"].update(se=0., ci=[.6, .2])
        losses = self.read()["pairs"]["D_to_C"]["losses"]["targets"]["ate"]
        self.assertEqual(losses["ci"]["keys"], [0])
        self.assertEqual(losses["se"]["keys"], [0])


if __name__ == "__main__":
    unittest.main()
