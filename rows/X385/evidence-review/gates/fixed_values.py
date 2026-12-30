"""Class A premise: a withheld longitudinal estimate keeps its plug-in limits. Injected status, and the shipped constant_node case."""
import dataclasses,numpy as np,warnings; warnings.simplefilter("ignore")
from tests.studies import canonical_ltmle_survival as m
from tests.studies.evidence.schema import reported_inference,reported_pvalue
st=next(v for v in vars(m).values() if type(v).__name__=="StudyRecord")
import importlib
for name in ("canonical_ltmle_survival","canonical_ltmle_competing_crossfit","sdr_repeated","canonical_ltmle","riesz_regimen","few_cluster_crossfit_ltmle"):
    try: m=importlib.import_module("tests.studies."+name)
    except ModuleNotFoundError:
        m=importlib.import_module("tests.studies.canonical_"+name)
    st=next(v for v in vars(m).values() if type(v).__name__=="StudyRecord" and v.replicates)
    s=list(st.scenarios)[0]; f=m.draw_scenario(s,st.n_of(s),0); f=f if isinstance(f,tuple) else (f,)
    g=m.fit_cleverly if hasattr(m,"fit_cleverly") else getattr(m,"fit",None)
    try: res=g(f[0]) 
    except Exception as e:
        try: res=g(f[0],s)
        except Exception as e2: print(name,type(e).__name__,str(e)[:80],[n for n in dir(m) if "fit" in n]); continue
    es=res.estimates if hasattr(res,"estimates") else res[0].estimates
    n=bad=0; inf=set()
    for k,e in es.items():
        w=dataclasses.replace(e,inference="constant_node_plugin"); n+=1; inf.add(e.inference)
        if not np.array_equal(np.array(reported_inference(e)),np.array(reported_inference(w)),equal_nan=False): bad+=1; print("  differs",k,reported_inference(e),reported_inference(w))
        try:
            if reported_pvalue(e)!=reported_pvalue(w): print("  p differs",k,reported_pvalue(e),reported_pvalue(w))
        except Exception as x: print(k,x)
    print(name,s,"estimates",n,"differ",bad,inf)
