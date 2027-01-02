"""Run against one checkout with its src and root on PYTHONPATH. No random laws."""

import json
from pathlib import Path
import re
import sys
import warnings
from collections.abc import Mapping
from tests.studies.cautions_replay import KINDS, capture, digest
import cleverly

warnings.simplefilter("ignore")
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
assert len(KINDS) == 253
sweep = sys.argv[1] == "sweep"
if sweep:
    from cleverly import _cautions as ca
counts = dict(fits=0, refused=0, shown=0, readings=0, screens=0, errors=0)


def issue(*args):
    print("CHECK", key, *args, flush=True)
    counts["errors"] += 1


def screen(field, value):
    counts["screens"] += 1
    for line in str(value).splitlines():
        if re.search(r"\bsupported\b", line, re.I):
            issue(field, "support label")
        hit = re.search(r"\b(supported|experimental)\b", line, re.I)
        if hit:
            print("LABEL", key, field, line[max(0, hit.start() - 60) : hit.end() + 70], flush=True)


for i, (key, kind) in enumerate(KINDS.items()):
    if not sweep and i % 19:
        continue
    result = capture(kind.fit)
    counts["fits"] += 1
    if isinstance(result, list):
        counts["refused"] += 1
        print(key, "refusal", digest(result), flush=True)
        continue
    estimates = getattr(result, "estimates", {})
    if not isinstance(estimates, Mapping):
        estimates = {}
    data = {}
    if key == "exposure_ranking":
        estimates = {str(i): entry.estimate for i, entry in enumerate(result.entries)}
    frame = getattr(result, "to_frame", None)
    if not sweep and callable(frame):
        values = frame()
        if hasattr(values, "select_dtypes"):
            data["numeric_frame"] = values.select_dtypes(include="number")
    if not sweep:
        for field in ("bands", "simultaneous", "bootstrap_band"):
            obj = getattr(result, field, None)
            if obj is not None and not callable(obj):
                data["joint/" + field] = getattr(obj, "bands", obj)
    if sweep:
        screen("repr", repr(result))
        for field in ("summary", "to_frame", "_repr_html_"):
            method = getattr(result, field, None)
            if callable(method):
                shown = capture(method)
                if isinstance(shown, list):
                    issue(field, str(shown)[:100])
                if hasattr(shown, "to_dict"):
                    shown = shown.to_dict()
                screen(field, shown)
    for name, e in estimates.items():
        if not hasattr(e, "psi"):
            continue
        data[name] = {
            a: getattr(e, a, None)
            for a in ("psi", "variance", "influence_curve", "inference", "support", "df", "alpha")
        }
        if not getattr(e, "supplies_inference", False):
            continue
        counts["shown"] += 1
        data[name]["ci"] = capture(lambda: e.ci)
        b = getattr(e, "bootstrap", None)
        if b is not None:
            data[name]["bootstrap"] = [b.ci, b.std_error, b.support]
        if not sweep:
            continue
        d = e.to_dict()
        expected = ca.export(e)
        for interval in (e, b):
            for c in getattr(interval, "cautions", ()):
                if c.code == "experimental" and c.where not in {
                    "ey_regimen[learned regimen]",
                    "learned rule",
                    "working model",
                    "cross-fitted bootstrap",
                    "continuous-time bootstrap",
                    "Benjamini-Hochberg",
                }:
                    issue(name, "unexpected theory gap", c.where)
        for k, v in expected.items():
            if d.get(k) != v:
                issue(name, k)
        counts["readings"] += len(e.cautions)
        if not e.cautions:
            continue
        s = e.summary()
        screen("estimate", s)
        if "†" not in str(s):
            issue(name, "no dagger")
        text = " ".join(n.text for n in s.notes)
        for line in ca.lines({e.name: e}):
            if not line.startswith("Assumptions:") and line not in text:
                issue(name, line[:90])
    print(key, "returned", digest(data), flush=True)
print(json.dumps(counts))
assert not counts["errors"]
