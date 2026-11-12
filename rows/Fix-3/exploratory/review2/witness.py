import numpy as np, pandas as pd
from scipy import stats
D="/tmp/claude-0/-home-user/2bf8a9fd-18b9-5a4b-b74a-ac8292602c8e/scratchpad/fix3/"
z=stats.norm.ppf(.975)
for f in ("l500","l1000"):
    d=pd.read_parquet(D+f+".parquet"); w=d.pivot_table(index="seed",columns="name",values=["est","se","truth"])
    e,se,t=w["est"]["ey[1][V=2]"].values,w["se"]["ey[1][V=2]"].values,w["truth"]["ey[1][V=2]"].values
    const=(e>0.999)|(e<0.001)
    x=np.clip(e,1e-9,1-1e-9); le=np.log(x/(1-x)); lt=np.log(t/(1-t)); lse=se/(x*(1-x))
    cl=np.abs(le-lt)<=z*lse; ci=np.abs(e-t)<=z*se
    print(f, "const fits", const.sum(), "of", len(e), "| range-logit covers among const:", cl[const].sum(), "identity covers:", ci[const].sum(),
          "| median se at const %.2e, median logit-se %.2f"%(np.median(se[const]), np.median(lse[const])))
    print("   trigger-off (all shown) logit coverage %.4f ; trigger-on withheld-as-miss %.4f ; trigger-on shown-only %.4f"%(cl.mean(), (cl&~const).mean(), cl[~const].mean()))
    ea=w["est"]["ate[V=2]"].values; sa=w["se"]["ate[V=2]"].values; ta=w["truth"]["ate[V=2]"].values
    xa=(ea+1)/2; xt=(ta+1)/2; la=np.log(xa/(1-xa)); lta=np.log(xt/(1-xt)); lsa=sa/(2*xa*(1-xa))
    ca=np.abs(la-lta)<=z*lsa
    print("   ate[V=2] range-logit: all %.4f ; with inherited arm-1 constant cells as misses %.4f ; covers among const %d/%d"%(ca.mean(), (ca&~const).mean(), ca[const].sum(), const.sum()))
print("CP 99%% upper on 1/20: %.3f ; on 0/20: %.3f"%(stats.beta.ppf(.995,2,19), stats.beta.ppf(.995,1,20)))
