import sys,re
from pathlib import Path
import cleverly.inference._projection_leverage as pl
import cleverly.inference.influence as inf
src=Path(pl.__file__).read_text(encoding="utf8").splitlines()
patch=Path("plans/rows/X397/probes/trial.patch").read_text().splitlines()
for i in reversed([j for j,s in enumerate(patch) if s.startswith("@@")]):
    pos,n=map(int,re.findall(r"\d+",patch[i])[:2])
    chunk=[]
    for line in patch[i+1:]:
        if line.startswith("@@"): break
        if not line.startswith("-"): chunk.append(line[1:])
    src[pos-1:pos-1+n]=chunk
exec("\n".join(src).replace(" / np.sum(u0[at]**2, axis=1) * 1.0",""),pl.__dict__)
inf.correct=pl.correct
import cleverly.estimators.tmle as est
est.PointLeverage=pl.PointLeverage
for mod in list(sys.modules.values()):
    if getattr(mod,"__name__","").startswith("cleverly"):
        for k in ("PointLeverage","correct"):
            if getattr(getattr(mod,k,None),"__module__",None)==pl.__name__:
                setattr(mod,k,getattr(pl,k))
