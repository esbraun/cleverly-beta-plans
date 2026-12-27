import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
W=np.where
g=np.random.default_rng(3); n=1000; w=g.integers(0,2,n); a=W(w==1,0,g.integers(0,2,n)); L=g.integers(0,2,n)
c=panel(g,n,[W(a==1,.2,0.),W(a==1,.2,0.)])
d=pd.DataFrame(dict(W=w,A=a,L2=W(c[:,0]>0,np.nan,L),Y1=(c[:,0]>0)*1,Y2=(c[:,1]>0)*1))
os.environ["X347"]="off"
for tag,kw in (("tv",{}),):
    r=mk({"rule":rule,"ctl":0,"one":1} if len(sys.argv)>1 else {"rule":rule},"rule",[1,2],targeting="one_step",pseudo_learner=LinearRegression()).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],time_varying=[[],["L2"]]); show(tag,r)
