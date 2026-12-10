"""Compare two ab.py runs: exact equality, and the max absolute difference where not exact.

    python compare.py <dir> <label A> <label B> <study>

Prints one JSON object: ``exact`` (bool), and per quantity the count of mismatches and the max
absolute difference (estimates, losses, state arrays). Exit code 0 always; the reader decides.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np


def _f(h: str) -> float:
    return float.fromhex(h)


def main() -> None:
    root, a, b, study = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    ra = json.loads((root / f"{a}-{study}.json").read_text())
    rb = json.loads((root / f"{b}-{study}.json").read_text())
    report: dict = {"a": a, "b": b, "study": study, "mismatch": {}, "max_abs": {}}

    def note(kind: str, diff: float) -> None:
        report["mismatch"][kind] = report["mismatch"].get(kind, 0) + 1
        if diff != diff:  # a digest mismatch has no size: record it as such, never as 0.0
            report["max_abs"][kind] = "digest"
        elif report["max_abs"].get(kind) != "digest":
            report["max_abs"][kind] = max(report["max_abs"].get(kind, 0.0), diff)

    for da, db in zip(ra["draws"], rb["draws"], strict=True):
        for name, ea in da["estimates"].items():
            eb = db["estimates"][name]
            for q in ("psi", "variance"):
                if ea[q] != eb[q]:
                    note(f"estimate.{q}", abs(_f(ea[q]) - _f(eb[q])))
        for ca, cb in zip(da["fits"], db["fits"], strict=True):
            for fa, fb in zip(ca, cb, strict=True):
                for k in ("train_sha256", "test_sha256"):
                    if fa[k] != fb[k]:
                        note(k, float("nan"))
                if fa["predictions_sha256"] != fb["predictions_sha256"]:
                    note("predictions", float("nan"))
                for ma, mb in zip(fa["network"]["members"], fb["network"]["members"], strict=True):
                    for k in ("n_epochs", "best_epoch"):
                        if ma[k] != mb[k]:
                            note(k, abs(ma[k] - mb[k]))
                    for k in ("train_loss", "validation_loss"):
                        if ma[k] != mb[k]:
                            xa, xb = ma[k] or [], mb[k] or []
                            if len(xa) != len(xb):
                                note(k, float("inf"))
                            else:
                                note(k, max(abs(_f(x) - _f(y)) for x, y in zip(xa, xb)))
    sa = np.load(root / f"{a}-{study}-states.npz")
    sb = np.load(root / f"{b}-{study}-states.npz")
    if set(sa.files) != set(sb.files):
        note("state_keys", float("inf"))
    for key in sorted(set(sa.files) & set(sb.files)):
        x, y = sa[key], sb[key]
        if x.shape != y.shape:
            note("state", float("inf"))
        elif not np.array_equal(x, y):
            note("state", float(np.max(np.abs(x.astype(float) - y.astype(float)))))
    report["exact"] = not report["mismatch"]
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
