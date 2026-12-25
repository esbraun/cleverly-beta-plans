import sys,warnings; warnings.simplefilter('ignore')
sys.path.insert(0,'.')
from tests.studies import canonical_ctmle_oat_per_arm_parametric as S
P=("ey_obs","par","paf")
mx=0;lab=set()
for s in range(12):
    f=S.sample("binary_active",[500,1500][s%2],s)
    a=S.fit_cleverly(f,S.Fit("m",estimands=S.BINARY_ESTIMANDS)); b=S.fit_cleverly(f,S.Fit("m",estimands=S.BINARY_ESTIMANDS+P))
    for k in S.BINARY_ESTIMANDS:
        x,y=a[k],b[k]
        mx=max(mx,abs(x.psi-y.psi),abs(x.std_error-y.std_error),abs(x.ci[0]-y.ci[0]),abs(x.ci[1]-y.ci[1]))
        lab.add((k,x.support.row,x.support.label,y.support.row,y.support.label))
print(mx,sorted(lab)); print(b['rr'].support.reason[:500])
