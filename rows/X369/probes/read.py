"""Read the outputs of compare.py: python read.py <file.json> ...  Ratios are to the SD of (estimate - own target)."""
import json, sys, numpy as np
from scipy.stats import t
for f in sys.argv[1:]:
    try: o = json.load(open(f))
    except ValueError: continue
    r = np.array(o["rows"], float); err, ses = r[:, 0], r[:, 1:4]
    q = t.ppf(.975, o["J"] - 2) if o["J"] < 40 else 1.96
    print(f"{o['rule']:6} J={o['J']:4} b0={o['b0']} n={len(r)} bias {err.mean():+.4f} SD {err.std(ddof=1):.4f} |", " ".join(
        f"{k}: mean SE {s.mean():.4f} rms {np.sqrt((s**2).mean()):.4f} max/median {s.max()/max(np.median(s),1e-9):.1f} cover {(abs(err) < q * s).mean():.3f} |" for k, s in zip(("ic", "again", "held"), ses.T) if s.any()), "failed", r[:, 5:].sum(0),
        f"again/held over 1.25 in {(ses[:, 1] > 1.25 * ses[:, 2]).mean():.2f}, over 2 in {(ses[:, 1] > 2 * ses[:, 2]).mean():.2f}" if ses[:, 1].any() else "")
