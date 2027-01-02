from pathlib import Path
import json
p=Path(__file__).parent
def lines(d,kind):return (p/f'{d}-{kind}.txt').read_text().splitlines()
a,b=map(lambda t:lines(t,'joint'),['base','tmle'])
assert len(a)==len(b)==60
for i in range(0,60,12):
    print(a[i])
    assert a[i+10:i+12]==b[i+10:i+12]
    for j in range(1,10):
        x,y=a[i+j],b[i+j]
        assert x.split(' None ')[0].split(' (')[0].rsplit(' ',1)[0] in y
        if j<=3:assert b[i+j].replace('fit ','retarget ',1)==b[i+j+6]
        if j<=6:print(' '.join(x.split()[:2]),'equal limits',x.split(' (')[-1]==y.split(' (')[-1] if '(' in x else 'both withheld')
    print('bootstrap and warnings equal')
matrix=lines('driver','matrix')
assert matrix==lines('tmle','matrix') and len(matrix)==20
print('matrix counts',sum(len(json.loads(x)[3]) for x in matrix),sum(len(json.loads(x)[4]) for x in matrix))
