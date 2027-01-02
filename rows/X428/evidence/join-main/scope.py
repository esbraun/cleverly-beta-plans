from tests.tiers import tier_of
from pathlib import Path
e=Path(__file__).parent
selected=set((e/'selected.txt').read_text().split())
hits=[r.split()[0] for r in open('candidates')]
for label,files in [('static_hits',[p for p in hits if tier_of(Path(p))=='static']),('deferred',[p for p in hits if p not in selected and tier_of(Path(p))!='static'])]:
 print(label,len(files))
 (e/(label+'.txt')).write_text(''.join(p+'\n' for p in files))
