"""Refit the first N replicates of named groups: probe STUDY N --output OUT GROUP..."""
import argparse, sys
from pathlib import Path
sys.path.insert(0, ".")
from tests.studies.evidence import asymmetric_refit as r
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("study"); a.add_argument("n", type=int); a.add_argument("--output", type=Path, required=True); a.add_argument("--jobs", type=int, default=4); a.add_argument("groups", nargs="+")
    o = a.parse_args()
    s = r.run_study(o.study, stage="scope", jobs=o.jobs, cache=None, output=o.output, selected=dict.fromkeys(o.groups, set(range(o.n))))
    print({k: s[k] for k in ("keys_fitted", "rows", "failed_keys", "seconds_fit")})
