"""Registered cell loss_confounded of working-model-few-events, property stream ids 0.., before (every plug-in interval shown) and after the joint rule. Truth d = V = 0."""
import sys; sys.path[:0]=["/tmp/rv","/home/user/cleverly-tmle"]
from lib import *
from tests.studies import working_model_few_events as few, working_model_few_events_law as fl
import cleverly.longitudinal.estimator as E
c=few.CELLS["loss_confounded"]
def run(fr,b=None):
    if b is None: return rule(fl.fit(c.law,fr))
    old=fl.LTMLE; fl.LTMLE=lambda *a,**k:old(*a,**{**k,"g_bounds":b})
    try: return rule(fl.fit(c.law,fr))
    finally: fl.LTMLE=old
def one(s):
    warnings.simplefilter("ignore"); fr=fl.draw(c.law,few.sample_rng("loss_confounded",s,0))
    try: a=run(fr); z=run(fr,(1e-6,1.))
    except Exception as e: return [dict(s=s,k="lost",err=repr(e)[:80])]
    return [dict(s=s,k=k,**v,lo0=z[k]["lo"],hi0=z[k]["hi"],se0=z[k]["se"],psi0=z[k]["psi"]) for k,v in a.items()]
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex: D=pd.DataFrame([x for z in ex.map(one,range(int(sys.argv[1])),chunksize=5) for x in z])
    D.to_parquet("lossc.parquet"); print("lost",(D.k=="lost").sum()); table(D,{"d":0.,"V":0.})
    G=D[D.k.isin(["d","V"])]; print(G.groupby("k").apply(lambda g:pd.Series(dict(n=len(g),held=g.hold.astype(bool).mean(),pub=g["pub"].astype(bool).mean(),bias_sd=g.psi.mean()/g.psi.std(),se_sd=np.sqrt((g.se**2).mean())/g.psi.std(),se_sd_ref=np.sqrt((g.se0**2).mean())/g.psi0.std(),R=g.R.median(),H=g.H.median())))); print(G.groupby(["k","st","lab"]).size())
