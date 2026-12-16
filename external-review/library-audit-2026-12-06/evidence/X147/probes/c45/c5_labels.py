"""X147 C5: fits whose label is set outside the support rows (crosscheck, 12-16)."""
import sys, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, sys.argv[1])
import cleverly
from harness import data, fuzzer
from harness import learners as L

for case_name, est, opts in [("point-dose-bin", "dose_curve", {}), ("med-binary", "med_interventional", "q"),
                             ("med-binary", "med_natural", "q")]:
    case = next(c for c in fuzzer.CASES if c.name == case_name)
    frame, truth = data.make(case.family, **{**case.data, "n": 600, "seed": 0, "n_truth": 5000})
    keys = {k: v for k, v in truth.design.items() if k not in case.design_drop}
    keys.update(case.design_extra)
    study = cleverly.CausalStudy(frame, design=getattr(cleverly, case.design)(**keys))
    eff = study.identify(fuzzer._estimand(est))
    kw = fuzzer._learners(case, frame)
    if opts == "q":
        y = frame[truth.design["outcome"]]
        kw["q_bounds"] = (float(y.min()), float(y.max()))
    res = eff.estimate("tmle", **kw)
    f = res.to_frame()
    cols = [c for c in f.columns if "support" in c or c in ("estimand", "name")]
    print(case_name, est, type(res).__name__)
    print(f[cols].head(4).to_string())
    print()
