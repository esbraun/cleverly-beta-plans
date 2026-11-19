import sys, time
sys.path[:0]=['.']
import numpy as np, pandas as pd
from tests.studies import mtp_density_tails_pilot as p
rows=p.load()
picks=[("calibration_density_C",1100),("calibration_dr_T",700),("calibration_classifier_G",650),
("ic_gap_tail_C_n20000",2122),("ic_gap_tail_C_n20000",968),("cluster_C_n20000",17),("classifier_T_n2000",6),
("boosting_T_n2000",6),("learned_B",3),("logistic_S_n2000",4),("calibration_LTMLE",600),("calibration_SDR",300)]
for label,r in picks:
    t=time.time(); new=pd.DataFrame(p._one(label,r))
    old=rows.loc[(rows.label==label)&(rows.replicate==r)]
    worst=0.0; n=0
    for _,o in old.iterrows():
        m=new.loc[new.reading.fillna("")==("" if pd.isna(o.reading) else o.reading)]
        if len(m)!=1: print(label,r,"reading missing",o.reading); continue
        m=m.iloc[0]
        for c in ["estimate","std_error","ratio_error","exact_error"]:
            a,b=o[c],m[c]
            if pd.isna(a) and (b is None or pd.isna(b)): continue
            rel=abs(float(a)-float(b))/max(abs(float(a)),1e-300); worst=max(worst,rel); n+=1
    print(f"{label} r={r} readings={len(old)}/{len(new)} values={n} max_rel={worst:.2e} {time.time()-t:.0f}s",flush=True)
