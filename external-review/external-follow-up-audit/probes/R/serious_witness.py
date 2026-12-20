"""Replay only the three printed §2.3 examples. No study driver or reader imports."""
import gzip
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import warnings

from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "probes/R")]
from probes.E.plus_pilot import generate, solve
from sn_correct import frame


PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
CASES = {
    "tail": ("EFA-048", "a3505297aa3bdb9ecc26e147b042acbe064779e1e7170ed67b4b588452d939aa"),
    "w250": ("EFA-054", "396b1161b2104518377e6676ef1c22327b919083aa8b127a19b91e976e387077"),
    "sites26": ("EFA-055", "510ac31ae61f6652fd869d56377535ee2528a1372e7ae9e255f43be9f4fe3223"),
}
TARGETS = {
    "blip[A1:1:intercept]": (2., [1.0894, 2.5787]),
    "blip[A2:1:A1]": (.7, [.1159, 1.5694]),
}


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def archived(cell, digest):
    folder = "R-sn-main" if cell == "tail" else "E-plus-main"
    path = Path("runs", folder, "main", cell, "00000.json.gz")
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    doc = json.loads(gzip.decompress(raw))
    meta, saved = doc["meta"], doc["rows"][0]
    assert meta["cell"] == saved["cell"] == cell and meta["chunk"] == meta["start"] == 0
    assert saved["event"] == "attempt" and not saved["warnings"]
    stamp = meta["stamp"]
    assert stamp["library"] == PIN
    helper = "probes/R/sn_correct.py" if cell == "tail" else "probes/E/plus_pilot.py"
    assert git("rev-parse", "HEAD:./" + helper) == stamp["blobs"][helper]
    if cell != "tail":
        assert meta["stage"] == 1 and saved["index"] == 0 and saved["failure"] is None
    return saved, dict(path=str(path), sha256=digest, plans=stamp["plans"])


def replay(cell, saved, record):
    if cell == "tail":
        f = frame("tail", 73165000, 74165000)
        model = StructuralNestedMean(
            {"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
            outcome_learner=GLM(family="gaussian"),
            treatment_learner=GLM(family="binomial"),
            n_folds=5, random_state=74165000,
        )
        result = model.fit(f, outcome="Y", treatment=["A1", "A2"],
                           baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
        counts = [int(((f.A1 == a) & (f.A2 == b)).sum()) for a in (0, 1) for b in (0, 1)]
        record.update(seed=73165000, fit_seed=74165000, counts=counts)
        assert counts == saved["counts"] == [549, 461, 6, 984]
        return result.estimates, result.to_frame()

    draw = generate(cell, 1, 0)
    fit = solve(draw)
    f, names, _, _, fit_seed, sites, types, prefix = draw
    record.update(seed=prefix, fit_seed=fit_seed, n=len(f), p=len(names), treated=int(f.A.sum()),
                  summary=str(fit.summary()), support=str(fit["ate"].support))
    assert prefix == [20261219, 505, 1, 0 if cell == "w250" else 3, 0]
    assert all(record[k] == saved[k] for k in ("n", "p", "treated"))
    key = hashlib.sha256(f.A.to_numpy().tobytes() + f.W1.to_numpy().tobytes())
    if cell == "w250":
        key.update(f.Y.to_numpy().tobytes())
    else:
        key.update(types.tobytes() + sites.tobytes())
        record.update(responsive=int(types.sum()), groups=int(f.site.nunique()))
        assert types.tolist() == saved["site_types"] and record["groups"] == 26
    record["pair_key"] = key.hexdigest()
    assert record["pair_key"] == saved["pair_key"]
    return {"ate": fit["ate"]}, fit.to_frame()


def matches(got, expected):
    return all(math.isclose(v, expected[k], rel_tol=1e-10, abs_tol=1e-10)
               if isinstance(v, float) else v == expected[k] for k, v in got.items())


def display_matches(cell, summary, exported):
    summary = " ".join(summary.split())
    if cell == "w250":
        return ("interval too narrow" in summary and "cross_fit=True" in summary
                and "too narrow" not in exported and "cross_fit" not in exported)
    return "40 effective clusters" in summary and "t distribution" in summary


def check(cell, saved, estimates, table, record):
    record.update(frame=table.to_string(index=False, max_colwidth=None), readings={})
    assert record["seed"] == saved["seed"] and record["fit_seed"] == saved["fit_seed"]
    assert not record["warnings"]
    rows = table.set_index("estimand")
    assert rows.index.is_unique
    if cell == "tail":
        assert set(rows.index) == set(saved["estimates"])
    else:
        assert list(rows.index) == ["ate"]
        summary, exported_text = record["summary"], record["frame"]
        assert display_matches(cell, summary, exported_text)
        record["rejected_empty_summary"] = not display_matches(cell, "", exported_text)
        assert record["rejected_empty_summary"]
        if cell == "sites26":
            assert rows.loc["ate", "support_limits"] == ";".join(saved["limits"])
        else:
            record["rejected_warned_export"] = not display_matches(
                cell, summary, exported_text + " interval too narrow")
            assert record["rejected_warned_export"]
    for name in rows.index:
        e = estimates[name]
        row = rows.loc[name]
        old = saved["estimates"][name] if cell == "tail" else saved
        se, lo, hi = old["public"] if cell == "tail" else (old["se"], old["lo"], old["hi"])
        expected = dict(psi=old["psi"], se=se, lo=lo, hi=hi, label=old["label"],
                        issued=old["issued"], row=old["row"], reason=old["reason"],
                        inference=old["status" if cell == "tail" else "inference"])
        public = dict(psi=float(e.psi), se=float(e.std_error), lo=float(e.ci[0]), hi=float(e.ci[1]),
                      label=e.support.label, issued=bool(e.supplies_inference), row=e.support.row,
                      reason=e.support.reason, inference=str(e.inference))
        exported = dict(psi=float(row.psi), se=float(row.std_err), lo=float(row.ci_lower),
                        hi=float(row.ci_upper), label=row.support)
        controls = dict(endpoint=not matches(dict(public, hi=public["hi"] + .01), expected),
                        label=not matches(dict(exported, label="experimental"), expected),
                        withheld=not matches(dict(public, issued=False), expected))
        reading = record["readings"][name] = dict(expected=expected, public=public,
                                                 exported=exported, rejected=controls)
        assert matches(public, expected) and matches(exported, expected) and all(controls.values())
        assert public["issued"] and public["label"] == "supported"
        if name in TARGETS:
            truth, rounded = TARGETS[name]
            assert [round(public[k], 4) for k in ("lo", "hi")] == rounded
        elif name == "ate":
            truth = .25 if cell == "w250" else .06
            assert list(e.support.limits) == old["limits"]
        else:
            continue
        reading.update(truth=truth, contains=public["lo"] <= truth <= public["hi"])
        assert reading["contains"] == (cell != "w250")


def main():
    if not __debug__ or Path.cwd() != ROOT or sys.argv[1:] != [git("rev-parse", "HEAD")]:
        raise RuntimeError("requires the reviewed audit checkout and enabled assertions")
    failed = False
    for cell, (finding, digest) in CASES.items():
        record = dict(finding=finding, cell=cell, plans=sys.argv[1], library=PIN, matched=False)
        try:
            saved, record["archive"] = archived(cell, digest)
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                try:
                    estimates, table = replay(cell, saved, record)
                finally:
                    record["warnings"] = [[w.category.__name__, str(w.message)] for w in caught]
            check(cell, saved, estimates, table, record)
            record["matched"] = True
        except Exception as exc:
            import traceback
            failed = True
            record.update(error=repr(exc), line=traceback.extract_tb(exc.__traceback__)[-1].lineno)
        print(json.dumps(record, allow_nan=False, sort_keys=True), flush=True)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
