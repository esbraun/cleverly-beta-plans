from proto import *
from cleverly.validation import score_check
from cleverly.fluctuation._score import residual_se
from cleverly.inference.influence import ParameterEstimate
# the same fit read with a variance 1.53 times as large in every reader that takes plugin_std_error (what a missed reader would show)
d,g=law(1000,1)
for stop in ("relative","scaled_var"):
    try: res=fit(d,g,stopping=stop,cv_evaluation=False) if stop!="relative" else fit(d,g,cv_evaluation=False)
    except Exception as e:
        print(stop,type(e).__name__,str(e)[:200]); continue
    k=list(res.estimates)[0]; e=res.estimates[k]; c=score_check(res)
    print(stop,"residual/SE %.3g"%residual_se(e),[ (r.name,r.kind,"%.3g"%r.threshold,"%.4g"%r.std_error) for r in c.rows])
import inspect; print([p for p in inspect.signature(TMLE.__init__).parameters if "stop" in p or "band" in p or "rule" in p])
