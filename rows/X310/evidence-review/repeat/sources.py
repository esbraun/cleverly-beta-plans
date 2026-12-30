from pathlib import Path
import re,json
base=Path(__file__).parent
rows=json.loads((base/'rows.json').read_text())
for line in (base/'inventory.txt').read_text().splitlines():
 s,p,*_=line.split()
 log=(base/(p+'.log')).read_text().splitlines()
 seen=set()
 for path in [x for x in log if x.startswith("tests/studies/")][:5]:
  if not Path(path).exists():continue
  for i,l in enumerate(Path(path).read_text(encoding="utf8").splitlines(),1):
   if l.strip().startswith('#'):continue
   for v in re.findall(r'''(?i)\b(?:[a-z_]*folds|repeats|n_splits|outer_k)["']?(?:\s*:\s*(?:Final(?:\[int\])?|int))?\s*[=:]\s*[^,})#]{1,50}''',l):
    if v in seen:continue
    seen.add(v)
    print(p,path.split('/')[-1],i,v)
