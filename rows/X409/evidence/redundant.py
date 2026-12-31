import warnings; warnings.simplefilter("ignore")
from tests.unit.test_score_silent_cells import *
for n in(30,60):
 for sd in range(5,11):
  one=frame(pattern(n,0.,1.),seed=sd); d=pd.concat([one]*40,ignore_index=True); d["psu"]=np.arange(len(d))//n
  o=[]
  for sc,f in(("difference","W"),("log_ratio","W"),("log_ratio","S")):
    try: r=assess(d.assign(S=d[f],Z=-d.W),sc,cluster="psu"); o.append((r.status[:3],int(r.span["rank"]),"%.6f"%r["calibration[S]"].psi))
    except Exception as e: o.append(str(e)[:40])
  print(n,sd,o)
