"""Sized rule counted in independent units: does any law show intervals that fail?
hetero: a tenth of the rows is rarely treated and carries all the risk. clus p: whole-cluster fate."""
from rival import *
import clus
from cleverly import _model_scope
def ushare(res,name,g=None):
    m=res.msm_fits[0]; a=np.linalg.inv(m.projection.jacobian)[list(m.model.terms).index(name[12:-1])]; w=m.fits[0].obs_weights; x=np.asarray(m.model.design); eta={}
    for k,f in enumerate(m.fits):
        for t in constant_nodes(f):
            s=f.scored_nodes[t-1]; eta[t]=eta.get(t,0.)+w*m.model.weights[:,k]*np.where(s.trained_on,s.clever,0.)*(x[:,k]@a)
    miss=0.
    for v in eta.values():
        v=np.abs(v) if g is None else np.bincount(g,np.abs(v)); s=v**2
        if s.sum()>0: miss+=min(.25,3/(s.sum()**2/(s**2).sum()))*s.sum()
    miss/=len(w)**2; return miss/(miss+res.estimates[name].plugin_std_error**2)
def het(i,n,share,pt,risk):
    r=np.random.default_rng([0x401,0xAD,i]); w=(r.random(n)<share)*1; a=(r.random(n)<np.where(w==1,pt,.5))*1
    y=r.random(n)<.2; z=y|(r.random(n)<np.where(a==1,np.where(w==1,risk,0.),.2))
    return pd.DataFrame(dict(W=w,A=a,B=np.where(y,np.nan,0.),wt=1.,Y1=y*1.,Y2=z*1.))
if __name__=="__main__":
    warnings.simplefilter("ignore"); kind=sys.argv[1]; N=int(sys.argv[2]); arg=[float(v) for v in sys.argv[3:]]; c=Counter()
    for i in range(N):
        if kind=="het":
            d=het(i,int(arg[0]),*arg[1:]); g=None; tr=.8*(arg[1]*arg[3]-.2)
        else: d=clus.dr(i,G=int(arg[1]),p=arg[0]); g=d.g.to_numpy(); tr=.8*(arg[0]-.2)
        if d.Y2[(d.A==1)&(d.Y1==0)].any(): continue
        r=(fit(d,SDR) if kind=="het" else clus.ft(d)); e=r.estimates["msm_regimen[a]"]
        if not e.supplies_inference: c[e.inference]+=1; continue
        c["sized shows" if ushare(r,e.name,g)<=.1 else "sized withholds",bool(e.ci[0]<=tr<=e.ci[1])]+=1
    print(sys.argv[1:],{str(k):v for k,v in c.items()},flush=True)
