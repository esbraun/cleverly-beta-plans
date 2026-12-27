import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
# two nodes: rule followers with W=1 are censored-free; stratum W=1,A=1 all leave through cause 2 at node 1; level 1 non-followers have cause 1 at node 2
g=np.random.default_rng(1); n=1000; w=(g.random(n)<.3).astype(int); a=g.integers(0,2,n); f=a==w
H=lambda p,q: np.column_stack([np.broadcast_to(p,n),np.broadcast_to(q,n)])
h1=H(0.,np.where(f&(a==1),1.,np.where(a==1,.1,0.1))); h2=H(np.where(a==1,.2,0.),.1)
c=panel(g,n,[h1,h2]); d=pd.DataFrame(dict(W=w,A=a,**{f"Y{k+1}_{j}":(c[:,k]==j).astype(int) for k in range(2) for j in (1,2)}))
go("cause1",d,{"rule":rule},"rule",[2],{"c1":["Y1_1","Y2_1"],"c2":["Y1_2","Y2_2"]})
