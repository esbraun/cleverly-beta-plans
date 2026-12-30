"""Same law? Old evidence law against the study law: mean SE and data moments; same frame, same fit."""
import sys; sys.argv=["x","C4"]
src=open("/tmp/rv/refs2.py").read().split('if __name__')[0]; exec(src)
sys.path.insert(0,"/home/user/cleverly-tmle")
from tests.studies import _msm_cumulative_bound_law as S
def go(s):
    warnings.simplefilter("ignore")
    a=law(NN,np.random.default_rng([90215,s])); b=S.draw("C4",np.random.default_rng([90216,s]))
    out=[]
    for d in (a,b):
        d=d[["S","W","A1","L2","A2","Y"]]
        x=fit(d,"1e-6").estimates["msm_regimen[never]"]; y=S.fit("C4",d,1e-6,1,1).estimates["msm_regimen[never]"]
        out+= [x.psi,x.plugin_std_error,y.psi,y.plugin_std_error,*d.mean()]
    return out
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex: Z=np.array(list(ex.map(go,range(200),chunksize=5)))
    k=Z.shape[1]//2; A,B=Z[:,:k],Z[:,k:]
    print("truths",TR["never"],S.truth("C4")["never"]); print("same frame, two fits: max |diff|",abs(Z[:,[0,1,k,k+1]]-Z[:,[2,3,k+2,k+3]]).max())
    print("old",A.mean(0).round(4)); print("new",B.mean(0).round(4)); print("z",((A.mean(0)-B.mean(0))/np.sqrt((A.var(0)+B.var(0))/len(A))).round(2))
