from laws import *
import time,pickle
from joblib import Parallel,delayed
def one(name,n,j,proj):
    d,q=LAWS[name](np.random.default_rng([7392,sum(map(ord,name)),n,j]),n)
    return modes(d,q.sum(1),proj)
if __name__=="__main__":
    R=int(sys.argv[1]);res={}
    for name in sys.argv[2].split(","):
        b0=truth(name)
        for n in(200,600):
            for proj in(True,False):
                t=time.time();r=Parallel(2)(delayed(one)(name,n,j,proj) for j in range(R));res[name,n,proj]=(b0,r)
                for c,l in((0,"int"),(1,"slo")):
                    ok=[x for x in r if not any(isinstance(z,str) for z in x.values())]
                    if not ok:print(name,n,proj,"none",r[0]["base"]);continue
                    psi=np.array([x["base"][c][0] for x in ok]);line=f"{name:9s}{n:4d} {'P' if proj else 'A'} {l} fit{len(ok):4d} |"
                    for m in("base","blend","ipw","truth"):
                        a=np.array([x[m][c] for x in ok],float);sh=~np.isnan(a[:,1]);cv=(a[:,2]<=b0[c])&(b0[c]<=a[:,3])
                        line+=f" {m} show{sh.sum():4d} cov{cv[sh].mean() if sh.any() else np.nan:.3f} se{np.nanmedian(a[:,1]):.3f}"
                    logs=[x["blend"][-1] for x in ok];line+=f" | k<1 {sum(z[3]<1 for z in logs)} min{min(z[1] for z in logs):.2f} max{max(z[2] for z in logs):.2f}"
                    print(line,flush=True)
                if n==200:print("   time",round(time.time()-t,1),flush=True)
    pickle.dump(res,open("cov_"+sys.argv[2][:4]+".pkl","wb"))
