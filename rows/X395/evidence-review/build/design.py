"""Review probe: the study's own fits on a fresh root, read by my own rule and by wrong rules."""
import sys, math, warnings
from dataclasses import replace
import numpy as np, pandas as pd
from scipy.stats import norm, t as T
from tests.studies import static_arm_rr_interval as s
warnings.filterwarnings("ignore")
s.SMOKE = 39570277
law, n = sys.argv[1], int(sys.argv[2])
b, a = s.LAWS[law][2:4]; truth = math.log(a / b); z = norm.isf(.025); K = 2*z*z+1
out = []
for i in range(1, n + 1):
    e = s.fit(law, 1, i, smoke=True)
    r = dict(law=law, i=i, label=e.support.label, status=e.inference, shown=int(e.supplies_inference))
    if r["shown"]:
        A = e.acceleration; sd = math.sqrt(e.variance); m = e.residual_margin or 0; x = e.log_psi
        t = z if e.effective_df is None else T.isf(.025, e.effective_df)
        t5 = T.isf(.025, max(e.small_sample_df, 5)) if e.small_sample_df else np.nan
        on = 2*abs(A) > sd
        def lim(up, dn, tt): return x - sd*(tt+dn) - m, x + sd*(tt+up) + m
        rules = dict(base=lim(0,0,t), mine=lim(max(0,A*K),max(0,-A*K),t) if on else lim(0,0,t),
            swapped=lim(max(0,-A*K),max(0,A*K),t) if on else lim(0,0,t),
            wide_t=lim(max(0,A*K),max(0,-A*K),t5) if on else lim(0,0,t),
            signed=lim(max(0,A*K),0,t) if 2*A > sd else lim(0,0,t),
            always=lim(max(0,A*K),max(0,-A*K),t), both=lim(abs(A*K),abs(A*K),t) if on else lim(0,0,t),
            nothree=lim(max(0,A*K)/3,max(0,-A*K)/3,t) if on else lim(0,0,t))
        lib = np.log(e.ci); r["err"] = max(abs(lib - rules["mine"])); r["on"] = int(on); r["libon"] = int(e.reads_skew_t)
        w0 = rules["base"][1]-rules["base"][0]
        for k,(l,h) in rules.items():
            r[k+"_cov"]=int(l<=truth<=h); r[k+"_ab"]=int(l>truth); r[k+"_be"]=int(h<truth); r[k+"_len"]=(h-l)/w0-1
    out.append(r)
pd.DataFrame(out).to_csv(f"design-{law}-{n}.csv", index=False)
