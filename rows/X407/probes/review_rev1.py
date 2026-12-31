import sys; sys.argv=[sys.argv[0],"../x369",*sys.argv[1:]]
sys.path.insert(0, ".")
from collapse import *
from cleverly.interventions import Stochastic as St
warnings.simplefilter("ignore")
LTMLE._resolve_tilts = resolved
which=sys.argv[2]
def show(name,fn):
    try: print("##",name,flush=True); fn()
    except Exception as e: print("  RAISED",type(e).__name__,str(e)[:300],flush=True)
def go(nodesT,nodesS,frame,cols,opts=None,extra=None):
    rs=[];ps=[]
    for nodes in (nodesT,nodesS):
        seen.clear(); nd=nodes()
        o=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=5,random_state=0,simultaneous=False)|(opts or {})
        r=LTMLE([DynamicRegimen("p",nd),*(extra or [])],**o).fit(frame,**cols); rs.append(r); ps.append(list(seen))
    for a,b in zip(rs[0].estimates.values(),rs[1].estimates.values(),strict=True):
        compare(a,b); print("  ",a.name if hasattr(a,'name') else '',round(a.psi,6),a.inference,"max IC gap",np.max(abs(a.influence_curve-b.influence_curve)), "support same",a.support==b.support)
        if a.jackknife: print("   loo",a.jackknife.covariance.leave_one_out.shape)
    print("   collapse per resolution", sorted({tuple(tuple(p.point_mass_nodes) for p in (q,*q.fold_plans)) for q in ps[0]}), sorted({tuple(tuple(p.point_mass_nodes) for p in (q,*q.fold_plans)) for q in ps[1]}))
    return rs
def q2(g,d): 
    return np.column_stack([1-g,d*g])/(1-g+d*g)[:,None]
def surv(seed=5,n=900,binary=True):
    rng=np.random.default_rng(seed); W=rng.normal(size=n); d={"W":W,"id":np.arange(n)//60}
    alive=np.ones(n,bool); L=W
    for t in (1,2,3):
        L=.5*L+rng.normal(size=n); g=1/(1+np.exp(-.7*L)); A=rng.binomial(1,g); 
        C=(rng.random(n)<.95); Y=(rng.random(n)<1/(1+np.exp(2+.4*A-.4*L)))
        for nm,v in ((f"L{t}",L),(f"A{t}",A),(f"g{t}",g),(f"h{t}",1-g)): d[nm]=np.where(alive,v,np.nan)
        d[f"C{t}"]=np.where(alive,C,np.nan); alive=alive&C
        d[f"Y{t}"]=np.where(alive,Y,np.nan); 
        prev=alive.copy(); alive=alive&~Y
        if t>1: pass
    df=pd.DataFrame(d)
    # carry events forward
    for t in (2,3):
        ev=df[f"Y{t-1}"]==1
        df.loc[ev,f"Y{t}"]=1.0
    for t in (2,3):
        gone=df[f'C{t-1}']==0
        df.loc[gone,f'C{t}']=0.0
    return df
def f_surv():
    df=surv()
    cols=dict(outcome=["Y1","Y2","Y3"],treatment=["A1","A2","A3"],baseline=["W"],time_varying=[["L1"],["L2"],["L3"]],censoring=["C1","C2","C3"],treatment_probabilities={f"A{t}":{0:f"h{t}",1:f"g{t}"} for t in (1,2,3)})
    for v in (None,"jackknife"):
        def mk(kind):
            def nodes():
                f,_=script((1,0,1,0,0))
                def den(t,dl): 
                    if kind=="T": return Incremental(dl)
                    return St(lambda h: q2(1/(1+np.exp(-.7*np.asarray(h[f"L{t}"],float))),dl),"q",density_kind="known")
                return (den(1,2.0),f,den(3,.4))
            return nodes
        c=dict(cols); o=dict(treatment_learner=None) if 0 else {}
        if v: c["id"]="id"; o=dict(cluster_variance=v)
        o["pseudo_learner"]=LinearRegression(); o["outcome_learner"]=LogisticRegression(C=np.inf); o["censoring_learner"]=LogisticRegression(C=np.inf); o["treatment_learner"]=LogisticRegression(C=np.inf)
        show(f"survival T F T censored {v}",lambda: go(mk("T"),mk("S"),df,c,o))
def f_partial():
    # only cluster 4 has a non-degenerate g: one deletion collapses, the full fit does not
    fr=panel(); g=np.where(fr.W>0,1.0,0.0); m=(fr.id==4); g=np.where(m,.5,g)
    A=np.random.default_rng(18).binomial(1,g); fr=fr.assign(Y=fr.Y-fr.A1+A,A1=A,G=g,B=1-g,V=m.astype(float))
    den=lambda h:q2(np.where(np.asarray(h["V"])>0,.5,np.where(np.asarray(h["W"])>0,1.,0.)),2.)
    cols=dict(outcome="Y",treatment=["A1","A2"],baseline=["W","V"],id="id",treatment_probabilities={"A1":{0:"B",1:"G"}})
    show("collapse in one deletion only",lambda: go(lambda:(T,script()[0]),lambda:(St(den,"q",density_kind="known"),script()[0]),fr,cols,dict(q_bounds=(-9.,9.),cluster_variance="jackknife")))
def f_kinds():
    fr=panel(); 
    from cleverly.interventions import RiskRatioTilt, Shift
    cols=dict(outcome="Y",treatment=["A1","A2"],baseline=["W"],treatment_probabilities={a:{0:"P",1:"P"} for a in("A1","A2")})
    def F():
        c=[]
        def fit(rows):
            c.append(1); k=len(c)
            if k%2: return arm(1)
            return RiskRatioTilt(.75)
        return FittedPolicy("mix",fit=fit,target="fold_average")
    show("fold policies of two kinds",lambda: go(lambda:(T,F()),lambda:(S,F()),fr,cols,dict(q_bounds=(-9.,9.))))
    show("contrast two affected",lambda: go(lambda:(T,script()[0]),lambda:(S,script()[0]),fr,cols,dict(q_bounds=(-9.,9.)),None))
    # few clusters
    fr2=fr.assign(id=np.arange(400)//80)
    show("5 clusters jackknife",lambda: go(lambda:(T,script()[0]),lambda:(S,script()[0]),fr2,cols|dict(id="id"),dict(q_bounds=(-9.,9.),cluster_variance="jackknife")))
    fr3=fr.assign(id=np.arange(400)//67)
    show("6 clusters jackknife",lambda: go(lambda:(T,script()[0]),lambda:(S,script()[0]),fr3,cols|dict(id="id"),dict(q_bounds=(-9.,9.),cluster_variance="jackknife")))
    # one-value arm at A2 risk + degenerate g under sample law weights
    g=(fr.W>0).astype(float); fr4=fr.assign(Y=fr.Y-fr.A1+g,A1=g,G=g,B=1-g,wt=1.+(fr.id%3))
    show("degenerate g, sample law weights",lambda: go(lambda:(T,script()[0]),lambda:(St(lambda h:np.column_stack([1-(np.asarray(h["W"])>0),np.asarray(h["W"])>0]).astype(float),"q",density_kind="known"),script()[0]),fr4,cols|dict(weights="wt",mechanism_law="sample",treatment_probabilities={"A1":{0:"B",1:"G"}}),dict(q_bounds=(-9.,9.))))
def f_sep():
    fr=panel(); LTMLE._resolve_tilts=ORIG
    cols=dict(outcome="Y",treatment=["A1","A2"],baseline=["W"])
    o=dict(q_bounds=(-9.,9.),outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=5,random_state=0,simultaneous=False)
    f,c=script()
    m=LTMLE([DynamicRegimen("t",(T,1)),DynamicRegimen("f",(1,f))],**o)
    show("separate regimens, undeclared tilt",lambda: m.fit(fr,**cols)); print("   fitted-policy calls before refusal",c)
    for nm in ("preview","planned_fits","plan_fits"):
        if hasattr(m,nm): show(nm,lambda: print("   OK",str(getattr(m,nm)(fr,**cols))[:300]))
    m2=LTMLE([DynamicRegimen("t",(T,1))],**o); show("tilt alone preview",lambda: print("  OK",str(m2.preview(fr,**cols))[:200]))
def f_det():
    fr=panel(); g=(fr.W>0).astype(float); fr=fr.assign(Y=fr.Y-fr.A1+g,A1=g,G=g,B=1-g)
    cols=dict(outcome="Y",treatment=["A1","A2"],baseline=["W"],treatment_probabilities={"A1":{0:"B",1:"G"}})
    kn=St(lambda h:np.column_stack([1-(np.asarray(h["W"])>0),np.asarray(h["W"])>0]).astype(float),"q",density_kind="known")
    for t,nm in((T,"tilt"),(kn,"known")):
        for lab,sec in (("static 1",1),("known map to 1",arm(1)),("fitted, all folds map to 1",script((1,)*5)[0])):
            r=run((t,sec),frame=fr,cols=dict(treatment_probabilities={"A1":{0:"B",1:"G"}})); e=est(r); print(nm,"|",lab,round(e.psi,6),round(e.variance,7))
def f_post():
    fr=panel(); r=run((T,script()[0])); rk=run((S,script()[0]))
    for nm in ("summary","assess","diagnostics","balance","positivity","weights_report","ess","drift","sensitivity","refute","validate","predictions","plan_summary","omission","overlap","natural_course","rmst"):
        for lab,x in(("tilt",r),("known",rk)):
            if hasattr(x,nm):
                z=getattr(x,nm)
                try: out=str(z() if callable(z) else z).replace("\n"," / ")[:260]
                except Exception as e: out="RAISED "+type(e).__name__+" "+str(e)[:200]
                print(nm,lab,"|",out)
    print([a for a in dir(r) if not a.startswith("_")])
ORIG=original
def f_support():
    a=est(run((T,script()[0]))).support; b=est(run((S,script()[0]))).support
    print(a); print(b)
def study(nodes,decl=True):
    from cleverly import CausalStudy, LongitudinalTreatment, RegimeMean
    s=CausalStudy(panel(),design=LongitudinalTreatment(outcome="Y",treatment=("A1","A2"),baseline=("W",),time_varying=((),()),treatment_probabilities={"A1":{0:"P",1:"P"}} if decl else None))
    return s.identify(RegimeMean([DynamicRegimen(*n) for n in nodes]))
KW=dict(method="tmle",outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),q_bounds=(-9.,9.),n_folds=5,random_state=0)
def f_study():
    LTMLE._resolve_tilts=ORIG
    i=study([("t",(T,1)),("f",(1,script()[0]))],False)
    print([a for a in dir(i) if not a.startswith("_")])
    for nm in ("preview","plan","plan_fits","planned_fits"):
        if hasattr(i,nm): show("separate regimens undeclared: "+nm,lambda: print(str(getattr(i,nm)(**KW))[:500]))
    i2=study([("t",(T,1))],False)
    for nm in ("preview",):
        if hasattr(i2,nm): show("tilt only undeclared preview",lambda: print(str(i2.preview(**KW))[:300]))
    LTMLE._resolve_tilts=resolved
    for lab,t in (("tilt",T),("known",S)):
        r=study([("p",(t,script()[0]))]).estimate(**KW)
        for nm in ("support","nuisance_models","score_equations","truncation_curve"):
            show(lab+" "+nm,lambda: print("  ",str(getattr(r.diagnostics,nm)()).replace("\n"," / ")[:500]))
        f=getattr(r,"refute",None)
        print(lab,"refute",f); 
        if f: show(lab+" refute",lambda: print("  ",str(f() if callable(f) else f)[:600]))

def f_nocollapse():
    # the simpler form: recursion only, on the deterministic declaration
    fr=panel(); g=(fr.W>0).astype(float); fr=fr.assign(Y=fr.Y-fr.A1+g,A1=g,G=g,B=1-g)
    c=dict(treatment_probabilities={"A1":{0:"B",1:"G"}})
    for lab,m in(("no collapse",patch),("collapse",resolved)):
        LTMLE._resolve_tilts=m
        for sec,nm in((script()[0],"fitted 10101"),(arm(1),"known map 1")):
            e=est(run((T,sec),frame=fr,cols=c)); print(lab,nm,round(e.psi,6),round(e.variance,7))
def f_mut():
    # mutation: child tilt density left at a different odds must be seen
    from cleverly.longitudinal.estimator import LTMLE as L
    def bad(self,data,plans):
        out=list(resolved(self,data,plans)); res=[]
        for q in out:
            if q.fold_plans:
                kid=q.fold_plans[0]; pol=list(kid.policy); pol[0]=pol[0][:, ::-1].copy()
                q=replace(q,fold_plans=(replace(kid,policy=tuple(pol)),*q.fold_plans[1:]))
            res.append(q)
        return tuple(res)
    L._resolve_tilts=resolved; a=est(run((T,script()[0])))
    L._resolve_tilts=bad; b=est(run((T,script()[0])))
    print("one wrong child moves psi",a.psi-b.psi,"se",a.std_error-b.std_error)
def f_mc():
    # repeated samples, truth 19/15 for the scripted maps
    LTMLE._resolve_tilts=resolved; z=[]
    for s in range(400):
        e=est(run((T,script()[0]),frame=panel(1000+s))); z.append((e.psi,e.std_error,e.ci[0]<=19/15<=e.ci[1]))
    z=np.array(z); print("bias",z[:,0].mean()-19/15,"mcse",z[:,0].std()/20,"sd",z[:,0].std(),"mean se",z[:,1].mean(),"cover",z[:,2].mean())
def f_mut2():
    from cleverly.longitudinal.estimator import LTMLE as L
    def bad(self,data,plans):
        res=[]
        for q in resolved(self,data,plans):
            if q.fold_plans:
                kid=q.fold_plans[0]; pol=list(kid.policy); pol[1]=pol[1][:, ::-1].copy()
                q=replace(q,fold_plans=(replace(kid,policy=tuple(pol)),*q.fold_plans[1:]))
            res.append(q)
        return tuple(res)
    L._resolve_tilts=resolved; a=est(run((script()[0],T)))
    L._resolve_tilts=bad; b=est(run((script()[0],T)))
    print("F,T order: one wrong child moves psi",a.psi-b.psi,"se",a.std_error-b.std_error)
def f_other():
    from cleverly.longitudinal import SDR, IPSI
    fr=panel(); LTMLE._resolve_tilts=ORIG
    for cls in (SDR,IPSI):
        for tp in (None,{a:{0:"P",1:"P"} for a in("A1","A2")}):
            f,c=script()
            opts=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=5,random_state=0)
            def go1(): cls([DynamicRegimen("p",(T,f))],**opts).fit(fr,outcome="Y",treatment=["A1","A2"],baseline=["W"],treatment_probabilities=tp)
            show(cls.__name__+" declared "+str(tp is not None),go1); print("   calls",c)
globals()["f_"+which]()
