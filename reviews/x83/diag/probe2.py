import sys, warnings; sys.path.insert(0, sys.argv[1]); warnings.simplefilter("ignore")
from diag import fit
from tests.studies import drtmle_foldwise as s
from tests.studies.evidence.seeds import stream_seed
frame, truth = s.draw_paper("treatment_correct", 3000, stream_seed(s.STUDY, "x83_diag", "spline_reduced", 0))
for kind, rc in [("spline5","foldwise"),("spline5","pooled")]:
    res = fit(frame, kind, rc); red = res.repeats[0].fluctuations["mean"].reduction if hasattr(res.repeats[0],'fluctuations') else res.fluctuations["mean"].reduction
    print(kind, rc, red.exit_reason, red.rounds, red.converged, red.failure, res.estimates["ate"].psi-truth["ate"])
    for row in red.trace[::5]+red.trace[-3:]: print("   ", ["%.3g"%x for x in row])
