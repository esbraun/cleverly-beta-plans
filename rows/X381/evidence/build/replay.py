"""Two independent shards, numbered 0 and 1. Append only complete batches to the result set."""
import hashlib,pickle,sys,time,warnings,os
from pathlib import Path
import cleverly
from cleverly import effect_curves as ec
from tests.studies import score_assessment as sa, score_assessment_properties as pr
warnings.simplefilter("ignore")
part=int(sys.argv[1])
assert part in (0,1)
assert Path(cleverly.__file__).resolve().is_relative_to(Path('src').resolve())
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()))
fingerprint=hashlib.sha256(b"".join(Path('src/cleverly',file).read_bytes() for file in ['effect_curves.py','study.py','inference/_projection_leverage.py'])).hexdigest()
folder=Path('../scratch')/fingerprint
folder.mkdir(exist_ok=True)
print(fingerprint)
spans=[]
actual=ec.score_assessment
def spy(*a,**kw):
 result=actual(*a,**kw)
 spans.append(dict(result.span))
 return result
ec.score_assessment=spy
t=time.monotonic()
allrows={}
for g in sa.GROUPS:
 n=g.replicates if g.scale=="log_ratio" else min(1000,g.replicates)
 for start in range(0,n,100):
  file=folder/f"{g.label}-{start}-{part}.pkl"
  keys=[(g.label,i) for i in range(start+part,min(n,start+100),2)]
  if file.exists(): batch=pickle.loads(file.read_bytes())
  else:
   batch={}
   for key in keys:
    if (folder/'failed').exists():sys.exit('failed fit')
    spans.clear()
    try:
     rows=pr._replicate(*key,pr._draw(*key))[0]
     batch[key]=(rows,spans[-1])
    except Exception:
     (folder/'failed').write_text(str(key))
     raise
   temp=file.with_suffix('.tmp')
   temp.write_bytes(pickle.dumps(batch,protocol=5))
   os.replace(temp,file)
  assert list(batch)==keys
  allrows.update(batch)
  print(g.label,start,len(allrows),round(time.monotonic()-t,1),round(time.process_time(),1),flush=True)
assert len(allrows)==19200
Path(f'../scratch/refits.{part}').write_bytes(pickle.dumps(allrows,protocol=5))
