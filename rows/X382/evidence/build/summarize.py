"""Collect portable check summaries. Run at the parent directory of both worktrees."""
from pathlib import Path
import json,re
here=Path(__file__).resolve().parent
tmp=Path('tmp')
def read(name):return (tmp/(name+'.txt')).read_text(encoding='utf8').splitlines()
def save(name,lines):
    (here/(name+'.txt')).write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
def failed(name):return sorted(x[7:] for x in read(name) if x.startswith('FAILED '))
ours=sorted(failed('tmle-static')+failed('tmle-near'))
assert ours==failed('base-failures')==sorted((here/'failed-ids.txt').read_text().splitlines())
for case in ('tmle-static','tmle-near','base-failures','tmle-final-focus'):
    lines=read(case)
    keep=[x for x in lines if x.startswith(('checked import','additional files','FAILED ','SKIPPED ','E   Max relative','E   Max absolute','E   FileNotFoundError:'))]
    for i,s in enumerate(keep):
        if 'FileNotFoundError:' in s:
            keep[i]='FileNotFoundError: tests/canonical/'+s.replace('\\','/').replace('//','/').split('tests/canonical/')[-1].rstrip("'")
    save(case,list(dict.fromkeys(keep))+[lines[-1]])
    print(case,lines[-1])
for key in ('tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz','tests/canonical/npcausal_incremental/replicates.parquet','tests/canonical/npcausal_stratified_incremental/replicates.parquet','tests/canonical/ltmle/replicates.parquet'):
    for tree in ('base','tmle'):assert not (Path(tree)/key).exists()
print('Same 27 failure IDs, four absent files')
save('gates',[read(x)[-1] for x in ('lint','format','types2')]+[x.strip() for x in read('docs') if 'Could not import extension' in x or x.startswith('nox > Session')])
for p in tmp.glob('*.md.txt'):
    save('prose-'+p.name[:-4],p.read_text(encoding='utf8').splitlines())
for p in here.iterdir():
    if p.is_file():
        s=p.read_text(encoding='utf8')
        assert Path.cwd().name not in s,p
        assert p.stat().st_size<1000000
        if b'\r' in p.read_bytes():p.write_text(s,encoding='utf8',newline='\n')
print('Portable files, LF, each below 1 MB')
