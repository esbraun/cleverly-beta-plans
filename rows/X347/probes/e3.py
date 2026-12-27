from e import *
g=np.random.default_rng(8); n=1000; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
R={"rule":rule,"ctl":0}
def D2(c): return pd.DataFrame(dict(W=w,A=a,**{f"Y{k+1}_{j}":(c[:,k]==j).astype(int) for k in range(c.shape[1]) for j in (1,2)}))
O=lambda T:{"c1":[f"Y{k+1}_1" for k in range(T)],"c2":[f"Y{k+1}_2" for k in range(T)]}
def H(p,q): return np.column_stack([np.broadcast_to(p,n),np.broadcast_to(q,n)])
print("## cause 1 absent among followers"); c=panel(g,n,[H(np.where(f,0,.1),.1),H(np.where(f,0,.1),.1)]); go("cr0",D2(c),R,"ctl",[1,2],O(2))
print("## limit 1 for cause 1, other cause absent"); c=panel(g,n,[H(np.where(f,.3,.1),np.where(f,0,.1)),H(np.where(f,1,.1),np.where(f,0,.1))]); go("cr1",D2(c),R,"ctl",[1,2],O(2))
print("## static arm limit 1 cause 1"); c=panel(g,n,[H(np.where(a==1,.3,.1),np.where(a==1,0,.1)),H(np.where(a==1,1,.1),np.where(a==1,0,.1))]); go("crs",D2(c),{"trt":1,"ctl":0},"ctl",[1,2],O(2))
print("## all followers fail of cause 2 at node 1"); 
print("## 1 minus 0"); 
flip=DynamicRegimen("flip",(lambda h: 1-np.asarray(h["W"]).astype(int),),rule_kind="known")
def D(c,**k): return pd.DataFrame(dict(W=w,A=a,**k,**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(c.shape[1])}))
c=panel(g,n,[np.where(f,1.,0)]); go("1-0",D(c),{"rule":rule,"flip":flip},"flip",[1],["Y1"])
go("1-0 clus",D(c,id=np.arange(n)//10),{"rule":rule,"flip":flip},"flip",[1],["Y1"],fx=dict(id="id"))
