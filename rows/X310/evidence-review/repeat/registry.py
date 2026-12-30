from cleverly._support_rows import POINT_ROWS,LONGITUDINAL_ROWS
from cleverly._support_folds import MEASURED_FOLDS as F, MEASURED_REPEATS as R
from pathlib import Path
import json
rows={r.id:r for r in POINT_ROWS+LONGITUDINAL_ROWS}
out={}
for key,k in F.items():
 r=rows[key]
 out[key]=[k,R.get(key,1),r.evidence,r.cells,getattr(r,'band_cells',())]
Path(__file__).with_name("rows.json").write_text(json.dumps(out,indent=1),newline="\n")
print(len(F),len(R))
for i,(key,(k,b,s,c,a)) in enumerate(out.items()):
 print(key,k,b,','.join(s),str(c[:1])[:90] if i<9 else '')
