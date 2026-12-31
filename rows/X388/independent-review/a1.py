import sys,warnings; warnings.simplefilter('ignore')
from routes import *
import cleverly; print(cleverly.__file__)
def far(kinds,origins):
    for kind in kinds:
        for m,s in [(0,1)]+origins:
            try:
                beta,ic=route(kind,m,s)
                if (m,s)==(0,1): ref,curve=beta,ic
                T=np.eye(len(beta)); T[0,1]=m; T[1,1]=s
                print(kind,m,s,'beta %.1e curve %.1e'%(np.max(abs(T@beta-ref)),np.max(abs(ic@T.T-curve))),flush=True)
            except Exception as e: print(kind,m,s,type(e).__name__,str(e)[:200],flush=True)
if __name__=='__main__':
    O=[cases['K'],cases['birth'],cases['year'],(20000.13,1),(0,1e-12),(0,1e12)]
    import cleverly.msm as M
    if hasattr(M,'_refined'):
        for m,s in O[:4]+[(45000.13,1)]+O[4:]:
            for n in (1200,60000): print('law',n,m,s,*law(m,s,n))
    else: enable(); import blipcheck; bl._read_node=blipcheck.mapped
    far(['long','hazard','blipP','blipQ'],O)
