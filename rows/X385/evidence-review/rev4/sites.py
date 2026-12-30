"""A small group with its own indicator, ordinary gamma cost. Group coefficient and the intercept under two codings."""
from h import *
print("size coding term | flagged | shown hits among flagged | shown hits among unflagged")
for size in (4,8,12,20,40):
  for coding in ("reference","effect"):
    c=np.zeros((2,5),int)
    for s in range(60):
        g=np.random.default_rng(988500+s); n=600; a=g.integers(2,size=n); w=g.random(n); S=(np.arange(n)<size)*1.
        y=g.gamma(2,2.5,n); df=pd.DataFrame(dict(A=a,S=S,W=w,Y=y))
        def design(l,t,h):
            q=np.asarray(h["S"]); return np.c_[np.ones_like(q),q if coding=="reference" else 2*q-1]
        r=fit(df,design,("base","site")); P=fparts(C["d"],C["m"])
        for j,(t,tr) in enumerate((("base",5),("site",0))):
            e=r.estimates[f"msm_regimen[{t}]"]; f=flagged(P,j,y,a); sh=e.supplies_inference; hit=sh and e.ci[0]<=tr<=e.ci[1]
            c[j]+=[f,f and sh,f and hit,(not f) and sh,(not f) and hit]
    for j,t in enumerate(("base","site")): print(size,coding,t,"|",c[j][0],"|",c[j][1],c[j][2],"|",c[j][3],c[j][4],flush=True)
