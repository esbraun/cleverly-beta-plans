from base import *
T=[(0,0)]*750+[(0,1)]*250+[(1,0)]*50+[(1,1)]*150+[(1,2)]*800; g=np.random.default_rng(0); d=pd.DataFrame(T,columns=["A1","A2"]); d["W"]=np.arange(2000)%2; d["Y"]=(g.random(2000)<.3).astype(int)
d["p1"]=.5; d["p0"]=.5; d["q0"]=.4; d["q1"]=.2; d["q2"]=.4
F=lambda *x:Incremental({i:float(v) for i,v in enumerate(x)})
z.KNOWN.update({1,2}); old.KNOWN.update({1,2})
for f in ((1,4,2),(1,4,1.375),(1,1,1)): show(f"declared, three levels {f}",moves(d,DynamicRegimen("q",(Incremental(1.),F(*f))),[(0,2)],treatment_probabilities={"A1":{1:"p1",0:"p0"},"A2":{0:"q0",1:"q1",2:"q2"}}))
