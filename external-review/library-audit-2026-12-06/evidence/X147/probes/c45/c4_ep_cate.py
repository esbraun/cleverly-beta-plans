"""X147 C4: EP CATE fits that return no estimates (fuzz 12-16)."""
import sys, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, sys.argv[1])
import cleverly
from harness import data, fuzzer

case = next(c for c in fuzzer.CASES if c.name == "point-bin-bin")
frame, truth = data.make(case.family, **{**case.data, "n": 600, "seed": 0, "n_truth": 5000})
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design))
eff = study.identify(fuzzer._estimand("cate"))
print(repr(fuzzer._estimand("cate")))
for opts in ({}, {"n_jobs": 2}):
    res = eff.estimate("ep", **fuzzer._learners(case, frame), **opts)
    print(type(res).__name__, opts)
    f = res.to_frame()
    print("to_frame shape", f.shape, list(f.columns)[:12])
    print("estimates attr:", getattr(res, "estimates", "n/a") if not hasattr(res, "estimates") or len(getattr(res, "estimates", {})) < 5 else "len %d" % len(res.estimates))
    try:
        print(res.summary())
    except Exception as e:
        print("summary raised", type(e).__name__, e)
