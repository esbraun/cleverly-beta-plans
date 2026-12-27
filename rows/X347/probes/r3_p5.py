import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
W=np.where
g=np.random.default_rng(5); n=800; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
c=panel(g,n,[W(f,.3,.2),W(f,1,.2)]); d=pd.DataFrame(dict(W=w,A=a,**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(2)}))
for b in ({1:(0.,1.),2:(0.,1.)},{2:(.05,1.)}):
  go(str(b),d,{"rule":rule},"rule",[2],["Y1","Y2"],("off","drop"),node_bounds=b)
