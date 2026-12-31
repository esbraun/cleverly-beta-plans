"""Reconcile evidence in the build directory. Run from tmle."""
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parent
def lines(name): return (p/(name+'.txt')).read_text().splitlines()
def cases(name): return set(lines(name)[:-1])
assert lines('cases-base')==lines('cases-tmle')
print('D cases',len(lines('cases-base')),'identical')
assert lines('mutations')==lines('mutations-final')
print('mutations',len(lines('mutations-final'))//2,'caught and restored twice')
assert lines('replay')[-1].split()[-1]==next(l for l in lines('base') if l.startswith('default-True-True ')).split()[-2]
print('declared default repeat identical')
a,b=lines('checks-base'),lines('checks-tmle')
assert len(a)==len(b)==14
for i,line in enumerate(b):
    if line.startswith('True') and 'missing' not in line and '()' not in line:
        assert line.split()[-1]==a[i+1].split()[-1]==b[i+1].split()[-1]
    else:
        assert line.split()[-1]==a[i].split()[-1]
    if 'missing' in line: assert a[i]==line
assert all(l.endswith('True True') for l in lines('reports') if 'text,html' in l)
print('14 saved fit, score and correction comparisons passed, including missing outcomes')
fail=cases('targeted')|cases('static')
old=cases('basefail')
assert old<=fail
assert cases('repair')<=old
assert not cases('final')
print('first-run failures and errors',len(fail),'also on BASE',len(old))
for name in sorted(fail-old):
    print('repaired',name)
print('BASE failures and errors by file')
for k,n in sorted(Counter(x.split('::')[0] for x in old).items()):print(k,n)
assert not set(x.as_posix() for x in Path('tests').rglob('test_*memory*.py'))-set(lines('selected'))
print('all memory files selected')

