"""Distance of best, last and repaired from the solved fit, in SE, for the plan's witness."""

from fit import fit,np
from count import settings
root,r0,_=fit(937409101,'relative','last')
E=lambda r:np.array([e.psi for e in r.estimates.values()]);SE=lambda r:np.array([(e.ci[1]-e.ci[0])/3.919928 for e in r.estimates.values()])
print('root',E(r0),SE(r0))
for m in('best','last'):
    f,r,_=fit(937409101,'scaled_var',m); print(m,E(r),((E(r)-E(r0))/SE(r0)).round(4),f.rule_ratio)
B=[];L=[]
for i in range(60):
    a=settings(i,'external')
    f,b,_=fit(837409100+i,'scaled_var','best',**a)
    if f.best_iterate==f.n_iter: continue
    g,l,_=fit(837409100+i,'scaled_var','last',**settings(i,'external'))
    if not g.converged: continue
    h,t,_=fit(837409100+i,'relative','last',**(settings(i,'external')|dict(max_iter=3000)))
    if not h.converged: print(i,'root unsolved'); continue
    B.append((E(b)-E(t))/SE(t)); L.append((E(l)-E(t))/SE(t))
B,L=map(np.array,(B,L)); print(len(B),'max|z| best',np.abs(B).max(1).round(3),'last',np.abs(L).max(1).round(3))
print('last nearer in',np.sum(np.abs(L).max(1)<np.abs(B).max(1)))
