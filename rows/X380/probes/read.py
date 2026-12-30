import pickle,sys,numpy as np; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
from scipy.stats import t as T
from tests.studies import few_cluster_longitudinal_msm as msm
def load(f):
    o=[r for r in pickle.load(open(f,"rb"))]; return [r for r in o if len(r)>2],[r for r in o if len(r)==2]
if __name__=="__main__":
  for f in sys.argv[1:]:
    ok,bad=load(f); cfg,name=[(c,n) for c in msm.FITS for n in msm.DESIGNS if f"sw_{c}_{n}_" in f][0]
    tr=np.concatenate(list(msm.coefficient_truths(name,msm.FITS[cfg][2]).values()))
    est=np.array([r[1] for r in ok]); df=np.array([r[2] for r in ok]); lostm=np.array([r[5]["main"] for r in ok]); ddf=np.array([r[4] for r in ok])
    print("\n",f.split("sw_")[1],"ok",len(ok),"lost",len(bad)); shown=np.isfinite(df)&(ddf>=2)
    for k in ok[0][3]:
        se=np.array([r[3][k] for r in ok]); lo=np.array([r[5][k] for r in ok]); med=np.median(se,0); q=se/med
        s=shown&(lo<=.01); h=T.ppf(.975,np.where(np.isfinite(df),df,1e6)); cov=np.abs(est-tr)<=h*se
        c=np.array([cov[s[:,j],j].mean() for j in range(se.shape[1])]); ratio=np.array([np.sqrt(np.mean(se[s[:,j],j]**2))/est[s[:,j],j].std() for j in range(se.shape[1])])
        print(f"  {k:7s} >3,5,10,30: {[int((q[s_]>x).sum()) for s_ in [np.arange(len(q))] for x in (3,5,10,30)]} withheld by loss {np.mean((lo>.01)&shown):.4f} cover {np.round(c,3)} rms/sd {np.round(ratio,2)} len {np.round([np.mean((h*se)[s[:,j],j]) for j in range(se.shape[1])],3)}")
