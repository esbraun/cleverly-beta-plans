from pathlib import Path
import subprocess,collections
base="3896fb6bde954ce310d27d2f19f3e1921c830274"
def git(*args):
    return subprocess.check_output(['git',*args],encoding='utf8').splitlines()
paths=['docs','src','tests/unit','tests/studies','tests/tiers.py','tests/canonical/clause-bindings.csv','tests/canonical/recorded-before.md']
def files(head):
    return set(git('diff','--name-only',base,head,'--',*paths))
common=sorted(files('HEAD')&files('MERGE_HEAD'))
assert len(common)==32
for f in common:
    t=Path(f).read_text(encoding='utf8')
    assert not any(line=='=======' or line.startswith(('<<<<<<< ','>>>>>>> ')) for line in t.splitlines())
    print(f)
    for rev in ('HEAD','MERGE_HEAD'):
        d=git('diff','-U0',base,rev,'--',f)
        added=[x[1:] for x in d if x.startswith('+') and not x.startswith('+++') and x.strip()!='+']
        missing=[x for x in added if x not in t]
        print(' ',rev,len(added),'added lines, absent verbatim',len(missing))
        for x in missing[:12]:print('   ',x[:115])
        if f.startswith('docs/'):
            print('   ', ' / '.join(x[:80] for x in added[:2]))
    if f.endswith('.csv'):
        rows=lambda p: collections.Counter(Path(p).read_text(encoding='utf8').splitlines())
        for tree in ['before','main']:
            delta=rows('../'+tree+'/'+f)-rows(f)
            print('  replaced rows',tree,len(delta))
            for x in list(delta)[:3]:print(x[:140])
