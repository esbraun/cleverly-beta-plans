import numpy as np
a,b=[np.load(here/(t+'.npz')) for t in ('base','tmle')]
for key in a:
    if key.endswith(('ic','qr','pooled')) and not key.startswith('control') or key.startswith('check'): continue
    if key.endswith(('ic','qr')): continue
    print(key,[s or 'point/SE' for s in ('','ic','qr') if key+s in a and a[key+s].tobytes()!=b[key+s].tobytes()])
for kind in ('line','cart'):
    for ref in ('in','foldwise'):
        ks=[str(i)+kind for i in range(71,76)]
        x,y=[np.vstack([abs(d[k+'pooled']-d[k+ref]) for k in ks])[:,:2] for d in (a,b)]
        print(kind,ref,'closer',(y<x).sum(0),'farther',(y>x).sum(0),'mean gaps',x.mean(0),y.mean(0))
for t,method in [('tmle','own'),('base','old')]:
    lines=(here/(t+'.txt')).read_text().splitlines()
    print(t,np.max([list(map(float,l.split()[-5:])) for l in lines if l.startswith(method)],0))
