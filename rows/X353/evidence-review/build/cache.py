import measure_six as m
from pathlib import Path
from types import SimpleNamespace
m.RECORD=Path("tmle")/m.RECORD
p=Path("scratch/cache")
p.mkdir(exist_ok=True)
a=SimpleNamespace(output=p,frozen=False,pilots_only=True,only=None,jobs=1)
t=m.declare()
fresh=m.committed()
fresh["licensed"]=True
m.pilots=lambda *_:fresh
t.to_csv(p/"gates.csv",index=False)
m.run(a)
new=m.declare(fresh)
read=m.pd.read_csv(p/"gates.csv")
print("lost licences",sum(new.gated & ~new.deferred & new.licensed & ~read.licensed))
print("matches rebuild",read.equals(new))
print("empty fresh accepted",m.declare(fresh.iloc[:0]).equals(t))
drop=t[~t.sizes.isin(m.S.STEP_LAWS)]
print("keys",len(m.active(t)),len(m.active(drop)))
print("same ladders",all({c.split("__j")[-1] for c in v}==
    {c.split("__j")[-1] for c in m.required(drop)[k]} for k,v in m.required(t).items()))
