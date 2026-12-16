"""X147 C4: ipw and parametric_gformula never fitted in the fuzz grid; fit them with only the
learners they take (fuzz 12-16)."""
import sys, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, sys.argv[1])
import cleverly
from harness import data, fuzzer

case = next(c for c in fuzzer.CASES if c.name == "long-codes")
frame, truth = data.make(case.family, **{**case.data, "n": 600, "seed": 0, "n_truth": 5000})
study = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(**truth.design))
learners = fuzzer._learners(case, frame)
for est in ("regime_mean", "regime_contrast"):
    eff = study.identify(fuzzer._estimand(est))
    for method, drop in (("ipw", ("outcome_learner", "pseudo_learner")),
                         ("parametric_gformula", ("pseudo_learner",)),
                         ("parametric_gformula", ("pseudo_learner", "censoring_learner"))):
        kw = {k: v for k, v in learners.items() if k not in drop}
        try:
            res = eff.estimate(method, **kw)
            f = res.to_frame()
            print(est, method, sorted(kw), "FIT", f.shape, list(f.get("support", []))[:2])
        except Exception as e:
            print(est, method, sorted(kw), type(e).__name__, str(e)[:300])
