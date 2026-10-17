import sys, time; sys.path.insert(0, sys.argv[1])
import law
from law import *
n=int(sys.argv[2])
plans = P.regimens(P.LABELS, TAU)
for coef in [(2.6,0.8,-0.5,0.2),(1.5,1.5,-0.8,0.3),(1.0,2.0,-1.0,0.3)]:
    f = sample_c(n, 11, coef=coef)
    cens_share = 1-f[f"C{TAU}"].mean()
    cc = f[f[f"C{TAU}"]==1].drop(columns=[f"C{t}" for t in range(1,TAU+1)])
    t0=time.time()
    r_cc = CausalStudy(cc, design=design(cens=False)).identify(RegimeContrast(plans, reference="natural_prices")).estimate(method=method(cens=False))
    r_ok = CausalStudy(f, design=design()).identify(RegimeContrast(plans, reference="natural_prices")).estimate(method=method())
    out=[]
    for lab in ("price_up","price_down"):
        k=f"ate_regimen[{lab} vs natural_prices]"
        out.append(f"{lab}: truth {P.truth(3,f'ate[{lab}]'):.4f} cc {r_cc[k].psi:.4f} modeled {r_ok[k].psi:.4f} se {r_ok[k].std_error:.4f}")
    lv = f"{r_cc['ate_regimen[price_up vs natural_prices]'].psi:.4f}"
    print(coef, "cens", round(cens_share,3), "|", " | ".join(out), "| s", round(time.time()-t0,1))
    sup = r_ok.diagnostics.support().rows
