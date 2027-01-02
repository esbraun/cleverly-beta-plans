import json,re,sys,collections
from pathlib import Path
target=Path(sys.argv[1])
rows=[json.loads(l) for i in range(4) for l in open(f"out/d{i}.jsonl")]
blocks={}
places=collections.defaultdict(set)
for r in rows:
    s=r.get('summary','')
    if s.startswith('ERR'):print(r['kind'],s)
    n=s.split('Notes:')[-1]
    b='\n'.join(b for b in re.split(r"\n(?=\[\d+\] )",n) if 'Read the caution' in b or 'Assumptions:' in b or 'cautions above' in b)
    blocks[r['kind']]=b or ('refused' if 'refused' in r else '')
    for q,e in r.get('est',{}).items():
        for code,num,line,where,share in e['c']+e['boot']:
            places[code].add(where.replace(q,'SELF'))
for name,subset in [('blocks',blocks),('longest',sorted(blocks,key=lambda k:len(blocks[k].splitlines()),reverse=True)[:10])]:
    target.with_suffix('.'+name+'.txt').write_text(''.join(f"\n## {k} ({len(blocks[k].splitlines())})\n{blocks[k]}\n" for k in subset))
for k,v in places.items():print(k,sorted(v)[:32])
print('total',len(rows),'refused',sum('refused' in r for r in rows),'over 25',sum(len(b.splitlines())>25 for b in blocks.values()))
