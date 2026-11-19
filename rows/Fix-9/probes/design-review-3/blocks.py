import sys
sys.path[:0]=['.','src']
import tests.unit.test_mtp_density_tails_study_design as d
from tests.studies import mtp_density_tails_pilot as pilot, mtp_density_tails_properties as properties
rows=pilot.load()
print("columns", list(rows.columns))
for label in d.GATED_CALIBRATION:
    held=rows.loc[rows.label==label,'replicate'].astype(int)
    every=d._calibration_rows(rows,label); truth=d._pilot_truth(label)
    out=[]
    for k in range(4):
        n=400+400*k
        if not set(range(n))<=set(held): break
        r=every.loc[every.replicate<n]
        ratio,cov,_=d.pooled_calibration(r,truth)
        out.append(f"{n}:{ratio:.4f}/{cov:.4f}/{d.calibration_plug_in(ratio,cov,properties.CALIBRATION_REPLICATES):.3f}/dep={d.departure(r,truth,label)}")
    print(label,"held",held.nunique(),held.max()+1, " ".join(out), d.calibration_stop(rows,label)[2])
if 'superseded' in rows.columns: print(rows.groupby(['label'])['superseded'].sum().loc[lambda s:s>0] if rows['superseded'].dtype!=object else rows.superseded.value_counts())
