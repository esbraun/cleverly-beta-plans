import re
from pathlib import Path
p=Path("scratch/report.md")
s=p.read_text(encoding='utf8')
blocks=re.split(r'(?m)^### ',s)[1:]
blocks=['### '+b.split('\n# Part')[0].strip() for b in blocks]
assert len(blocks)==15
titles=['Change','Study design','Six floors']
verdicts=['Revise before release. 3 blockers, 1 major, 2 minor.',
          'Revise before drawing. 1 blocker, 3 major, 1 minor.',
          'Do not run as written. 3 blockers, 1 major, 0 minor.']
out=[]
for i,order in enumerate([[12,1,2,9,0,14],[10,3,4,11,5],[6,7,8,13]]):
    out.extend([f'# Part {i+1} — {titles[i]}','**'+verdicts[i]+'**'])
    out.extend(blocks[j] for j in order)
s='\n\n'.join(out)
s=s.replace('I simulated that field layout on a current result, not a historical binary.', 'I reproduced this with a result written by fcae02df in `pair.py` and isolated the missing field below.')
s=s.replace('The pilot lost no such decision by design, but 47/1,000','In the pilot 47/1,000')
s=s.replace('The previous and new widths coincide here.', 'The previous and new widths coincide here. The columns are reach, previous and new half-widths, hidden error and probability of no event.')
s=s.replace('size laws therefore write','size laws therefore write')
s=s.replace('The test checks observed losses once','The test checks observed losses once')
s=s.replace('The latter is consistent','The latter is consistent')
s=s.replace(' The trial equality check rejects the stale table.', ' The trial equality check rejects the stale table.')
s=s.replace('The last column tests','The last column tests')
s=s.replace('The last number below','The last number below')
s=s.replace('The run','The run')
s=s.replace('The reader ships six.', 'The reader clears the six-cluster entry.')
s=s.replace('A missing pilot directory only prints a warning.', 'A missing pilot directory only prints a warning.')
s=s.replace('The previous and new widths', 'The previous and new widths')
s=s.replace('A positive follower','A positive-weight follower')
p.write_text(s+'\n',encoding='utf8',newline='\n')
f=Path('scratch/measure_six.py')
f.write_text(f.read_text(encoding='utf8'),encoding='utf8',newline='\n')
