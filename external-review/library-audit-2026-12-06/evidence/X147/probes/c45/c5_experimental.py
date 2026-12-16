"""X147 C5: reasons on fits matched to a row but labelled experimental (crosscheck, 12-16)."""
import sys, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, sys.argv[1])
import cleverly
from harness import data, fuzzer

for case_name, est, opt in [("point-bin-bin", "ate", "in_sample"), ("point-weak-overlap", "att", "default"),
                            ("point-multi-bin", "mean2", "in_sample"), ("point-case-control", "ate", "in_sample")]:
    case = next(c for c in fuzzer.CASES if c.name == case_name)
    frame, truth = data.make(case.family, **{**case.data, "n": 600, "seed": 0, "n_truth": 5000})
    keys = {k: v for k, v in truth.design.items() if k not in case.design_drop}
    if case.frame_hook:
        keys.update(case.frame_hook(frame))
    study = cleverly.CausalStudy(frame, design=getattr(cleverly, case.design)(**keys))
    eff = study.identify(fuzzer._estimand(est))
    kw = {**fuzzer._learners(case, frame), **fuzzer.OPTIONS[opt]}
    f = eff.estimate("tmle", **kw).to_frame()
    print(case_name, est, opt, "|", f["support"].iloc[0], "|", f.get("support_reason", [None]).iloc[0])
