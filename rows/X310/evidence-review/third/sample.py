from pathlib import Path
import pyarrow.parquet as pq, time
root=Path('tests/canonical')
for f in [*root.glob('two_fold/round-1/rows/blip-cs*parquet'),*root.glob('few_cluster_floor_*/property-replicates.part-001.parquet')]:
    q=pq.ParquetFile(f)
    print(f,q.schema.names,q.metadata.num_rows)
    print(str(next(q.iter_batches(1,use_threads=False)).to_pylist())[:720])
from tests.studies import two_fold_run as run
start=time.perf_counter()
row=run.draw_rows('gated','blip:cs',0,[2,5,10])
print(len(row),row[0],time.perf_counter()-start)

