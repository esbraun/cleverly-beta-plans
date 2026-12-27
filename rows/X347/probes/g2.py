import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
W=np.where
# later covariates: horizon 1 excluded, horizon 2 ordinary; does horizon 2 move with horizon 1 in the fit?
sh=[]
for s in range(int(sys.argv[1]),int(sys.argv[2])):
    g=np.random.default_rng(s); n=1000; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w; L=(g.random(n)<.5).astype(float)
    c=panel(g,n,[W(f,0,.2),W(f,.15,.2)])
    d=pd.DataFrame(dict(W=w,A=a,L=L,Y1=(c[:,0]>0).astype(int),Y2=(c[:,1]>0).astype(int))); d.loc[d.Y1==1,"L"]=np.nan
    os.environ["X347"]="off"; row=[]
    for b in ({1:(.002,.5)},None):
      for hz in ([1,2],[2]):
        r=mk({"rule":rule,"ctl":0},"ctl",hz,targeting="one_step",pseudo_learner=LinearRegression(),**({} if b is None else dict(node_bounds=b))).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],time_varying=[[],["L"]])
        e=r.estimates["risk_regimen[rule @ t=2]"]
        cv=[v.hazard.converged for k,v in r.fits.items() if "rule" in str(k)]
        row.append((e.psi,e.plugin_std_error,e.inference,cv))
        if s==0:
          for k,v in r.estimates.items(): print(b,hz,k,v.psi,v.inference)
    print(s,"bounded shift/se %.3f"%((row[0][0]-row[1][0])/row[1][1]),row[0][2:],row[1][2:],"| free shift %.3f"%((row[2][0]-row[3][0])/row[3][1]),row[2][3],flush=True)
