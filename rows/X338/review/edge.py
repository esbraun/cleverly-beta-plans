"""E1 of plan section 5 (C5 law at .055), fresh seeds: shown and small-bound coverage."""
import sys,os; sys.path[:0]=["/tmp/rv"]
import json
from lib import *
A=["x","-","dose","l","1","0.055",".4","0","6000","1","3389","1"]; sys.argv=A
src=open("/home/user/cleverly-beta-plans/rows/X338/evidence/msmr.py").read().split("\ndef one(s)")[0]
exec(src)
OUT=os.environ["OUT"]
def one(s):
    warnings.simplefilter("ignore"); d=law(6000,np.random.default_rng([90210,s])); a=rule(fit(d,"0.055")); z=rule(fit(d,"1e-6"))
    return [dict(s=s,k=k,**v,lo0=z[k]["lo"],hi0=z[k]["hi"]) for k,v in a.items()]
if __name__=="__main__":
    import time; t0=time.time(); rows=[]; s0=int(os.environ["S0"])
    with ProcessPoolExecutor(4) as ex:
        s=s0
        while time.time()-t0<float(os.environ["SEC"]):
            for r in ex.map(one,range(s,s+40)): rows+=r
            s+=40
    D=pd.DataFrame(rows); D.to_parquet(OUT); print("draws",s-s0,TR); table(D,TR)
