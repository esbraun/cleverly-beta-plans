"""Registered property draws of the score-assessment study, refitted by one tree.  argv: out part parts"""
import sys, pickle, warnings; warnings.simplefilter("ignore")
from tests.studies import score_assessment as sa, score_assessment_properties as pr
from tests.studies.evidence.schema import reported_inference
out, part, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = {}
for g in sa.GROUPS:
    N = {"paired_crr_dr_4k": 200, "paired_crr_4k": 120, "single_crr_4k": 60}.get(g.label, 8)
    if g.label.endswith("crr_2k"): continue
    for i in range(part, N, parts):
        frame, truth = pr._draw(g.label, i)
        try: f = sa.fit_group(g, frame, random_state=i)
        except Exception as x: R[g.label, i] = str(x)[:80]; continue
        R[g.label, i] = f["reduced"], {k: (e.psi, *reported_inference(e), e.support.label, truth[k]) for k, e in f["estimates"].items()}
pickle.dump(R, open(f"{out}.{part}", "wb"))
