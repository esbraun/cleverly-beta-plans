"""Compare the two prediction tie rules on the reviewed seed."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"probes"))
import cleverly
print(Path(cleverly.__file__).parts[-4:])
from reproduce import ai,Static,Rule,np
import trial
from dataclasses import replace
for n in (1,5):
    trial.draws.clear()
    f,_=ai(4,n,interventions=[
        Static(0,name="never"),
        Rule(lambda w: np.asarray(w["S"]).astype(int),name="d",rule_kind="known"),
        Rule(lambda w: (np.asarray(w["S"])*(np.asarray(w["X"])>0)).astype(int),name="h",rule_kind="known")])
    def diff(f):
        return f.contrast(lambda v:v[0]-v[1],[k for k in f.estimates if k.startswith("ey")][-2:])
    e=diff(f)
    print(n,e.psi,e.std_error,e._added,e.leverage)
    for r,d in zip(f.repeats,trial.draws,strict=True):
        x=diff(replace(f,repeats=(),estimates=r.estimates))
        trial._cuts=original=getattr(trial,"saved",trial._cuts)
        trial.saved=original
        old=trial.addition(d,one=1,zero=2)
        trial._cuts=lambda *args:original(*args,prediction_atol=1e-10)
        print("relative, reviewed, built, V, leverage",old,trial.addition(d,one=1,zero=2),x._added,x.variance,x.leverage)
