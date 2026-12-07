"""X178 probe 6: the E-value row of a DRTMLE fit is declared a cheap retarget but refits.

assess() and sensitivity.run_all() with no flags run every "cheap" row; on a DRTMLE fit of a binary
outcome the E-value's derived risk ratio retargets through the reduced regressions, refitting
them per fold. Counts learner fit calls (harness L0) and reads the row's declaration and its cache
entry's evictability. Run from the audit folder with PYTHONPATH=.
"""
import collections, warnings; warnings.simplefilter("ignore")
from harness import compositions, learners

fits = lambda: [c for c in learners.CALLS if c["call"] == "fit"]
comp = compositions.by_name(["point-drtmle"])[0]
res = compositions.fit(comp, learners.learner_set("L0"), n=1500)
print("fit made", len(fits()), "fit calls:", collections.Counter((c["learner"], c["cols"]) for c in fits()))
cap = res.sensitivity.capability("evalue")
print("evalue row:", cap.status, "execution", cap.execution, "cost", cap.cost)
b = len(fits()); rep = res.assess()
new = fits()[b:]
print("assess() with no flags made", len(new), "fit calls:", collections.Counter((c["learner"], c["cols"]) for c in new))
print("assess header:", str(rep.summary()).splitlines()[2:4])
for e in res.assessment_cache.info():
    if "evalue" in e.operation: print("cache:", e.operation, "evictable", e.evictable)
# the same estimand fitted by TMLE: the E-value is derived without any fit
base = compositions.by_name(["point-ate-crossfit"])[0]
r2 = compositions.fit(base, learners.learner_set("L0"), n=1500)
b = len(fits()); r2.sensitivity.evalue(); print("TMLE fit: E-value made", len(fits()) - b, "fit calls")
