"""Stream the committed rows for the observed cells, joining only declared replays."""
from pathlib import Path
from collections import Counter,defaultdict
import json
import numpy as np
import pyarrow.parquet as pq
import cleverly
from tests.studies import canonical_adaptive_iptw_pairing as pair
import pandas as pd

assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
root=Path(__file__).parent/"replays"
data={}
for tag in ("replay","paired"):
    for line in (root/(tag+".txt")).read_text().splitlines():
        r=json.loads(line)
        for key,_,_,moved,psi,se,lo,hi,factor,base in r["changes"]:
            data[(r["study"],r["label"],key,r["seed"])]=(psi,se,lo,hi,factor,base,moved)
counts=defaultdict(Counter)
pairs=[]
for study in ["adaptive_iptw","adaptive_iptw_repeats","adaptive_iptw_pairing","longitudinal_repeated_crossfit"]:
    slug=study.replace("_","-")
    for path in (Path("tmle/tests/canonical")/study).glob("*.parquet"):
        for batch in pq.ParquetFile(path).iter_batches(4096,use_threads=False):
            for row in batch.to_pylist():
                if "cell" in row:
                    cell=row["cell"]
                    if not cell.endswith("__correctly_specified"):
                        continue
                    if cell.startswith(("ate_d__","ate_s__")) and "known_regimes" in cell:
                        key=f"ate_regime[{cell[4]} vs never]"
                        label=("pd_repeats_regimes" if "_repeated" in cell else "pd_regimes")+("_one_step" if "one_step" in cell else "")
                    elif cell.startswith(("d_ltmle_dynamic","d_sdr_dynamic")):
                        label="calibration_d.law_d_"+cell.split("_")[1]
                        key="ate_regimen[treat_if_l2 vs never]"
                    else:
                        continue
                    if "frame" in row:
                        counts[("sizing",row["fit"],cell)]["n"]+=1
                        continue
                    if row["property"]!="interval_calibration":
                        continue
                else:
                    key=row["estimand"]
                    label=row["scenario"]
                    cell=label+"/"+key
                    if not ((label.startswith("pd_known_regimes") and key.startswith("ate_regime")) or
                            (label.startswith("law_d_") and "treat_if_l2 vs never" in key)):
                        continue
                entry=data.get((slug,label,key,row["replicate"]))
                if study=="adaptive_iptw_pairing" and entry:
                    psi,se,lo,hi,factor,base,moved=entry
                    p=dict(row)
                    if p["implementation"]==pair.IMPLEMENTATION:
                        p.update(std_error=se,inference_estimate=psi,variance_multiplier=factor,base=base)
                    pairs.append(p)
                    if row["implementation"]!=pair.IMPLEMENTATION:continue
                if row.get("implementation")=="drtmle":continue
                count=counts[(slug,cell)]
                count["n"]+=1
                count["hits"]+=row["covered"]
                if not entry: continue
                psi,se,lo,hi,factor,base,moved=entry
                count["replayed"]+=1
                count["moved_vs_base"]+=int(moved)
                count["point_match"]+=int(np.isclose(psi,row["estimate"],atol=1e-13,rtol=1e-10))
                count["SE_move_vs_base"]+=int(abs(se-base)>1e-13)
                count["gain"]+=int(lo<=row["truth"]<=hi)-int(row["covered"])
                count["hit_change_vs_archive"]+=int((lo<=row["truth"]<=hi)!=row["covered"])
                if "ci_lower" in row:
                    count["limits_move_vs_archive"]+=int(max(abs(lo-row["ci_lower"]),abs(hi-row["ci_upper"]))>1e-13)
for key,x in sorted(counts.items()):
    print(*key,dict(x))
df=pd.DataFrame(pairs)
for tag in ["corrected","omit T"]:
    if tag=="omit T":
        idx=df.implementation==pair.IMPLEMENTATION
        np.testing.assert_allclose((df.variance_multiplier*(df.base/df.std_error)**2)[idx],1.,rtol=1e-10,atol=1e-13)
        df.loc[idx,"variance_multiplier"]=1.
    table=pair.agreement(df)
    print(tag,table[["scenario","estimand","paired","bound","gap_q99","se_gap_q99","passed"]].to_string(index=False))
    assert bool(table.passed.all())==(tag=="corrected")
