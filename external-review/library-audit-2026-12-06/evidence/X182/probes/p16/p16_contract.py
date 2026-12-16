"""Missing-outcome arm-indexed contract rows: the code of each check, read before any learner."""
import csv, sys, warnings
sys.path.insert(0, ".")
warnings.simplefilter("ignore")
import cleverly as cl
from cleverly.data import CausalData
import tests.unit.test_arm_indexed_stacked_mar as T
# doc table order -> (doc line, stated code, refuses)
DOC = [("ctmle","implementation_gap",True),("linear-fluctuation","implementation_gap",False),
 ("one-step","implementation_gap",False),("target-weights","implementation_gap",False),
 ("fold-evaluation","implementation_gap",False),("att-atc","implementation_gap",False),
 ("continuous-without-q-bounds","invalid_declaration",True),("split-plan","implementation_gap",False),
 ("repeats","implementation_gap",False),("fold-targeting","implementation_gap",True),
 ("weights","implementation_gap",False),("clusters","implementation_gap",False),
 ("baseline-strata","implementation_gap",False),("bootstrap","inference_gap",False)]
start = int(sys.argv[2])  # doc line of order 1
w = csv.writer(open(sys.argv[1], "w", newline="")); w.writerow(["line","stated","got","status","message"])
for i, (rid, stated, refuses) in enumerate(DOC):
    line = start + i
    if rid == "att-atc":
        row, est = None, ("att",)
    else:
        row, est = T.BY_ID[rid], ("ate",)
    engine, settings, roles, frame = T._engine_setup(row, estimands=est, stratify="none")
    try:
        est_obj = engine(**settings)
        conds = est_obj._preflight_fit_configuration(CausalData.from_frame(frame, **roles)).conditions
        got = ";".join(sorted({c.reason.value for c in conds})) or "no condition"
        msg = " | ".join(c.message()[:120] for c in conds)
        kind = "experimental"
    except cl.CleverlyError as e:
        got = e.refusal.reason.value if getattr(e, "refusal", None) else "uncoded"
        msg = str(e)[:200]; kind = "refused"
    ok = (got == stated) and ((kind == "refused") == refuses)
    w.writerow([line, stated, got, "pass" if ok else "check", f"{kind}: {msg}"])
    print(line, rid, stated, got, kind, "pass" if ok else "CHECK", msg[:120])
