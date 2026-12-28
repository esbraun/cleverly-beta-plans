from base import *
def table(t,seed=0,ybase=.3):
    g=np.random.default_rng(seed); R=[(a,b) for (a,b),c in t.items() for _ in range(c)]; n=len(R); d=pd.DataFrame(R,columns=["A1","A2"]); d["W"]=np.arange(n)%2; d["Y"]=(g.random(n)<ybase).astype(int); return d
F=lambda *x:Incremental({i:float(v) for i,v in enumerate(x)})
P=lambda t2,t1=Incremental(1.):DynamicRegimen("q",(t1,t2))
T=table({(0,0):750,(0,1):250,(1,0):50,(1,1):150,(1,2):800})
for x in ((1,4,2),(1,4,1.375),(1,1,1)): show(f"report, constant, {x}",moves(T,P(F(*x)),[(0,2)],tl=DummyClassifier()))
for x in ((1,4,2),(1,4,1.375)): show(f"report, logistic, {x}",moves(T,P(F(*x)),[(0,2)]))
T2=table({(0,0):1000,(1,0):200,(1,1):300,(1,2):500})
for x in ((1,4,2),(1,.2,3),(1,1,1)): show(f"two empty, constant, {x}",moves(T2,P(F(*x)),[(0,1),(0,2)],tl=DummyClassifier()))
T3=table({(0,0):750,(0,1):250,(1,0):400,(1,2):600})
show("one empty in each history, constant (1,4,2)",moves(T3,P(F(1,4,2)),[(0,2),(1,1)],tl=DummyClassifier()))
g=np.random.default_rng(3); T4=T.copy(); T4["wt"]=np.where(T4.A2==1,3.,1.)*g.uniform(.5,1.5,len(T4))*np.where(g.random(len(T4))<.05,0,1)
for x in ((1,4,2),(1,4,1.375)): show(f"unequal weights, constant, {x}",moves(T4,P(F(*x),Incremental(2.)),[(0,2)],tl=DummyClassifier(),weights="wt"))
T5=T2.copy(); T5["wt"]=T4.wt.values; show("unequal weights, two empty (1,4,2)",moves(T5,P(F(1,4,2)),[(0,1),(0,2)],tl=DummyClassifier(),weights="wt"))
