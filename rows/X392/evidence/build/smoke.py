"""One property draw per law. BASE reads exactly the same stored frames."""
import cleverly
from pathlib import Path
import pandas as pd
import numpy as np
import warnings
from tests.studies import few_cluster_point_estimands as f
assert Path(cleverly.__file__).is_relative_to(Path.cwd())
warnings.simplefilter("ignore")
here=Path("../scratch")
opt="projection_log_ratio"
tree=Path.cwd().name
if tree=="tmle":
    print(f.ratio_baseline()["manifest_sha256"])
    laws=[group[0][0] for group in f.ratio_shards()]
    assert len(laws)==7
else: laws=sorted(p.stem[6:] for p in here.glob("smoke-*.pkl"))
out=[]
for i,name in enumerate(laws):
    n,j=(10,1) if name=="unequal_share" else (39,0)
    key=(name,opt,n)
    path=here/f"smoke-{name}.pkl"
    if not path.exists() and tree=="tmle":
        f.draw(name,n,opt,f.draw_seed(name,opt,n,j,"property")).to_pickle(path)
    frame=pd.read_pickle(path)
    fits=[fit for fit,o,law,k in f.grid() if (law,o,k)==key]
    assert len(fits)==4
    data=pd.DataFrame([r for fit in fits for r in f.fit_rows(fit,opt,name,n,j,frame,requested=8000)])
    assert len(data)==40
    audit=f.audit_rows(data,below=100)
    assert len(f.rebuild_rows(audit))==40
    print(i,name,n,j,len(data),audit.loc[audit.estimate_cell.str.startswith("tmle_stacked_known") & audit.estimate_cell.str.contains("W1"),["std_error","trigger"]].to_dict("records"))
    out.append(data)
result=pd.concat(out).set_index("cell").sort_index()
if tree=="tmle":result.to_pickle(here/"smoke_result.pkl")
else:
    other=pd.read_pickle(here/"smoke_result.pkl")
    assert result.index.equals(other.index)
    assert result.estimate.to_numpy().tobytes()==other.estimate.to_numpy().tobytes()
    estimated=result.index.str.contains("_estimated-")
    for col in ("std_error","covered","withheld","package_kind"):
        assert result.loc[estimated,col].equals(other.loc[estimated,col])
    print("identical points",len(result),"unchanged estimated rows",sum(estimated))
    gain=result.withheld.astype(bool) & ~other.withheld.astype(bool)
    assert gain["tmle_stacked_known-projection_log_ratio-log_crr_projection[W1]__unequal_share__j10__t_reference"]
    print("gains",result.index[gain].tolist())
