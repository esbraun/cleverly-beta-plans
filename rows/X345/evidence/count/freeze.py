from pathlib import Path
import pyarrow.parquet as pq,pyarrow as pa,pyarrow.compute as pc
import json
D=Path(__file__).parent
F=D/'freeze';F.mkdir(exist_ok=True)
for info in sorted((D/'registry').glob('*.json')):
    k=info.stem
    if not (D/f'{k}.G.json').exists():continue
    r=json.loads(info.read_text())
    for p,name in zip('PG',['replicates','property-replicates']):
        source=Path('tmle/tests/canonical')/k/(name+'.parquet')
        if not source.exists():continue
        dest=F/f'{k}.{p}.parquet'
        if dest.exists():continue
        raw=pq.ParquetFile(source)
        cols=[c for c in raw.schema.names if c in 'implementation scenario replicate estimand property cell role estimate std_error inference_status status label support supported ci_lower ci_upper withheld raised lower upper rule_lower rule_upper fit_attempts covered'.split()]
        table=raw.read(columns=cols,use_threads=False)
        if 'implementation' in cols:table=table.filter(pc.equal(table['implementation'],r['implementation']))
        for lo,hi in [('ci_lower','ci_upper'),('lower','upper'),('rule_lower','rule_upper')]:
            if lo in cols and hi in cols:
                table=table.append_column('finite_limits',pc.and_(pc.is_finite(table[lo]),pc.is_finite(table[hi])))
                break
        tmp=dest.with_suffix('.part')
        pq.write_table(table,tmp,compression='zstd')
        tmp.replace(dest)
        print(k,p,len(table),flush=True)
