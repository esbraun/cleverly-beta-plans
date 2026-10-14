import traceback, warnings, sys
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from cleverly.exceptions import DataError
from tests.studies import canonical_sequential_baselines as s
from tests.studies import sequential_baselines_laws as laws
from tests.studies.evidence.seeds import stream_seed
found=0
for r in range(40):
    f = laws.D2C.sample(2000, stream_seed(s.STUDY, "design_mle", "D2C", 2000, r))
    try:
        s.fit("ice", "D2C", f)
    except DataError as e:
        found+=1
        print(r, str(e)[:200])
        tb = traceback.extract_tb(e.__traceback__)
        print("  ", [f"{x.name}:{x.lineno}" for x in tb][-7:])
        fol = f[(f.A1==1)&(f.C1==1)&(f.R1==0)&(f.D1==0)&(f.A2==2)&(f.C2==1)]
        print(fol.groupby(["W","L1","L2"])[["R2","D2"]].agg(["sum","count"]))
        fol = f[(f.A1==0)&(f.C1==1)&(f.R1==0)&(f.D1==0)&(f.A2==0)&(f.C2==1)]
        print(fol.groupby(["W","L1","L2"])[["R2","D2"]].agg(["sum","count"]))
        if found>=2: break
