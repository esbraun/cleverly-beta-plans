from e import *
g=np.random.default_rng(5); n=800; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
def D(c,**k): return pd.DataFrame(dict(W=w,A=a,**k,**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(c.shape[1])}))
R={"rule":rule,"ctl":0};S={"trt":1,"ctl":0}
m=("off","drop")
which=sys.argv[1]
if which=="full":
    c=panel(g,n,[np.full(n,.3),np.where(f,1,.2)])
    go("full2",D(c),R,"ctl",[2],["Y1","Y2"])
    go("full2 b1",D(c),R,"ctl",[2],["Y1","Y2"],m,node_bounds={1:(0.,.6)})
    go("full2 b2",D(c),R,"ctl",[2],["Y1","Y2"],m,node_bounds={2:(0.,.6)})
    go("full2 alone b2",D(c),{"ctl":0},"ctl",[2],["Y1","Y2"],("drop",),node_bounds={2:(0.,.6)})
    go("full2 onestep b2",D(c),R,"ctl",[2],["Y1","Y2"],("drop",),node_bounds={2:(0.,.6)},targeting="one_step")
else:
    c=panel(g,n,[np.where(f,0,.05),np.where(f,0,.05)])
    b={1:(.002,.5),2:(.002,.5)}
    go("zero b",D(c),R,"ctl",[1,2],["Y1","Y2"],m,node_bounds=b)
    go("zero b alone",D(c),{"ctl":0},"ctl",[1,2],["Y1","Y2"],("drop",),node_bounds=b)
    c=panel(g,n,[np.where(a==1,0,.05),np.full(n,.05)])
    go("static zero b",D(c),S,"ctl",[1,2],["Y1","Y2"],m,node_bounds=b)
    c=panel(g,n,[np.where(a==1,0,.05),np.where(a==1,0,.05)])
    go("static zero",D(c),S,"ctl",[1,2],["Y1","Y2"],m)
