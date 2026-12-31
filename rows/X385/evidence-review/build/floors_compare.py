import json,collections
a,b=[json.load(open(f'fl_{k}.json')) for k in('old','new')]
print(len(a),len(b),len(set(a)^set(b)))
C=collections.Counter()
for k in a:
    if a[k]!=b[k]: C[(k[0],k.split('|')[-1],tuple(a[k]) if k[0]=='P' else ('meas' if not a[k][1] else 'unm','rise' if a[k][0]<b[k][0] else 'same' if a[k][0]==b[k][0] else 'FALL'),tuple(b[k]))]+=1
for k,v in sorted(C.items(),key=str): print(k,v)
print('marked now',sum(v[1] for k,v in b.items() if k[0]=='L'),'before',sum(v[1] for k,v in a.items() if k[0]=='L'))
print('any fall',[k for k in a if b[k][0]<a[k][0]])
print([ (k,a[k],b[k]) for k in a if k[0]=='L' and '|rule' in k and a[k][0]<b[k][0]])
print('below 40 left',collections.Counter(k.split('|')[-1] for k,v in b.items() if k[0]=='L' and v[0]<40))
