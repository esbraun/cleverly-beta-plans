"""Mirror of both.panel: last-visit risks .945 and .999, so every follower of both plans can have the event."""
from rival import *
def dr(i):
    r=np.random.default_rng([0x401,0x999,i]); w,a=r.integers(2,size=(2,2400)); y=r.random(2400)<.2
    b=np.where(y,np.nan,(r.random(2400)<.06)*1.); z=y|(r.random(2400)<np.where(a,.945,.999))
    return pd.DataFrame(dict(W=w,A=a,B=b,Y1=y*1.,Y2=z*1.,wt=1.,late=True,both=True))
warnings.simplefilter("ignore"); c=Counter(); tr=.8*(.945-.999); first=True
for cls in (SDR,IPSI):
    for i in range(int(sys.argv[1]),int(sys.argv[2])):
        d=dr(i)
        if not d.Y2[d.B==1].all(): continue
        patch.S._set_variance=patch._old; r=fit(d,cls); e=r.estimates["msm_regimen[a]"]
        h0=hits(r)[e.name]; h=hits(r,True)[e.name]; sh=e.supplies_inference
        patch.on(); q=fit(d,cls).estimates[e.name]
        if first:
            first=False; patch.S._set_variance=patch._old
            print(i,e.psi,e.inference,e.ci if sh else None,"zero hits",h0,"endpoint hits",h); print({n:x.inference for n,x in fit(d,cls,msm=False).estimates.items()})
        c[cls.__name__,"shown today" if sh else e.inference,"rev1 withholds" if h0 else "rev1 shows","rival shows" if q.supplies_inference else "rival withholds",bool(e.ci[0]<=tr<=e.ci[1]) if sh else None]+=1
print({str(k):v for k,v in c.items()})
