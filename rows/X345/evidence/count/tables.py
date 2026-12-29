"""Consolidate completed blocks. A missing block or status stays unknown."""
from pathlib import Path
import pandas as pd,numpy as np,pyarrow.parquet as pq
import json,re,csv
from collections import defaultdict
D=Path(__file__).parent
records={p.stem:json.loads(p.read_text()) for p in (D/'registry').glob('*.json')}
laws=json.loads((D/'laws.json').read_text())
ev={};witness=defaultdict(list)
for a in D.glob('*.expected'):
    for line in a.read_text().splitlines():
        f,m,n,size,hits,ex=line.split()
        ev[f]=(int(n),m,int(size),float(ex))
for f in (D/'verify').glob('*.json'):
    if f.name.count('.')==4:
        witness[f.name.split('.')[0]].append((f.name,json.loads(f.read_text())))
def csvout(name,rows):
    pd.DataFrame(rows).to_csv(D/name,index=False,lineterminator='\n')
manifest=[];blocks=[];hits=[];summaries=[]
for k,r in sorted(records.items()):
    for p in 'PG':
        path=D/f'{k}.{p}.json'
        source=D/'freeze'/f'{k}.{p}.parquet'
        raw=Path('tmle/tests/canonical')/k
        if source.exists():
            meta=pq.ParquetFile(source)
            names=meta.schema.names
            stored=[c for c in ('status','label','support','inference_status','withheld','finite_limits') if c in names]
            flags=meta.read(columns=stored,use_threads=False).to_pandas()
            summaries.append(dict(study=k,phase=p,rows=meta.metadata.num_rows,source=source.relative_to(D).as_posix(),
                fields=' '.join(stored),finite=int(flags.finite_limits.sum()) if 'finite_limits' in stored else None,
                withheld=flags.withheld.dropna().astype(str).str.lower().isin(['','false','0','0.0','none']).eq(False).sum() if 'withheld' in stored else None))
        if not path.exists():continue
        number=defaultdict(int)
        for loop,tag,n,key,desc,cells in json.loads(path.read_text()):
            ix=number[loop];number[loop]+=1
            t='/'.join(tag)
            file=D/f'{k}.{p}.{loop}.{ix}.tsv'
            if k in ('projection_thin_cells','replicate_thin_projections'):file=D/f'{k}.{p}.first.{t}.tsv'
            alias=None
            if k=='replicate_weight_tmle' and p=='G' and tag[1].startswith('refit'):alias=tag[0]+'/linearized/property'
            if k=='omitted_variable_bound_plugin' and 'ate' not in t:alias=re.sub('at[tc](_[12]v0)?$',lambda x:'ate_2v0' if x[1] else 'ate',t)
            row=dict(study=k,slug=r['slug'],phase=p,loop=loop,index=ix,tag=t,requested=n,seed_example=key,columns=desc,
                cells='|'.join(cells),shared_with=alias,replicate_table=source.exists(),file=None,checked=0,attempts=0)
            if alias is None and file.exists() and file.stat().st_size:
                data=[x.split('\t') for x in file.read_text().splitlines()]
                total=int(data[-1][1]);assert total<=n,(file,total,n)
                assert all(x[0]==t for x in data),(file,t,data[-1])
                count=sum(int(x[5]) for x in data) if len(data[0])>5 else total
                h=[item for x in data for item in json.loads(x[3])]
                for item in h:hits.append([k,p,t,item])
                row.update(file=file.name,checked=total,attempts=count)
                expected=ev.get(file.name,(None,None,0,None))
                if k in ('targeting_curves','projection_thin_cells','replicate_thin_projections'):
                    expected=(count,'conditional',0,sum(float(x[6]) for x in data))
                blocks.append(dict(study=k,phase=p,tag=t,requested=n,checked=total,attempts=count,min_rows=min(int(x[2]) for x in data),
                    flags=len(h),method=expected[1],simulations=expected[2],expectation=expected[3],file=file.name))
            manifest.append(row)
csvout('streams.csv',manifest);csvout('blocks.csv',blocks);csvout('availability.csv',summaries)
(D/'hits.json').write_text(json.dumps(hits,indent=1)+'\n',newline='\n')
report=[]
for k in sorted({x['study'] for x in blocks}):
    a=[x for x in blocks if x['study']==k]
    pp,gg=[sum(x['checked'] for x in a if x['phase']==p) for p in 'PG']
    w=witness[k]
    report.append(dict(study=k,slug=records[k]['slug'],P=pp,G=gg,attempts=sum(x['attempts'] for x in a),flags=sum(x['flags'] for x in a),
        smallest=min(x['min_rows'] for x in a),MC=sum(x['simulations'] for x in a),
        expected=laws.get(k,sum(x['expectation'] for x in a) if all(x['expectation'] is not None for x in a) else None),
        verification=' '.join(x[0] for x in w),max_difference=max((x[1]['max_abs'] for x in w),default=None)))
csvout('totals.csv',report)
print(len(records),'registrations',len(blocks),'blocks',sum(x['checked'] for x in blocks),'keys',sum(x['attempts'] for x in blocks),'draws',len(hits),'flags')
