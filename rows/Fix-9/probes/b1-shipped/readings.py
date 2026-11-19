"""B1: pilot readings at the shipped interval; run from the cleverly-tmle checkout."""
import math, sys
sys.path.insert(0, ".")
import numpy as np
from tests.unit import test_mtp_density_tails_study_design as d
from tests.studies import mtp_density_tails_pilot as pilot
from tests.studies import mtp_density_tails_properties as properties

rows = pilot.load().merge(pilot.load_limits()[["label", "replicate", "ci_lower", "ci_upper"]],
                          on=["label", "replicate"], how="left")
R = properties.CALIBRATION_REPLICATES
print("arm | draws read | blocks: SE ratio, coverage counts (sym -> shipped range), plug-in min/max | stop | arm reading")
for label in d.GATED_CALIBRATION:
    truth = d._pilot_truth(label)
    every = d._calibration_rows(rows, label)
    stop_rows, plug, stop = d.calibration_stop(rows, label)
    parts = []
    for draws in range(400, len(stop_rows) + 1, 400):
        block = every.loc[every["replicate"] < draws]
        ratio, counts, total = d.pooled_calibration(block, truth)
        e = block["estimate"].to_numpy(float); s = block["std_error"].to_numpy(float)
        sym = int(np.sum(np.abs(e - truth) <= properties.CRITICAL * s))
        plugs = [d.calibration_plug_in(ratio, k / total, R) for k in counts]
        parts.append(f"{draws}: {ratio:.4f}, sym {sym} -> [{counts.start},{counts.stop-1}] "
                     f"({counts.start/total:.4f}-{(counts.stop-1)/total:.4f}), plug {min(plugs):.3f}/{max(plugs):.3f}")
    print(label, len(stop_rows), stop, f"{d.arm_reading(rows, label):.5f}")
    for p in parts:
        print("   ", p)
calibration = math.prod(d.arm_reading(rows, l) for l in d.GATED_CALIBRATION)
gap = math.prod(d.gap_pass(rows, n) for n in d.study.GAP_GATED)
clusters = d.cluster_pass(rows)
print(f"calibration {calibration:.4f} gap {gap:.4f} clusters {clusters:.5f} whole {calibration*gap*clusters:.6f}")
