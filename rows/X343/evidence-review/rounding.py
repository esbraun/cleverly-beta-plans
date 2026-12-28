"""Finding 3: the size against which rounding is read, the plan's coefficient-wise one and the probe's cell-wise one, and whether a
decision depends on it. usage: rounding.py <probes> <draws>"""
import sys; sys.path.insert(0,sys.argv[1]); import numpy as np,warnings; warnings.simplefilter('ignore')
import contrasts,hz,sim
def both(a):
    P,A,pc=hz.C['m']; data,model,_=hz.C['f'][0]; J=len(hz.C['f']); w=np.asarray(data.weights,float); inv=np.linalg.inv(hz.C['j']).T
    B=np.asarray(pc.design(np.arange(data.n))@inv); plan=(w[:,None]*np.abs(B*a).sum(-1).reshape(data.n,-1)).max()
    ph=np.einsum('icp,jp->jic',model.design,(inv@a).reshape(J,-1))
    probe=max((np.einsum('cit,ic->it',P,abs(ph[l]))+np.einsum('citj,jic->it',abs(A),abs(ph))).max() for l in range(J))
    eta=np.abs((B*a).sum(-1).reshape(data.n,-1)*w[:,None]); e=eta[eta>0]
    # loadings that one cut counts and the other does not, and the empty band between rounding and signal
    lo,hi=sorted([plan*1e-9,probe*1e-9]); return plan,probe,int(((e>lo)&(e<=hi)).sum()),e[e<=lo].max(initial=0),e[e>hi].min(initial=np.inf)
r=[];out=[]
for law in('hor_40_.25_.2','two_40_.25_.2_1.'):
    for s in range(int(sys.argv[2])):
        t=contrasts.one(law,s)
        if 'err' in t[0]: continue
        e=np.eye(5 if law[0]=='h' else 6); cs=[e[4],e[2]+e[4],e[2]-e[4],e[0]+.04*e[2],e.sum(0)] if law[0]=='h' else [e[2],e[2]-e[5],e[2]+e[5]]
        for i,c in enumerate(cs):
            q=both(c); r.append((law,i)+q)
            if s==0: print(law,i,'plan %.6f probe %.6f between the cuts %d; largest below %.1e smallest above %.1e'%q)
print('contrasts',len(r),'ratio probe/plan',min(x[3]/x[2] for x in r),max(x[3]/x[2] for x in r),'loadings between the cuts',sum(x[4] for x in r),'largest loading below',max(x[5] for x in r),'smallest above',min(x[6] for x in r))
