"""Try restricted declarations and read the extra step witnesses. No property fits."""
from pathlib import Path
from time import process_time
from dataclasses import replace
from contextlib import redirect_stdout
import warnings
import pandas as pd
import numpy as np
from tests.studies import few_cluster_longitudinal_designs as D, few_cluster_longitudinal_msm as M
from tests.studies import few_cluster_longitudinal_looks as K, few_cluster_longitudinal_record as R
from tests.studies import few_cluster_longitudinal_pilot as P
from masks import here,flag

warnings.filterwarnings("ignore")
def subset(path,names,field="design",cols=None):
    keep = []
    for frame in pd.read_csv(path,chunksize=1500,usecols=cols,keep_default_na=False,na_values=[""]):
        take = frame[field].isin(names) if field=="design" else frame.cell.str.split("-",n=2).str[1].isin(names)
        if take.any(): keep.append(frame[take].copy())
    return pd.concat(keep,ignore_index=True) if keep else pd.DataFrame(columns=[field])


def verify(study,spec,names):
    root = Path("tmle/tests/canonical/few_cluster_longitudinal_"+study)
    cells = subset(root/"pilot-cells.csv.gz",names)
    gates = subset(root/"pilot-gates.csv.gz",names)
    undecided = subset(root/"property-not-decided.csv",names,"cell",["cell"])
    properties = subset(root/"properties.csv",names,"cell")
    shipped = subset(root/"point-floors.csv",names)
    for name in names:
        one = replace(spec,designs=(name,))
        selected = cells[cells.design==name].reset_index(drop=True)
        new = P.gates_table(selected)
        old = gates[gates.design==name].reset_index(drop=True)
        K.gates_of(new,one)
        def ordered(frame):
            return frame.sort_values(list(K.CELL_NAMES),ignore_index=True)[sorted(frame)]
        pd.testing.assert_frame_equal(ordered(new),ordered(old),check_dtype=False)
        part = properties[properties.cell.str.contains("-"+name+"-")]
        left = [x for x in undecided.cell if "-"+name+"-" in x]
        routes = R.routes(part,one,new,left)
        values = {(r.family,name,r.kind):r.floor for r in shipped.itertuples() if r.design==name}
        assert {q:v.floor for q,v in routes.items()}==values
        print(study,name,"gates",len(new),"deferred omissions",len(left),"routes",len(routes),flush=True)


start = process_time()
with (here/"gates.out").open("w",newline="\n") as out,redirect_stdout(out):
    for name,sz,i in (("k1_l3_censored_end","equal40",244),("k1_l3_none_end","unequal40",72),
                      ("k3_l2_censored_end","unequal40",123)):
        d = D.law.DESIGNS_BY_NAME[name]
        x = D.law.draw(d,4,sz,D.draw_seed(name,sz,4,i,"step"),latent="step")
        hit = flag(d,{k:v.to_numpy() for k,v in x.items()},{"stochastic"})
        assert hit
        print(name,sz,i,sorted(hit))
        for mechanism in ("known","estimated"):
            try: res,drop = D.fit_draw(d,x,4,"ltmle_cross_fitted",mechanism)
            except Exception as e:
                print(mechanism,type(e).__name__,flush=True)
                continue
            print(mechanism,drop,[(k,e.supplies_inference) for k,e in res.estimates.items()
                                  if "stochastic" in k],flush=True)
    verify("designs",D.S_L2,["k1_l3_censored_end","k3_l3_none_survival","k2_l2_censored_end"])
    verify("msm",M.S_L3,["k1_l2_none_end","k2_l3_none_survival","k2_l2_censored_competing"])
    print("CPU seconds",round(process_time()-start,3))
