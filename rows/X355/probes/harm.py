"""Structural zero: coverage of the shipped fit against the demand D of the unseen history. Policy mass of late start varies."""
import proto
from late2 import *
def one(a):
    n,late_p,s=a; proto.LOG.clear(); P=(.5,late_p,.8)
    try: r=fitc(draw_c(n,s),mk(*P),"hazard",simultaneous=False)
    except Exception as e: return n,late_p,np.nan,np.nan,np.nan,np.nan,str(e)[:60]
    e=r.estimates["risk_regimen[late @ t=3]"]; c=r.estimates["ate_regimen[late vs never @ t=3]"]; t=truth(*P); t0=truth(0,0,0)
    ci=e.ci or (np.nan,)*2; cc=c.ci or (np.nan,)*2
    return n,late_p,proto.LOG[0][2],(e.psi-t)/e.plugin_std_error,ci[0]<=t<=ci[1],cc[0]<=t-t0<=cc[1],e.inference
if __name__=="__main__":
    jobs=[(n,d/(.45*.87*n/2*1.0),s) for n in (300,1000,4000) for d in (0.5,3,10,20,30,60) for s in range(150) if d/(.45*.87*n/2)<1]
    with ProcessPoolExecutor(4) as ex_: R=pd.DataFrame(list(ex_.map(one,jobs,chunksize=8)),columns="n late D z cov covd inf".split())
    R.to_csv("harm.csv"); pd.set_option("display.width",200)
    print(R.groupby(["n","late"]).agg(D=("D","mean"),bias_se=("z","mean"),sdz=("z","std"),cov=("cov","mean"),covd=("covd","mean"),N=("z","count")).round(3)); print(R.inf.value_counts())
