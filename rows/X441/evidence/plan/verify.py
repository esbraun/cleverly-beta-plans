from pathlib import Path
from collections import Counter
import csv
root=Path(__file__).parent
counts=Counter()
for path in root.glob('*-*.csv'):
    with path.open() as stream:
        for row in csv.DictReader(stream):
            law=path.stem.split('-')[0]
            if int(row['index'])<100:continue
            counts[law]+=1
            for k in ['A','B','C','D','E']:
                l,u=map(float,(row[k+'lo'],row[k+'hi']))
                assert l<=u
                if k=='D':
                    assert l<=float(row['lo'])+1e-10 and u>=float(row['hi'])-1e-10
                    if row['output'] not in ('3','4'):
                        assert l==float(row['lo']) and u==float(row['hi'])
assert counts.pop('small12')==24000 and len(counts)==11 and set(counts.values())=={2400}
print('50400 output rows, D contains BASE, other six outputs unchanged')
for p in root.parent.parent.rglob('*'):
    if p.is_file():
        assert p.stat().st_size<1000000 and '\r' not in p.read_bytes().decode('utf8')
print('UTF-8, LF, size below 1 MB')
