import sys;sys.path.insert(0,".")
import numpy as np,pandas as pd
from cand import candidates
d=pd.read_parquet("tests/canonical/asymmetric_wald/property-replicates.parquet")
b=d[d.arm1_estimate.notna()]
b=b[b.arm1_std_error.gt(0)&b.arm0_std_error.gt(0)&b.nu.notna()&~b.cell.str.contains("control")]
for (p,c),g in b.groupby(["property","cell"]):
    C=candidates(g.estimate.values,g.std_error.values,g.arm1_estimate.values,g.arm1_std_error.values,g.arm0_estimate.values,g.arm0_std_error.values,g.arm_correlation.values,g.acceleration.values,g.nu.values)
    t=g.truth.values;w=C["wald"][1]-C["wald"][0]
    print(p,c,len(g),"r=%.2f"%g.arm_correlation.median());
    for k,(l,h) in C.items(): print("   %-7s cov %.4f below %4d above %4d len %.3f"%(k,1-np.mean((l>t)|(h<t)),(l>t).sum(),(h<t).sum(),np.nanmean(h-l)/w.mean()))
