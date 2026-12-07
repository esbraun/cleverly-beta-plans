"""Read the p11 smoke files: coverage, bias in MC SE, alarm per plan C2."""
import json, glob, sys
import numpy as np
for path in sorted(glob.glob(sys.argv[1] + "/smoke_*.jsonl")):
    rows = [json.loads(l) for l in open(path)]
    keys = [k for k in rows[0] if k not in ("rep", "sec")]
    for k in keys:
        v = np.array([[r[k][0], r[k][1], r[k][2], r[k][3]] for r in rows])
        cov = np.mean((v[:, 1] <= v[:, 3]) & (v[:, 3] <= v[:, 2]))
        err = v[:, 0] - v[:, 3]; mcse = err.std(ddof=1) / np.sqrt(len(err))
        alarm = cov < 0.90 or (abs(err.mean()) > 4 * mcse and abs(err.mean()) > 0.1 * 0.5)
        print(f"{path.split('/')[-1][6:-6]:22s} {k:45s} R={len(rows):3d} cov={cov:.3f} bias={err.mean():+.4f} ({err.mean()/mcse:+.1f} MCSE) sd={err.std():.4f} {'ALARM' if alarm else ''} {sorted({r[k][4] for r in rows})}")
