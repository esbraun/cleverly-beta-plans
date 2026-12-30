import json,re
from pathlib import Path
here=Path(__file__).resolve().parent
def read(name):
    return (here/(name+'.txt')).read_text(encoding='utf8').splitlines()
def lines(name,pattern):
    return [l for l in read(name) if re.search(pattern,l)]
def other(t):
    return [l for case in ('other','remaining') for l in lines(case+'-'+t,r' [0-9a-f]{64}$')]
assert len(other('main'))==34 and other('main')==other('tmle')
print('main unchanged hashes',len(other('main')))
a,b=[lines(t,'^fit ') for t in ('before','merged')]
assert len(a)==48 and a==b
print('X381 unchanged score fits',len(a),'reported rows',sum(len(json.loads(x.split(' ',3)[-1])) for x in a))
assert lines('before','ZeroDivisionError')==lines('merged','ZeroDivisionError')
print(*lines('merged','ZeroDivisionError'),sep='\n')
assert lines('active-before','^linear ')==lines('active-tmle','^linear ')
print('active linear curve identical')
print('score, row, SE before/after/change, offset before/after/change')
for u,v in zip(*(json.loads(lines('active-'+t,'^fit ')[0].split(' ',3)[-1]) for t in ('before','tmle')),strict=True):
    assert u[:3]==v[:3] and u[5:]==v[5:]
    print(*u[:2],*[f'{x:.9f}' for j in (3,4) for x in (u[j],v[j],v[j]-u[j])])
print('active point estimates, reference df, inference and labels unchanged')
