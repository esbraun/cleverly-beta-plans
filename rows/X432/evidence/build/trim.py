"""Move zero-weight doses only. Compare fitted and .95 replay changes."""
from options import run
for estimator in ("L","S"):
    before=run(estimator,"plain",False)
    after=run(estimator,"plain",True)
    print(estimator,"largest fitted difference",max(abs(before-after)))
