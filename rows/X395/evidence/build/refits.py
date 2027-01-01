"""Compare the paired pilot inputs to fresh fits on BASE."""

from pathlib import Path
import sys
import cleverly
import csv
import math

out = Path(__file__).resolve().parent
home = out.parents[1] / "probes"
assert Path(cleverly.__file__).resolve().is_relative_to(home.parents[3] / "base/src")
sys.path.insert(0, str(home))
from sample import fit, law

with (out / "refits.txt").open("w", newline="") as log:

    def report(*args):
        print(*args, file=log, flush=True)
        print(*args, flush=True)

    report("BASE import verified")
    for k in "rare rare_r trial_15b lowcontrol".split():
        key = sum((j + 1) * ord(c) for j, c in enumerate(k))
        rows = list(csv.DictReader((home / (k + ".csv")).open()))
        for i, row in enumerate(rows):
            e, w, res, (_, A, Y) = fit(
                i,
                law(k),
                39512,
                key,
                3 if "_r" in k else 1,
                folds=15 if "_15" in k else 5,
                fixed=k.startswith("trial"),
                targets=("rr",),
            )
            values = dict(
                label=e.support.label,
                shown=int(e.supplies_inference),
                psi=e.psi,
                lo=e.plugin_interval[0],
                hi=e.plugin_interval[1],
                se=e.plugin_std_error,
                acc=e.acceleration,
                df=e.small_sample_df,
                ref=e.effective_df,
                cap=e.deciding_df,
                margin=e.residual_margin,
                na=A.sum(),
                fail=A @ (1 - Y),
            )
            for field, v in values.items():
                old = row[field]
                if old == str(v) or (old in ("", "None") and v is None):
                    continue
                if (
                    field != "label"
                    and v is not None
                    and old
                    and math.isclose(float(old), v, rel_tol=1e-11, abs_tol=1e-13)
                ):
                    continue
                report(k, i, field, old, v, values)
                sys.exit(1)
            if (i + 1) % 500 == 0 or i + 1 == len(rows):
                report(k, i + 1, "matched")
