"""Synthetic checks of the I/O and arithmetic. No study fits."""
import cleverly,sys,importlib.util
from pathlib import Path
import pandas as pd, numpy as np
print(Path(cleverly.__file__).relative_to(Path.cwd()).as_posix())
spec=importlib.util.spec_from_file_location("probe","tmle/tests/diagnostics/x359_projection/run.py")
p=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
history=p.history()
assert len(history)==42
p.history=lambda:history.loc[history.cell.str.endswith("__equal10_arms__j20")]
template=pd.read_parquet("tmp/x359-timing/tmle/equal10-20-2.parquet")
root=Path("tmp")/sys.argv[1]
for folder in ("base","head"):
    (root/folder).mkdir(parents=True)
for (law,count) in p.tasks():
    n=400 if count==20 else 200
    rng=np.random.default_rng(count)
    rows=[]
    for key in p.history().cell:
        if not key.endswith(f"__{law}__j{count}"): continue
        x=rng.normal(size=n)
        for arm in (p.POSITIVE,p.CONTROL):
            record=template.loc[template.cell==key.replace("equal10_arms","equal10")+arm].iloc[0]
            block=pd.DataFrame([record.to_dict()]*n)
            rows.append(block.assign(cell=key+arm,replicate=np.arange(n),estimate=x,truth=0.,std_error=1. if arm==p.POSITIVE else 0.4,withheld=0,n=200,reference_df=count-1))
    df=pd.concat(rows,ignore_index=True)
    for folder in ("base","head"):
        df.to_parquet(root/folder/f"{law}-{count}-{n}.parquet")
out=p.read(root)
print("synthetic rows",len(out),"unchanged pairs",out.stands.sum(),"max ratio",out.width.max())
assert len(out)==2 and out.stands.all()
