import warnings,collections,time,sys; warnings.simplefilter("ignore")
import numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression as L,LogisticRegression as G
from cleverly.longitudinal.structural import StructuralNestedMean as S
from cleverly.longitudinal.blip import BlipProjection as B
from cleverly.exceptions import DataError
r=np.random.default_rng(int(sys.argv[1])); C=collections.Counter(); bad=[]; t0=time.time(); N=600
while time.time()-t0<40:
    cols=[str(z) for z in r.choice(["A","A:b","A:b:c","B"],2,replace=False)]
    base=[str(z) for z in r.choice(["X","c:X","b:X","X:X"],2,replace=False)]
    lev=[["a"]+[str(z) for z in r.choice(["b","c","b:c","reference","c:X"],int(r.integers(1,3)),replace=False)] for _ in cols]
    f=pd.DataFrame({**{b:r.normal(size=N) for b in base},**{c:np.array(l)[r.integers(0,len(l),N)] for c,l in zip(cols,lev)}}); f["Y"]=r.normal(size=N)
    feats={c:list(base[:int(r.integers(0,3))]) for c in cols}
    cls=[S,B][r.integers(2)]
    names=[]; loc=False
    for c,l in zip(cols,lev):
        ls=sorted(l)[1:]; n=[f"{q}:{k}" for q in ls for k in ["intercept",*feats[c]]]
        names+=[f"{c}:{k}" for k in n]
        m=n+[f"reference:{k}" for k in ["intercept",*feats[c]]]
        loc|=len(set(m))<len(m)
    want=len(set(names))<len(names) or (cls is B and loc)
    try:
        cls(n_folds=5,learner_folds=2,random_state=1,simultaneous=False,outcome_learner=L(),treatment_learner=G(),**{("blip_features" if cls is S else "features"):feats},**({"regression_learner":L()} if cls is S else {"q_bounds":(-9.,9.),"features":None} if False else ({} if cls is S else {"q_bounds":(-9.,9.)})))._planned_fits(f,treatment=tuple(cols),outcome="Y",baseline=tuple(base)); got=False
    except DataError as e:
        got="Duplicate parameter" in str(e)
        if not got: C["o "+cls.__name__+str(e)[:120]]+=1; continue
    except Exception as e: C["o "+cls.__name__+type(e).__name__+str(e)[:120]]+=1; continue
    C[(cls.__name__,want,got)]+=1
    if want!=got: bad.append((cls.__name__,cols,lev,feats,want))
for k,v in C.items(): print(k,v)
print(bad[:5])
