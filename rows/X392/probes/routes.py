"""Prototype using the actual context slice. Run from the parent of tmle."""
from ordinary import *
from reproduce import Fixed
from cleverly import ReplicateDesign
from cleverly.data.known_mechanism import divides_by_declaration
from cleverly.estimators.serialize import dumps,loads
from sklearn.linear_model import LinearRegression
from scipy.linalg import eigvalsh
import cleverly.inference.influence as inf
import cleverly.targets.base as tb
import cleverly.effect_curves as ec
import inspect,sys,time,pickle
warnings.simplefilter("ignore")
history=[]
enabled=False

def gate(data):
    return (enabled and divides_by_declaration(data) and not
            (data.has_missing_outcome or data.has_missing_treatment or data.has_intermediate or data.two_phase is not None or data.case_control is not None))

def divisor(data,nuisance,bounds,override=None):
    if not gate(data) or override is not None or nuisance.treatment_mechanism!="known":return None
    if nuisance.missingness is not None or nuisance.treatment_observation is not None:return None
    tr=nuisance.propensity.truncate(tuple(bounds))
    return None if np.any(tr.units) else tr.values

def blend(B,X,e,w,D):
    w=w/w.sum()
    keep=w>0
    a=X[keep]
    v=(w[keep]*D[keep]*e[keep]*(1-e[keep]))
    A=a.T@(v[:,None]*a)
    B=(B+B.T)/2
    A=(A+A.T)/2
    scale=np.sqrt(B.diagonal())
    norm=np.outer(scale,scale)
    m=float(eigvalsh(A/norm,B/norm)[0])
    floor=np.linalg.norm(w)
    k=1.
    if floor>=1 and m<floor:k=0.
    while k>0 and 1-k+k*m<floor:
        k/=2
    J=k*A+(1-k)*B
    np.linalg.cholesky(J/norm)
    history.append((len(w),round(m,7),k,int((D[keep]<0).sum()),int(sum(~keep))))
    return J

def project(B,X,e,w,q,residual,model,treatment):
    f=sys._getframe(1)
    while f and f.f_code.co_name!="_estimates_for":f=f.f_back
    data,index=f.f_locals["data"],f.f_locals["index"]
    nuisance=f.f_locals["nuisance"]
    while f and f.f_code.co_name!="_retarget_detailed":f=f.f_back
    g=divisor(f.f_locals["prepared"],nuisance,f.f_locals["bounds"],f.f_locals["missingness"])
    if g is None:return B
    inv=np.zeros(len(g))
    for arm in model.pair:
        i=(data.treatment==arm)&(data.weights>0)
        inv[i]=1/g[i,nuisance.propensity.column_for(arm)]
    if index is not None:inv=inv[index]
    D=q+residual*inv
    return blend(B,X,e,w,D)

def patch(fn,source):
    exec("from __future__ import annotations\n"+source,fn.__globals__|dict(blend=blend,divisor=divisor,project=project),ns:={})
    return ns[fn.__name__]
src=inspect.getsource(ec.score_assessment).replace("            calibration = -np.linalg.solve","            if divisor(data,fit.nuisance,fit.config.g_bounds) is not None: jacobian=blend(jacobian,phi,e,w,d_t+d_r)\n            calibration = -np.linalg.solve")
ec.score_assessment=patch(ec.score_assessment,src)
src=inspect.getsource(inf.effect_modification_coefficients)
i=src.index("    lu, pivots")
src=src[:i]+"""    J=fit.jacobian
    if not difference:J=project(J,phi,e,w,predictions[:,t]+predictions[:,r],residual,model,treatment)
"""+src[i:].replace("fit.jacobian","J")
tb.effect_modification_coefficients=patch(inf.effect_modification_coefficients,src)

def studyfit(d,proj,roles,options,scale="log_ratio",pair=None,compare=False,known=True):
    if known:roles=dict(treatment_probabilities={a:f"p{a}" for a in range(3 if "p2" in d else 2)})|roles
    adj=("S","V") if "V" in d else ("S",)
    study=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=adj,**roles))
    m=Modifiers(["S"])
    opts=dict(outcome_learner=LogisticRegression(),cross_fit=False,random_state=392,treatment_learner=LogisticRegression())|options
    what={} if pair is None else dict(treatment=pair[0],reference=pair[1])
    obj=study.identify(ConditionalContrast(m,scale=scale,**what,**(dict(model=Linear(["S"])) if proj else {})))
    if proj:return obj.estimate(**opts)
    comp=dict(compare="T",compare_computed_from=["S"]) if compare else {}
    return obj.assess_score("S",computed_from=["S"],score_kind="external",**comp,**opts)

def rows(z,proj):return list(z.estimates.values()) if proj else [b for _,_,b in z.rows()]
def fmt(a):return round(float(a),8)
def trial(label,d,roles={},opts={},routes=(True,False),**kw):
    global enabled
    for proj in routes:
        both=[]
        for enabled in (False,True):
            history.clear()
            try:
                z=studyfit(d,proj,roles,opts,**kw)
                a=rows(z,proj)
                both.append(([x.psi for x in a],[(x.inference,fmt(x.std_error) if x.supplies_inference else None) for x in a]))
            except Exception as err:
                both.append(type(err).__name__+" "+str(err)[:105].splitlines()[0])
        prefix=(label,"P" if proj else "A")
        if any(isinstance(x,str) for x in both):
            print(*prefix,both[0] if both[0]==both[1] else both,flush=True)
            continue
        (v,r),(u,s)=both
        assert np.array_equal(v,u)
        print(*prefix,list(map(fmt,v)),r if r==s else (r,s),Counter(history),flush=True)
        if label in ("ordinary","paired","repeat","cluster","JK","bootstrap","jack","refit","fold","strata"):
            try:
                if proj:
                    z2=loads(dumps(z))
                    assert np.array_equal(z.covariance(),z2.covariance())
                    names=list(z.estimates)[:2]
                    c=z2.contrast(lambda p:p[0]+p[1],names)
                    print("saved",label,fmt(c.std_error),fmt(np.sqrt(z2.covariance(names).sum())),z2.heterogeneity_test().p_value,flush=True)
                    z2.effect_curve({"S":[-.1,.1]},n_replicates=200,random_state=392)
                    print("curve ok")
                else:
                    assert [b.psi for b in rows(pickle.loads(pickle.dumps(z)),False)]==v
                    print("pickle ok")
            except Exception as err:print("reader",type(err).__name__,str(err)[:125])
if __name__=="__main__":
    start=time.process_time()
    d=sample(2)
    d["p1"]=expit(.4*d.S)
    d["p0"]=1-d.p1
    d["A"]=np.random.default_rng(392).binomial(1,d.p1)
    d["Y"]=np.random.default_rng(3921).binomial(1,expit(-.5+.2*d.S+d.A*(.4+.3*d.S)))
    trial("ordinary",d)
    trial("paired",d.assign(T=np.sin(d.S)),routes=(False,),compare=True)
    trial("swapped",d,pair=(0,1))
    multi=d.assign(p0=.3,p1=.4,p2=.3,A=np.random.default_rng(382).choice(3,len(d),p=[.3,.4,.3]))
    trial("third",multi,pair=(2,0))
    for name,kw in [("estimated",dict(known=False)),("difference",dict(scale="difference"))]:trial(name,d,**kw)
    trial("bound",d,{},dict(g_bounds=(.4,.6)))
    trial("missing",d.assign(M=(d.index%6!=0).astype(int),Y=d.Y.where(d.index%6!=0)),dict(missingness="M"),dict(missingness_learner=LogisticRegression()))
    w=np.where(d.index%5,1+expit(d.S),0)
    for law in ("sample","target",None):
        trial(str(law),d.assign(w=w),dict(weights="w",mechanism_law=law))
    trial("x11",d.assign(w=w*11),dict(weights="w",mechanism_law="target"))
    cl=d.assign(C=d.index//10)
    trial("cluster",cl,dict(cluster="C"))
    trial("jack",cl.assign(C=d.index//30),dict(cluster="C"),dict(cluster_variance="jackknife"))
    rnames=tuple(f"r{i}" for i in range(20))
    rep=d.assign(w=1.,**{n:np.where(d.index//30==i,0.,20/19) for i,n in enumerate(rnames)})
    role=dict(weights="w",mechanism_law="target",replicates=ReplicateDesign(rnames,"JK1"))
    trial("JK",rep,role)
    trial("refit",rep,role,dict(replicate_variance="refit"))
    cv=dict(cross_fit=True,n_folds=3)
    for label,extra in [("stack",{}),("repeat",dict(repeats=3)),("fold",dict(targeting_scheme="fold")),("eval",dict(cv_evaluation=True)),("both",dict(cv_evaluation=True,targeting_scheme="fold")),("byarm",dict(outcome_by_arm=True))]:
        trial(label,d,{},cv|extra)
    trial("strata",d.assign(V=d.index%2),dict(strata=("V",)),cv)
    trial("bootstrap",d,{},dict(n_bootstrap=10))
    trial("targetweights",d,{},dict(target_weights=True))
    for unit in [1e-3,1,1e3]:
        trial(f"S{unit}",d.assign(S=d.S*unit))
        trial(f"Y{unit}",d.assign(Y=(.1+.7*d.Y+.05*expit(d.S))*unit),{},dict(q_bounds=(0,unit),outcome_learner=LinearRegression()))
    sat=d.assign(S=(d.S>1).astype(float))
    trial("empty",sat.assign(A=np.where(sat.S,0,sat.A)))
    trial("constant",sat.assign(Y=np.where((sat.S==1)&(sat.A==1),1,sat.Y)))
    trial("onearm",d.assign(Y=np.where(d.A,1,d.Y)))
    trial("one",d.assign(Y=1))
    trial("rank",d.assign(S=1))
    trial("unsettled",d,{},dict(max_iter=1))
    print("CPU",time.process_time()-start)
