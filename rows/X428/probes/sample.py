import pickle, sys, time, warnings
from unittest.mock import patch
from base import data, fit
from cleverly.inference import results
from surfaces import surfaces

orig = results.attributable


def read(x,a,n,b,o,**kw):
    info["parts"] = a,n,b,o
    return orig(x,a,n,b,o,**kw)


start = time.process_time()
for design in sys.argv[2:]:
    for law in ["ordinary","few","ref_p2"]:
        with open(design+law+".bin","wb") as stream:
            for i in range(int(sys.argv[1])):
                d,t = data(law,i,design)
                info = {}
                try:
                    with warnings.catch_warnings(record=True) as ws, patch.object(
                        results,"attributable",read),surfaces(info):
                        warnings.simplefilter("always")
                        f = fit(d,t,design,id="Z")
                    xs = {k:f[k] for k in t}
                    if not i:
                        print(design,law,xs["par"].support,info.keys(),flush=True)
                    pickle.dump((i,d,t,xs,info,[w.category.__name__ for w in ws]),stream)
                except Exception as exc:
                    print(design,law,i,type(exc).__name__,str(exc)[:160],flush=True)
                    if design in ("ids","jk") and i==0:
                        raise
        print(design,law,time.process_time()-start,flush=True)
