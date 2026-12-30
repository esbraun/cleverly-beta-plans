import measure_six as m
from types import SimpleNamespace
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
m.RECORD=Path("tmle")/m.RECORD
p=Path("scratch/cache2")
t=m.declare()
p.mkdir(exist_ok=True)
t.to_csv(p/'gates.csv',index=False)
key=next(k for k in m.active(t) if k[1] in m.S.STEP_LAWS)
d=p/"keys"/m.S.key_label(key)
d.mkdir(parents=True,exist_ok=True)
(d/"done").touch()
(d/m.K.STATE).write_text('{"stamp":{"stream":"pilot"}}')
for f in ("key.csv","property-lost.csv"):
    (d/f).write_text("fit,estimand,replicate\n")
import pyarrow.parquet as pq
old=pq.ParquetFile(m.RECORD/'property-moments.part-001.parquet')
next(old.iter_batches(batch_size=1)).to_pandas().to_parquet(d/'property-moments.parquet')
cells=next(iter(m.required(t).values()))
def check(rows):
    m.pd.DataFrame(rows,columns=["cell","look","decision"]).to_csv(d/m.K.LOOKS_FILE,index=False)
    out=StringIO()
    try:
        with redirect_stdout(out): m.read(SimpleNamespace(output=p,frozen=False))
        print(out.getvalue().splitlines()[-6])
    except ValueError as e: print(e)
good=[(c,8000,"pass") for c in cells]
o=(cells[0],1000,m.seq.OPEN)
check([o,o]+good)
check(good[:-1])
check(good+good[:1])
try: m.K._finished(d,{"stream":m.K.stream_of(key)})
except ValueError: print("stamp refused")
