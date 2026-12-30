import pyarrow.parquet as pq,glob
for p in glob.glob('tests/canonical/few_cluster_longitudinal_designs/property*parquet'):
 f=pq.ParquetFile(p)
 print(p,f.metadata.num_rows,f.num_row_groups,f.schema.names[:10])
 print(next(f.iter_batches(1)).to_pylist()[0].__str__()[:320])
