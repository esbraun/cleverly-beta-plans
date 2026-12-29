from pathlib import Path
import warnings, time, json
import numpy as np
from tests.studies import targeting_curves as s,targeting_curves_properties as p
warnings.filterwarnings('ignore')
D=Path(__file__).parent
g=s.GROUP_BY_LABEL['S']
def score(f,i):
    order=np.random.default_rng(i).permutation(len(f))
    train,ev=map(np.sort,np.split(order,2))
    effect=s._study(g,f.iloc[train].reset_index(drop=True)).identify(s.ConditionalContrast(s.SPLIT_MODIFIERS,model=s.SPLIT_BASIS))
    fitted=effect.estimate(**s.learners(g,s.law_of(g)),random_state=i).effect_curve()
    e=f.iloc[ev]
    return e,np.asarray(fitted.predict(e[['W1','W2','W3']]),float)
if __name__=='__main__':
    for j in range(0,g.replicates,25):
        path=D/f'split{j}.npz'
        if path.exists():
            try:
                with np.load(path) as z:z['score']
                continue
            except Exception:pass
        a=[]
        for i in range(j,min(g.replicates,j+25)):
            f,_=p._draw('S',i)
            e,v=score(f,i)
            a.append(v)
            if i==0:
                effect=s._study(g,f).identify(s.ConditionalContrast(s.SPLIT_MODIFIERS,model=s.SPLIT_BASIS))
                fitted=effect.estimate(**s.learners(g,s.law_of(g)),random_state=i).effect_curve()
                curve=fitted.diagnostics.targeting_curve(n_half_samples=50,random_state=i)
                w=curve.score_curve.predict(e[['W1','W2','W3']])
                print('full comparison',np.max(abs(w-v)),flush=True)
                np.testing.assert_allclose(v,w,atol=1e-10)
        np.savez(path,score=a)
        print(i,time.process_time(),flush=True)
