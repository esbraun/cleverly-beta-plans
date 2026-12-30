import json,re,csv
from pathlib import Path
base=Path(__file__).parent
rows=json.loads((base/'rows.json').read_text())
dirs={}
for m in Path('tests/canonical').glob('*/manifest.json'):
 d=json.loads(m.read_text(encoding="utf8"))
 dirs[d.get("slug",m.parent.name)]=m.parent
refs=sorted(set(s for k,b,sl,c,a in rows.values() for s in sl))
for s in refs:
 p=dirs.get(s,Path('tests/canonical')/s.removeprefix('canonical-').replace('-','_'))
 if not (p/'manifest.json').exists():
  print('MISSING',s);continue
 d=json.loads((p/'manifest.json').read_text(encoding='utf8'))
 lines=[]
 def walk(o,key=""):
  if isinstance(o,dict):
   for k,v in o.items(): walk(v,key+'.'+k)
  elif isinstance(o,list):
   for v in o:walk(v,key)
  elif re.search(r'fold|repeat|split|(?:^|\.)[vV]$',key.split('.')[-1],re.I) and len(str(o))<36 or re.search(r'\d[ -](?:outer )?(?:fold|split|repeat)|(?:fold|repeat|split)s?[ =:]+\d',str(o),re.I):
   lines.append((key,str(o)))
 walk(d)
 source=[x for x in d.get('study_module_sha256',{}) if 'evidence/' not in x]
 vals=sorted(set(k.split('.')[-1]+'='+v for k,v in lines if len(v)<12))
 print(s,p.name,len(lines),','.join(vals)[:105],next((v[:90] for k,v in lines if len(v)>11),''))
 (base/(p.name+'.log')).write_text('\n'.join(source+[k+' '+v for k,v in lines]),encoding='utf8',newline='\n')

