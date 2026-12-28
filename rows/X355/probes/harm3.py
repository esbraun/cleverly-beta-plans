"""Late-start law, the policy's share of late starts varied. B = U*sigma/SE, sigma = sqrt(psi(1-psi)), against bias and coverage."""
import proto2 as proto, sys
from late2 import *
def one(a):
    n,l,s,m=a; proto.LOG.clear(); proto.MODE=m; P=(.5,l,.8); t=truth(*P); t0=truth(0,0,0)
    try: r=fitc(draw_c(n,s),mk(*P),m,simultaneous=False)
    except Exception as e: return (n,l,m)+(np.nan,)*6
    e=r.estimates["risk_regimen[late @ t=3]"]; c=r.estimates["ate_regimen[late vs never @ t=3]"]; U=proto.LOG[0][1]; se,sc=e.plugin_std_error,c.plugin_std_error; sg=(e.psi*(1-e.psi))**.5
    return n,l,m,U*n**.5,U*sg/se,(e.psi-t)/se,abs(e.psi-t)<1.96*se,U*sg/sc,abs(c.psi-t+t0)<1.96*sc
if __name__=="__main__":
    k=int(sys.argv[1]); m=sys.argv[2]
    J=[(n,min(d/(.45*n/2),.95),s,m) for n in (300,1000,4000) for d in (0.5,.8,1.5,3) for d in (d*n**.5*.25,) for s in range(k)]
    with ProcessPoolExecutor(3) as e: R=pd.DataFrame(list(e.map(one,J,chunksize=4)),columns="n l m d B z cov Bc covc".split())
    R.to_csv(f"harm3_{m}.csv"); C=[-1,.25,.5,.75,1,1.5,2,3,99]; R["b"]=pd.cut(R.B,C); R["bc"]=pd.cut(R.Bc,C)
    print(m,R.groupby(["n","b"],observed=True).agg(B=("B","mean"),bias=("z","mean"),cov=("cov","mean"),N=("z","count")).round(2).to_string()); print(R.groupby("bc",observed=True).agg(cov=("covc","mean"),N=("covc","count")).round(2).to_string(),R.groupby("b",observed=True).agg(cov=("cov","mean"),N=("cov","count")).round(2).to_string())
