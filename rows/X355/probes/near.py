"""A late start is possible but rare: start = rate per visit. In sample and on five folds. Coverage of the plug-in interval by followers of the late history."""
import proto,sys
from late2 import *
def one(a):
    st,k,s=a; proto.LOG.clear(); d=draw_c(2000,s,st); m=int(((d.A1==0)&(d.A2==1)).sum())
    try: r=fitc(d,mk(*P),"hazard",simultaneous=False,n_folds=k)
    except Exception as e: return st,k,m,np.nan,np.nan,np.nan,type(e).__name__
    e=r.estimates["risk_regimen[late @ t=3]"]; t=truth(*P); z=(e.psi-t)/e.plugin_std_error
    return st,k,m,z,abs(z)<1.96,proto.LOG[0][2],e.inference
if __name__=="__main__":
    J=[(st,k,s) for st in (0.,.002,.01,.03) for k in (1,5) for s in range(int(sys.argv[1]))]
    with ProcessPoolExecutor(4) as ex_: R=pd.DataFrame(list(ex_.map(one,J,chunksize=4)),columns="st k m z cov D inf".split())
    R.to_csv("near.csv"); R["mbin"]=pd.cut(R.m,[-1,0,1,3,10,1000]).astype(str); R["wh"]=R.inf!="influence_curve"; pd.set_option("display.width",200)
    print(R.groupby(["k","st","mbin"]).agg(z=("z","mean"),sd=("z","std"),cov=("cov","mean"),flag=("D",lambda x:(x>=10).mean()),withheld=("wh","mean"),N=("z","count")).round(3).to_string())
