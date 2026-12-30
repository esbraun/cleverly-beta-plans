"""Inputs the plan does not name, on the smaller repair: agreement with row deletion, one fold."""
import os,sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"simple.py")).read().split('M={"%s msm')[0]; exec(src)
def go(name,d,k,F):
    x=d[d.wt>0].reset_index(drop=True)
    for nm,f in F.items():
        out=[]
        for on,fr in((False,d),(True,d),(False,x)):
            switch(on,fr.wt)
            try: r=f().fit(fr,**k); out.append([(n,round(e.psi,6),e.inference,e.node is not None,e.support.label) for n,e in r.estimates.items()])
            except Exception as e: out.append((type(e).__name__,str(e)[:90]))
        ag=lambda a,b: a==b or (isinstance(a,list) and isinstance(b,list) and [(v[0],)+v[2:] for v in a]==[(v[0],)+v[2:] for v in b])
        print(name,"|",nm,"| today = deletion",ag(out[0],out[2]),"| rule = deletion",ag(out[1],out[2]),"|",[v[2] for v in out[1]] if isinstance(out[1],list) else out[1],flush=True)
def F(**o):
    a={**L,**o}; h=a["horizons"]; c=dict(random_state=0,horizons=h)
    return {"LTMLE":lambda:LTMLE(ab,reference="b",simultaneous=False,n_folds=1,**a),"SDR":lambda:SDR(ab,reference="b",simultaneous=False,n_folds=1,**a),
    "IPW":lambda:SequentialIPW(ab,reference="b",**c),"G-comp":lambda:SequentialGComputation(ab,reference="b",**c)}
d=t.sample(7)
b=d.copy(); m=(b.A==0)&(b.Y1==0)&(b.wt>0); b.loc[m,"Y2"]=0.; go("both regimens affected",b,kw,F())
one=d.copy(); one.loc[(one.A==1)&(one.wt>0),["Y1","Y2"]]=1.; one.loc[(one.A==1)&(one.wt==0),["Y1","Y2"]]=[0.,0.]; go("every weighted follower fails at visit 1",one,kw,F())
c=d.copy(); c["g"]=np.arange(600)//50; c.loc[c.g==3,"wt"]=0; go("12 clusters, one without weight",c,dict(kw,id="g"),F())
c=d.copy(); c["g"]=np.arange(600)//12; go("50 clusters",c,dict(kw,id="g"),F())
u=d.copy(); u["wt"]*=1e-300; go("weights 1e-300",u,kw,F())
v=d.copy(); v.loc[v.index[(v.A==1)&(v.Y1==0)&(v.wt>0)][0],"wt"]=1e-12; go("one follower of weight 1e-12",v,kw,F())
go("both horizons",d,kw,F(horizons=[1,2]))
r=np.random.default_rng(3); e=d.copy(); e["D1"]=0.; e["D2"]=0.; free=(e.Y2==0)&(r.random(600)<.15); e.loc[free,"D2"]=1.
try: go("competing cause at visit 2",e,dict(kw,outcome={"y":["Y1","Y2"],"d":["D1","D2"]}),F())
except Exception as x: print(x)
z=pd.DataFrame(dict(W=d.W,A=d.A,wt=d.wt,Y=((d.A==0)&(r.random(600)<.3))*1.)); q=z.index[(z.A==1)&(z.wt==0)][:3]; z.loc[q,"Y"]=1.
go("weighted end-of-study, one visit",z,dict(outcome="Y",treatment=["A"],baseline=["W"],weights="wt"),{k:f for k,f in F(horizons=None).items()})
