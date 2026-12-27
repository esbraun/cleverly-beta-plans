import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
def tv(tag,h1,h2,bounds=None,wt=False,regs=None,n=1200,seed=2):
    g=np.random.default_rng(seed); w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
    L=(g.random(n)<.5).astype(float); c=panel(g,n,[h1(f,a),h2(f,a)])
    d=pd.DataFrame(dict(W=w,A=a,L=L,wt=g.uniform(.5,2,n),Y1=(c[:,0]>0).astype(int),Y2=(c[:,1]>0).astype(int))); d.loc[d.Y1==1,"L"]=np.nan
    fx=dict(time_varying=[[],["L"]]); 
    if wt: fx["weights"]="wt"
    kw={} if bounds is None else dict(node_bounds=bounds)
    go(tag,d,regs or {"rule":rule,"ctl":0},"ctl",[1,2],["Y1","Y2"],("drop",),fx=fx,targeting="one_step",pseudo_learner=LinearRegression(),**kw)
W=np.where
tv("tv zero",lambda f,a:W(f,0,.2),lambda f,a:W(f,0,.2))
tv("tv zero lower bound .002",lambda f,a:W(f,0,.2),lambda f,a:W(f,0,.2),{1:(.002,.5),2:(.002,.5)})
tv("tv full weighted",lambda f,a:W(f,.3,.2),lambda f,a:W(f,1.,.2),wt=True)
