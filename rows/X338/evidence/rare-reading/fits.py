from tests.studies import msm_cumulative_bound as s
from pathlib import Path
import re
ids=Path('scratch/list.txt').read_text(encoding='utf8').split()
r=Path('plans/rows/X338')
assert ids==re.findall(r'"(\d+)"',(r/'run_shard.py').read_text().split('MARK =')[0])==re.findall(r'\d+', (r/'rare-failures.md').read_text(encoding='utf8').splitlines()[15])[1:]
for i in map(int,ids+'149 151 500 502 2515 2518 3499'.split()):
 try: s.pair('Rare',i,2)
 except Exception as e: print(i,type(e).__name__,str(e))
 else: print(i,'OK')
