from pathlib import Path
import pyarrow.parquet as pq
for name in ['tmle3_stratified','adaptive_iptw','small_sample_wald','asymmetric_wald','outcome_floor_targeting','targeting_curves','deep_ltmle_stack','sdr_repeated']:
 f=Path("tmle/tests/canonical",name,"property-replicates.parquet")
 if not f.exists():continue
 d=pq.read_table(f,columns=['cell','replicate']).to_pandas()
 a=d.groupby('cell').replicate.agg(['min','max','nunique'])
 print(name,len(d),len(a),a.nunique if False else a['nunique'].value_counts().to_dict())
 if name=='tmle3_stratified':
  print(d[(d.replicate==829)&d.cell.str.contains("v2_ate")].cell.tolist())
  print(pq.ParquetFile(f).schema.names[:20])
 print(a.head(2).to_string())
