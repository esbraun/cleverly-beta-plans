from check import *
from time import process_time

def sample(j,i,b=4):
    n,q,p,o=laws[j] if j<5 else (1000,.02,.005,.4)
    g=stream(j,b,i)
    f=data(g,n,q,p,o)
    kw={}
    truth=q*p+(1-q)*o
    if j==5:
        f=pd.concat([f]*3,ignore_index=True)
        f["G"]=np.arange(len(f))%n
        kw=dict(id="G")
    if j==6:
        f["H"]=1.
        f.loc[:5,"H"]=30.
        f.loc[:5,["W","A"]]=[.999,1]
        f.loc[:5,"Y"]=g.binomial(1,.5,6)
        kw=dict(weights="H")
        truth=(994*truth+90)/1174
    if j==8:
        q=.15
        on=f.W>1-q
        f.loc[on,"A"]=g.binomial(1,.015,on.sum())
        f.Y=g.binomial(1,np.where(on&(f.A==1),.5,.4))
        truth=.415
    if not flat(f,q): return
    e=fit(f,q,5 if j==7 else 1,**kw).estimates["ey_regimen[rule]"]
    s=assess(e)
    a=e._before_level
    if a is None and j==5:
        # Replay without the proper level check only.
        import cleverly.longitudinal.estimator as le
        from unittest.mock import patch
        with patch.object(le,"constant_levels",return_value=()):
            a=fit(f,q,**kw).estimates[e.name]
    def read(t):
        if t is None or not t.supplies_inference: return (0,0,0.)
        return (1,int(t.ci[0]<=truth<=t.ci[1]),np.ptp(t.ci))
    return (*read(e),*read(a),*read(s[1] if s else None))

if __name__=="__main__":
    for j in range(9):
        start=process_time()
        n=300 if j<5 else 100 if j!=6 else 5000
        rows=[v for i in range(n) if (v:=sample(j,i))]
        print(j,n,len(rows),np.sum(rows,axis=0),process_time()-start,flush=True)
