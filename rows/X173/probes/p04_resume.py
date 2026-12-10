"""X173 p04: a stopped generated test resumes from ``RefutationCheckpoint`` with the same report.

T10: interrupt each test after 12 of 30 draws (``progress`` raises), run the same call again
with the same directory, and compare draws, readings and verdict with an uninterrupted call.
Calls go to ``cleverly.validation.refute`` directly: ``diagnostics.refute`` caches its answer
without ``checkpoint`` and ``progress`` (documented), so a repeat there reads no directory.
Also: a resume under a changed process or bands must not reuse the stored draws silently.
"""

import json
import shutil
import sys
import tempfile
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
warnings.simplefilter("ignore")
import numpy as np  # noqa: E402

from _law import fit, frame  # noqa: E402
from cleverly.validation import (  # noqa: E402
    EquivalenceBands, GaussianAdjustmentOutcome, RefutationCheckpoint, refute)


class Stop(Exception):
    pass


def stopper(after):
    seen = {"n": 0}

    def cb(_):
        seen["n"] += 1
        if seen["n"] >= after:
            raise Stop

    return cb


def key(t):
    return {"values": [float(v) for v in t.values], "se": [float(s) for s in t.standard_errors],
            "passed": t.passed, "rung": t.rung,
            "readings": [(b.name, b.estimate, b.lower, b.upper, b.inside) for b in t.readings]}


def main():
    out = []
    r = fit(frame(800, 173_910_001), seed=3)
    for test in ("simulated_outcome", "dummy_outcome", "plasmode", "reassignment"):
        base = refute(r, tests=(test,), n_replicates=30, random_state=11)[test]
        d = Path(tempfile.mkdtemp(prefix="x173ck"))
        ck = RefutationCheckpoint(d)
        try:
            refute(r, tests=(test,), n_replicates=30, random_state=11, checkpoint=ck,
                                 progress=stopper(12))
            stopped = False
        except Stop:
            stopped = True
        resumed = refute(r, tests=(test,), n_replicates=30, random_state=11, checkpoint=ck)[test]
        same = key(base) == key(resumed)
        row = {"test": test, "stopped": stopped, "identical": same}
        # changed declaration on the same directory
        if test != "reassignment":
            name = "dummy_outcome" if test == "dummy_outcome" else "simulated_outcome"
            proc = (GaussianAdjustmentOutcome(effect=2.0) if name == "simulated_outcome" else None)
            try:
                kw = {name: proc} if proc is not None else {"outcome_bands": EquivalenceBands(bias=0.3)}
                alt = refute(r, tests=(test,), n_replicates=30, random_state=11, checkpoint=ck, **kw)[test]
                row["changed_declaration"] = ("ran", float(np.mean(alt.values)), float(np.mean(base.values)))
            except Exception as e:  # noqa: BLE001
                row["changed_declaration"] = ("raised", type(e).__name__, str(e)[:200])
        shutil.rmtree(d)
        out.append(row)
        print(row, flush=True)
    (HERE.parent / "results" / "p04_resume.json").write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
