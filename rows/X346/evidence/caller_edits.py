exec(__import__("pathlib").Path(__file__).with_name("caller_edits_2.py").read_text().split("go(\"exact times")[0])
src=__import__("pathlib").Path(__file__).with_name("caller_edits_2.py").read_text()
i=src.index("L,_=make_longitudinal"); j=src.index("def pol(")
exec(src[i:j])
# EP result identity, container layouts
from cleverly.longitudinal.data import LongitudinalData
def sh(tag,data,fr):
    out=[]
    def w(x,p,d):
        if isinstance(x,np.ndarray):
            for c in fr.columns:
                v=fr[c].to_numpy()
                if x.size and x.dtype!=object and v.dtype!=object and np.shares_memory(x,v): out.append(f"{p}<-{c}")
        elif isinstance(x,dict): [w(y,f"{p}[{k}]",d+1) for k,y in x.items()]
        elif isinstance(x,(list,tuple)) and d<4: [w(y,f"{p}[]",d+1) for y in x]
        elif hasattr(x,"__dict__") and d<4 and type(x).__module__.startswith("cleverly"): [w(y,p+"."+k,d+1) for k,y in vars(x).items()]
    w(data,"",0); print(f"{tag:40s} shares {sorted(set(out))}")
fl=L.astype(float).copy(); fl["wt"]=1.+np.random.default_rng(0).random(500); fl["cl"]=np.repeat(np.arange(100.),5); fl["g"]=.5
c=dict(outcome="Y",treatment=["A1","A2"],baseline=["W1"],time_varying=[[],["L2"]],censoring=["C1","C2"])
sh("longitudinal float block",LongitudinalData.from_frame(fl,weights="wt",id="cl",**c),fl)
one=fl.rename(columns={}); 
y,a,w=np.random.default_rng(1).normal(size=300),np.random.default_rng(1).integers(0,2,300)*1.,np.random.default_rng(1).normal(size=(300,2))
d=CausalData.from_arrays(outcome=y,treatment=a,covariates=w); print("from_arrays shares",[k for k in("outcome","treatment","covariates") if any(np.shares_memory(getattr(d,k),s) for s in(y,a,w))])
nw=np.ones(300)*2; nw[0]=1; dw=d.with_weights(nw,estimated=False); print("with_weights shares",np.shares_memory(dw.weights,nw)); y2=y.copy(); print("with_outcome shares",np.shares_memory(d.with_outcome(y2).outcome,y2))
print("writeable outcome/treatment/covariates",d.outcome.flags.writeable,d.treatment.flags.writeable,d.covariates.flags.writeable)
dd=CausalData.from_frame(f,outcome="Y",treatment="A",covariates=W); print("from_frame writeable",dd.outcome.flags.writeable,dd.treatment.flags.writeable,dd.covariates.flags.writeable)
def st():
    s=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=tuple(W))); q=lambda: ps(s.identify(ATE()).estimate(**K)); a=q(); s.data.outcome[:300]=0.; return a,q()
go("study.data.outcome[:300]=0, second estimate",st)
class Rec(TMLE):
    def _fit_single(self,*a,**k): self.seen=getattr(self,"seen",0)+1; return super()._fit_single(*a,**k)
e=Rec(estimands=("ate",),**K); e.fit(f,outcome="Y",treatment="A",covariates=W); print("subclass state on the caller's estimator after fit:",getattr(e,"seen",None))
