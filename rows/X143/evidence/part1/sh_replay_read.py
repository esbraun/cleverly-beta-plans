"""Read the SH replay records against plan section 2's criterion."""
import glob, json
import numpy as np

recs = {}
for path in sorted(glob.glob("sh-replay-*.jsonl")):
    for line in open(path):
        r = json.loads(line)
        recs[(r["stream"], r["replicate"])] = r
est_drift = se_drift = risk_drift = 0.0
gaps, flips = [], 0
for r in recs.values():
    for g in r["baseline"]:
        b, c = np.array(r["baseline"][g]), np.array(r["candidate"][g])
        est_drift = max(est_drift, float(np.max(np.abs(b[:2] - c[:2]))))
        se_drift = max(se_drift, float(np.max(np.abs(b[2:] - c[2:]))))
    br, cr = np.array(r["baseline_risks"]), np.array(r["candidate_risks"])
    assert br.shape == cr.shape and br.size % 2 == 0
    risk_drift = max(risk_drift, float(np.max(np.abs(br - cr) / np.abs(br))))
    for pair_b, pair_c in zip(br.reshape(-1, 2), cr.reshape(-1, 2)):
        flips += int(np.argmin(pair_b) != np.argmin(pair_c))
        gaps.append(abs(pair_b[0] - pair_b[1]) / min(pair_b))
streams = {s: sorted(k for (t, k) in recs if t == s) for s in ("primary", "property")}
summary = {
    "draws": {s: len(v) for s, v in streams.items()},
    "complete": {s: v == list(range(100)) for s, v in streams.items()},
    "max_estimate_drift": est_drift, "max_se_drift": se_drift,
    "max_relative_risk_drift": risk_drift, "selection_flips": flips,
    "min_relative_risk_gap": float(min(gaps)),
    "gap_over_drift": float(min(gaps) / max(risk_drift, 1e-300)),
}
summary["pass"] = bool(est_drift <= 1e-8 and se_drift <= 1e-8 and flips == 0
                       and summary["gap_over_drift"] >= 1e6 and all(summary["complete"].values()))
print(json.dumps(summary, indent=1))
json.dump(summary, open("sh-replay-summary.json", "w"), indent=1)
