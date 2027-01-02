"""Read the gates of the thin cells with the worst 17, 3 draws as misses and left out."""
import sys,json;sys.path.insert(0,"/tmp/w/drv4/rows/X385/replay")
from tests.studies import projection_thin_cells as T
import other_readers as O
from tests.studies.evidence.manifest import read_rows_table
n,k=sys.argv[1],int(sys.argv[2])
d=T.STUDY.artifacts
names=[f"{n}__{t}__{r}" for t in("V","d_V") for r in("corrected","first_order")]
rows=O.target_rows(d,set(names)|{f"{n}__one__corrected",f"{n}__one__first_order"})
if not hasattr(rows,"loc"): rows=rows.to_pandas()
for t in("V","d_V"): print(n,t,k,"committed, misses, left out:",O.thin(T,rows,f"{n}__{t}__corrected",k))
