"""Check fixed-support weighting inputs and aggregate the refit audit."""
from pathlib import Path
import numpy as np
from tests.studies import _option_trim_law as trim, _option_markov_law as markov
from tests.studies import survival_node_bounds_law as bounds
from cleverly.datasets import WEIGHTED_SELECTION_PROBABILITIES
from tests.studies.known_sample_weights_law import lw_weight

for label,x in [("selection",1/np.array(WEIGHTED_SELECTION_PROBABILITIES)),
                ("LW",lw_weight(np.array([0,0,1,1]),np.array([0,1,0,1])))]:
    print(label,x)
    assert np.min(x)>0

def check(label,d):
    print(label,len(d),d.weight.min(),int((d.weight==0).sum()),flush=True)
    assert d.weight.min()>0

for law in ("LF1","LF2"):
    check(law,markov.quadrature_frame(law))
for q in {s.trim for s in trim.SETTINGS.values()}:
    check(q,trim.quadrature_frame(cuts=() if q is None else trim.cut_points(trim.population_threshold(q))))
check("bounds",bounds.exact_frame())
for f,n in [("columns-0.txt",5600),("pilot-0.txt",800)]:
    rows=np.loadtxt(Path(__file__).with_name(f))
    print(f,len(rows),rows[:,1:5].sum(axis=0),rows[99,-1],rows[-1,-1])
    if n==len(rows):
        assert np.array_equal(rows[:,0],np.arange(n))
        assert np.all(rows[:,3]>=36*(rows[:,1]+rows[:,2]-rows[:,4])+rows[:,4])
        total=n*94
        replay=int(rows[:,1:3].sum())
        print("All decisions agree:",total-replay,"by support and",replay,"by replay")
        from tests.studies import replicate_weight_ltmle as study
        import pandas as pd
        keys=["cell","replicate","failed_refits"]
        table=(pd.read_parquet(study.STUDY.artifacts/"property-replicates.parquet",columns=keys)
               if n==5600 else pd.read_csv(study.PILOT_DIR/"pilot-rows.csv.gz",usecols=keys))
        selected=table[table.cell.isin([study.cell_name("L31",a) for a in study.REFIT])]
        failed=selected.groupby("replicate").failed_refits.sum().reindex(range(n))
        assert (rows[:,4]<=failed.to_numpy()).all()
        print("Declared failures",failed.sum(),"including",int(rows[:,4].sum()),"replayed")
