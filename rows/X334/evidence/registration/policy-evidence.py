"""From tmle. Collect commands, compare failed IDs and repeat the inventory."""
from pathlib import Path
import subprocess
e=Path(__file__).parent
def run(*cmd):
    return subprocess.check_output(cmd,stderr=subprocess.DEVNULL).decode().replace('\r\n','\n')
def read(name):
    return Path('../scratch/policy-'+name+'.log').read_text(encoding='utf8').splitlines()
def fails(lines):
    return {s.split(' - ')[0][7:] for s in lines if s.startswith('FAILED ')}
logs=['PYTHONDONTWRITEBYTECODE=1, PYTHONPATH tree/src then tree. Checked cleverly.__file__ for each selection. Serial pytest via policy-checks.py.']
bad=set()
for name in ['reg','design','static','audits','near','exempt','pages','failures','last']:
    tree='base' if name=='failures' else 'tmle'
    if not Path(f'../scratch/policy-{tree}-{name}.log').exists():continue
    rows=read(tree+'-'+name)
    logs+=['',tree+' '+name,rows[0],rows[1],rows[-1]]
    lost=fails(rows)
    if name=='pages':
        logs.extend(row for row in rows if 'test_one_wrong_fit[' in row or 'test_replay[' in row)
    logs+=sorted(lost)
    if name=='failures':
        assert lost<=bad
        logs.append(f'BASE reproduces {len(lost)} of {len(bad)}. Difference '+str(sorted(bad-lost)))
    elif name!='last':bad|=lost
    print(name,rows[-1])
for tree in ['','base-']:
    logs.append(next(s.strip() for s in read(tree+'site') if 'sphinx.errors.ExtensionError:' in s))
logs.extend(line for line in read('prose2') if 'sentence(s)' in line or 'longest' in line)
for name in ['impact','base-impact','impact2','impact3','headimpact','finalimpact']:
    if Path(f'../scratch/policy-{name}.log').exists():
        logs.append(name+' '+read(name)[-1])
        logs.extend(s for s in read(name) if ' | MISSING |' in s or ' | WAIVED |' in s)
(e/'policy-checks.txt').write_text('\n'.join(logs).replace('\\','/')+'\n',newline='\n')
changed=run('git','status','--short','--untracked-files=all')
print('changed',len(changed.splitlines()))
for line in changed.splitlines():
    path=Path(line[3:])
    if path.is_file() and path.suffix!='.parquet':assert b'\r\n' not in path.read_bytes(),path
    if line[3:].startswith('src/'):assert path.as_posix()=='src/cleverly/_support_families/_exempt.py'
(e/'policy-changed.txt').write_text(changed,newline='\n')
inventory=run('rg','-n','--max-columns','500','mtp[-_]policy[-_]variance|20265005|58538bfa7ce7a|replacement results pending|policy collection|correlated-contrast-interval','tests','docs','src','-g','*.py','-g','*.md','-g','*.csv')
(e/'policy-after.txt').write_text(inventory,newline='\n')
for path in e.glob('policy-*'):
    assert path.stat().st_size<1000000 and b'\r\n' not in path.read_bytes(),path
    assert str(Path.cwd().parent).encode() not in path.read_bytes(),path
