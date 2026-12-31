"""Fresh plots, historical results, and second paths for complete and incomplete data."""
from pathlib import Path
import os, warnings, pickle, json
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd())
tree=Path.cwd().name
tmp=Path("../scratch")
os.environ.update(MPLBACKEND="Agg",MPLCONFIGDIR=str(Path("../tmp/plot").resolve()))
from cleverly.estimators.serialize import dumps,loads
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"probes"))
src=Path(sys.path[0],"routes.py").read_text()
exec(src[:src.index("def gate")]+src[src.index("def studyfit"):src.index("def trial")])
def values(fit,proj):
    return [[float(x.psi).hex(),x.support.label,x.inference,[float(v).hex() for v in x.ci] if x.supplies_inference else None] for x in rows(fit,proj)]
for proj in (True,False):
    for missing in (True,False):
        for strata in ([False,True] if proj else [False]):
            data=sample(2,1200)
            data=data.assign(C=data.index//10,w=np.where(data.index%5,1+expit(data.S),0))
            roles=dict(weights="w",cluster="C",mechanism_law="target")
            opts=dict(n_bootstrap=3) if proj else {}
            if missing:
                data=data.assign(M=(data.index%6!=0).astype(int),Y=data.Y.where(data.index%6!=0))
                roles["missingness"]="M"
                opts["missingness_learner"]=LogisticRegression()
            if strata:
                data["V"]=data.index%2
                roles["strata"]=("V",)
            key=f"fit-{proj}-{missing}-{strata}"
            save,read=(dumps,loads) if proj else (pickle.dumps,pickle.loads)
            try:fit=studyfit(data,proj,roles,opts)
            except Exception as exc:
                print(key,type(exc).__name__,str(exc)[:110])
                continue
            v=values(fit,proj)
            assert v==values(read(save(fit)),proj)
            path=tmp/key
            if tree=="base":
                path.write_bytes(save(fit))
                path.with_suffix(".json").write_text(json.dumps(v))
            else:
                old=json.loads(path.with_suffix(".json").read_text())
                assert values(read(path.read_bytes()),proj)==old
                assert all(x[:2]==y[:2] and (not missing or x==y) for x,y in zip(old,v,strict=True))
            print(key,len(v),"ok")
z=studyfit(sample(2),True,{},{})
for obj in (z,loads(dumps(z))):
    curve=obj.effect_curve({"S":[-.1,.1]},n_replicates=200,random_state=392)
    fig=curve.plot()
    fig.canvas.draw()
    print("plot",len(fig.axes))
