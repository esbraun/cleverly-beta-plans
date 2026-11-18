"""Edge and cluster-warning changes, 5b6867c5 vs 9debbd19, on pilot labels the implementer's
census skipped (cluster, boosting, stacked, logistic, learned, classifier, calibration_classifier,
longitudinal is skipped as it has its own draw)."""
import importlib.util, sys
import numpy as np
from cleverly.learners import density as new
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_pilot as pilot
from tests.studies import mtp_density_tails_fits as fits
S = "/tmp/claude-0/-home-user/57f9befc-800a-5908-bb6c-e39c6dfb5d8b/scratchpad"
spec = importlib.util.spec_from_file_location("cleverly.learners._old", f"{S}/old/src/cleverly/learners/density.py")
old = importlib.util.module_from_spec(spec); old.__package__ = "cleverly.learners"; sys.modules[spec.name] = old; spec.loader.exec_module(old)
shipped = new._refine
skip = {"ic_gap", "ic_gap_tail", "density", "dr", "longitudinal"}
for label, (kind, case, n, draws) in pilot.PILOTS.items():
    if kind in skip:
        continue
    if case not in law.LAWS:
        case_law = {"Gcap": "G", "Bp2": "B"}.get(case)
        if case_law is None:
            continue
    else:
        case_law = case
    reps = draws
    hit, warn_moves = [], []
    for r in range(reps):
        a = law.draw(case_law, n, pilot.seed(label, r))["A"].to_numpy()
        b = new.default_density_bins(n)
        e0, e1 = old.bin_edges(a, b), new.bin_edges(a, b)
        if e0.shape != e1.shape or not np.array_equal(e0, e1):
            hit.append(r)
            if kind == "cluster":
                flags = []
                for ref in (old._refine, shipped):
                    new._refine = ref
                    try:
                        flags.append((fits.warns(a), fits.warns_gap_disabled(a), fits.warns_eager(a)))
                    finally:
                        new._refine = shipped
                if flags[0] != flags[1]:
                    warn_moves.append((r, flags))
    print(f"{label:28s} {kind:16s} draws {reps:5d} edges changed {len(hit):4d} {hit[:8]} warning moves {warn_moves[:4]}", flush=True)
