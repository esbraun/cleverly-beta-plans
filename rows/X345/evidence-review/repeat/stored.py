from pathlib import Path
import pyarrow.parquet as pq
from tests.studies import adaptive_iptw_properties as a, small_sample_wald_properties as w,asymmetric_wald_properties as b
keys=[k for k in a.payloads(None) if k[0]=="st_known"]
for name in ['tmle3_stratified','adaptive_iptw','small_sample_wald','asymmetric_wald','outcome_floor_targeting','targeting_curves','deep_ltmle_stack']:
 f=Path("tmle/tests/canonical",name,"property-replicates.parquet")
 if not f.exists():continue
 cols=pq.ParquetFile(f).schema.names
 z=[k for k in cols if 'seed' in k or k in ['replicate','cell','family','firing']]
 print(name,z)
 for k in z:
  if 'seed' not in k:continue
  u=set(pq.read_table(f,columns=[k])[k].to_pylist())
  print(k,len(u),2902429025 in u,len(u&{a._sample_seed(s,i) for s,i,_ in keys}))
  if name in ("small_sample_wald","asymmetric_wald"):
   g=w if name=="small_sample_wald" else b
   for c in g.study.GROUPS:
    seeds={g.stream_seed(g.STUDY,"property_sample",c.label,i) for i in range(c.replicates)}
    print(c.label,len(u&seeds),len(seeds))
