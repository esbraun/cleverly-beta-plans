"""per side and cause: S, E, N of the varying sets, and Ns, the noise of the silent sets at their assumed rate"""
import numpy as np, cleverly.inference._silent_outcomes as M, inspect, types
src=inspect.getsource(M._block_sums).replace('np.zeros((2, 3))','np.zeros((2, 4))').replace('def _block_sums','def sums4')
src=src.replace("            out[side, 0] += share * float(np.sum(eta[at] ** 2))\n","            out[side, 0] += share * float(np.sum(eta[at] ** 2))\n            out[side, 3] += share * away(block, counts, int(block.codes[at[0]])) * float(np.sum(eta[at] ** 4))\n")
src=src.replace("            out[side, 0] += share * float(np.sum(own**2))\n","            out[side, 0] += share * float(np.sum(own**2))\n            out[side, 3] += share * away(block, counts, code) * float(np.sum(own**4))\n")
def away(block,counts,code):
    o=int(counts.sum()-counts[code]); return block.variance if not o else float(counts@(block.values-block.values[code])**2)/o
ns=dict(vars(M)); ns['away']=away; exec(src,ns); sums4=ns['sums4']
def parts(d,a):
    a=np.asarray(a,float); V=float(a@d.variance@a)*d.rows.count**2 if d.variance is not None else 0.
    if not d.outcomes: return dict(V=V,P=np.zeros((0,2,4)))
    fl=1e-9*max(float(np.max(np.abs(b.loadings)@np.abs(a),initial=0)) for b in d.outcomes); c=sorted({b.cause for b in d.outcomes}); P={k:np.zeros((2,4)) for k in c}
    for b in d.outcomes: P[b.cause]=P[b.cause]+sums4(b,a,fl)
    return dict(V=V,P=np.array(list(P.values())))
def share(q,rule):
    h=0.
    for S,E,N,Q in q['P'].reshape(-1,4):
        if rule=='base': D=N**.5
        if rule=='R1': D=(N+min(Q,N))**.5
        if rule=='R2': D=(N+Q)**.5 if N>0 else 0.
        if rule[0]=='K': D=(N+min(Q,float(rule[1:])*N))**.5
        if rule=='R3': D=1.5*N**.5
        h+=max(0.,S-max(0.,min(E,D)+D))
    return h/(h+q['V']) if h+q['V']>0 else 0.
