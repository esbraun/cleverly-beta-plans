import sys, warnings; sys.path.insert(0, sys.argv[1]); warnings.simplefilter("ignore")
from diag import fit
from tests.studies import drtmle_foldwise as s
from tests.studies.evidence.seeds import stream_seed
frame, truth = s.draw_paper("treatment_correct", 3000, stream_seed(s.STUDY, "x83_diag", "spline_reduced", 0))
for kind, rc in [("spline5","foldwise"),("spline5","pooled"),("glm","foldwise")]:
    res = fit(frame, kind, rc)
    fl = res.fluctuations if hasattr(res, "fluctuations") else res.repeats[0].fluctuations
    print(kind, rc, type(fl), list(fl.keys()) if hasattr(fl,'keys') else fl)
    for k,v in (fl.items() if hasattr(fl,'items') else []):
        red = getattr(v, "reduction", None)
        if red is not None:
            print(" ", k, red.exit_reason, getattr(red,'rounds',None), len(getattr(red,'trace',[]) or []))
