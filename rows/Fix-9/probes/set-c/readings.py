"""Every declared pilot reading on the folded pilot (sets A, B and C; superseded rows out)."""
import sys, json, math
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np, pandas as pd
from tests.unit import test_mtp_density_tails_study_design as t
from tests.studies import mtp_density_tails_pilot as pilot
rows = pilot.load()
P, study, law = t.properties, t.study, t.law
print("CALIBRATION")
cal = 1.0
for label in t.GATED_CALIBRATION:
    r = t._calibration_rows(rows, label); truth = t._pilot_truth(label)
    ratio, cov, draws = t.pooled_calibration(r, truth)
    plug = t.calibration_plug_in(ratio, cov, P.CALIBRATION_REPLICATES)
    dep = t.departure(r, truth, label)
    bias = (r["estimate"].mean() - truth) / (r["estimate"].std() / math.sqrt(len(r)))
    try:
        v = t.arm_reading(rows, label); status = "ok"
    except AssertionError as e:
        v = float("nan"); status = f"STOP: {e}"
    cal *= v
    print(f"  {label:32s} draws {draws} se_ratio {ratio:.4f} coverage {cov:.4f} plug_in {plug:.4f} departure {dep} bias_z {bias:+.2f} -> {v:.4f} {status}")
print(f"  family {cal:.4f}")
print("NOISE POWER")
bound = t.noise_detection_bound(P.CONTROL_REPLICATES)
for label, prefix in {"calibration_density_G": "G", "calibration_classifier_G": "G_classifier", "calibration_LTMLE": P.LTMLE_GATED}.items():
    r = t._calibration_rows(rows, label)
    unit = P.efficiency_bounds()[prefix] / math.sqrt(P.CALIBRATION_N)
    print(f"  {label:32s} spread {float(r['estimate'].std(ddof=1))/unit:.4f} bound {bound:.4f}")
print("IC GAP")
gap = 1.0
for name in study.GAP_GATED:
    tail = t._pilot_gaps(rows, f"ic_gap_tail_{name}_n20000")
    exc = int(np.sum(tail > P.GAP_BOUND_LARGE[name]))
    small = t._pilot_gaps(rows, f"ic_gap_{name}_n2000"); large = t._pilot_gaps(rows, f"ic_gap_{name}_n20000")
    v = t.gap_pass(rows, name); gap *= v
    print(f"  {name}: median 2000 {np.median(small):.4f} (bound {P.GAP_BOUND_SMALL[name]}), median 20000 {np.median(large):.4f}, tail exceedances {exc}/{tail.size} (bound {P.GAP_BOUND_LARGE[name]}), pass {v:.4f}")
print(f"  family {gap:.4f} (floor {t.FLOOR_GAP_FAMILY})")
cl = t.cluster_pass(rows)
print(f"CLUSTERS pass {cl:.4f}")
whole = cal * gap * cl
print(f"WHOLE STUDY {whole:.4f} (floor {t.FLOOR_STUDY})")
rd = pilot.reported_readings(rows, pd.read_csv(pilot.PROPERTIES) if pilot.PROPERTIES.exists() else pd.DataFrame(columns=["property", "cell"]))
print("BOOSTER"); print(json.dumps(rd.get("boosting"), indent=1, default=str))
print("LEARNED"); print(json.dumps(rd.get("learned"), indent=1, default=str))
print("STACKED"); print(json.dumps(rd.get("stacked"), indent=1, default=str))
for key in rd:
    if key not in ("boosting", "learned", "stacked"):
        print(key.upper()); print(json.dumps(rd[key], indent=1, default=str))
