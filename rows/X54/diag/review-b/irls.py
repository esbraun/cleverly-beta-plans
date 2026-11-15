import sys, numpy as np, warnings
sys.path.insert(0,'/home/user/x54-b')
from tests.studies import boundary_node_laws as laws, boundary_node_ltmle as study, boundary_node_pilot as pilot
import tests.studies.fractional_glm as fg
orig=fg.QuasiBinomialGLM.fit
def spy(self,X,y,sample_weight=None):
    try: return orig(self,X,y,sample_weight)
    except RuntimeError:
        y=np.asarray(y,float); w=np.ones_like(y) if sample_weight is None else np.asarray(sample_weight)
        pos=w>0
        print('rows',pos.sum(),'y>0.5',(y[pos]>0.5).sum(),'min nonzero y',y[pos][y[pos]>0].min() if (y[pos]>0).any() else None,'max',y[pos].max(), 'n distinct',len(np.unique(y[pos])))
        print('quantiles',np.quantile(y[pos],[0,.1,.5,.9,1]))
        raise
fg.QuasiBinomialGLM.fit=spy
cell=study.CELL_BY_NAME['interior_n200_crossfit']
for rep in (10,118):
    frame=laws.law_of('interior').draw(200,np.random.default_rng(pilot.draw_seed(cell.name,rep)))
    try: study.draw_arms(frame,cell,laws.law_of('interior').truths())
    except Exception as e: print(rep,type(e).__name__,str(e)[:100])
