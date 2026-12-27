from e import *
g=np.random.default_rng(5); n=800; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
def D(c,**k): return pd.DataFrame(dict(W=w,A=a,**k,**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(c.shape[1])}))
R={"rule":rule,"ctl":0}
print("## static arm full at node 2, partial node 1")
c=panel(g,n,[np.full(n,.3),np.where(a==1,1,.2)]); go("static-full",D(c),{"trt":1,"ctl":0},"ctl",[1,2],["Y1","Y2"])
print("## rule full at node 2, partial node 1; node 3 has no follower")
c=panel(g,n,[np.full(n,.3),np.where(f,1,.2),np.full(n,.2)]); go("rule-full3",D(c),R,"ctl",[2,3],["Y1","Y2","Y3"])
c2=c[:,:2]; go("rule-full2",D(c2),R,"ctl",[2],["Y1","Y2"])
go("rule-full2 bound node1 only",D(c2),R,"ctl",[2],["Y1","Y2"],("off","drop"),node_bounds={1:(0.,.6)})
c=panel(g,n,[np.full(n,.3),np.where(a==1,1,.2)])
go("static-full bound node1 only",D(c),{"trt":1,"ctl":0},"ctl",[2],["Y1","Y2"],("off","drop"),node_bounds={1:(0.,.6)})
