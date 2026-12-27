exec(open("routes2.py").read().split('if which=="alone"')[0])
from cleverly.longitudinal import *
import cleverly
def one(f0=0,f1=0):
    y1=(g.random(n)<np.where(f,f0,.2)).astype(int); y2=np.maximum(y1,(g.random(n)<np.where(f,f1,.2)).astype(int)); return pd.DataFrame(dict(base,Y1=y1,Y2=y2))
if which=="mtp":
    from cleverly.interventions import ModifiedPolicy
    P=ModifiedPolicy("toW",apply=lambda a,h: np.asarray(h["W"],float),policy_kind="known"); d=one()
    for al in ("iterative","one_step"): run("mtp "+al,lambda:mk({"toW":P,"ctl":0},"ctl",targeting=al).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"]))
if which=="msm":
    from cleverly.msm import MSM
    d=one(); regs={"rule":rule,"ctl":0,"trt":1}
    def sat(label,h,fr): return np.column_stack([np.full(len(fr),float((str(label),h)==c)) for c in cells])
    cells=[(l,t) for t in (1,2) for l in regs]
    def main(label,h,fr): return np.column_stack([np.ones(len(fr)),np.full(len(fr),float(str(label)=="trt")),np.full(len(fr),float(str(label)=="rule")),np.full(len(fr),float(h==2))])
    def trend(label,h,fr): return np.column_stack([np.ones(len(fr)),np.full(len(fr),{"ctl":0.,"rule":1.,"trt":2.}[str(label)]),np.full(len(fr),float(h==2))])
    for nm,fn,terms in (("sat",sat,tuple(f"{l}@{t}" for l,t in cells)),("main",main,("1","trt","rule","t")),("trend",trend,("1","a","t"))):
        for hz in (True,False):
            m=MSM(design=fn,terms=terms,design_kind="known",link="identity")
            def go2():
                kw=dict(survival_model="hazard",targeting="one_step") if hz else dict(pseudo_learner=LinearRegression())
                return LTMLE(regs,horizons=[1,2],simultaneous=False,random_state=0,n_folds=2,outcome_learner=LR(),treatment_learner=LR(),msm=m,**kw).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"])
            run(f"msm {nm} {'hz' if hz else 'iter'}",go2)
if which=="bounds":
    d=one()
    for b in ({1:(0.,.5),2:(0.,.5)},{1:(.001,.5),2:(.001,.5)}):
        run(f"bounds {b[1]}",lambda:mk({"rule":rule,"ctl":0},"ctl",node_bounds=b).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"]))
    y=(g.random(n)<np.where(a==1,.2,0)).astype(int); d2=pd.DataFrame(dict(base,Y1=y,Y2=np.maximum(y,(g.random(n)<np.where(a==1,.2,0)).astype(int))))
    run("static never empty bound .001",lambda:mk({"trt":1,"ctl":0},"ctl",node_bounds={1:(.001,.5),2:(.001,.5)}).fit(d2,outcome=["Y1","Y2"],treatment="A",baseline=["W"]))
