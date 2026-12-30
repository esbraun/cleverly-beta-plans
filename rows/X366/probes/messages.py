"""C-TMLE messages: repeats, declared split; learned fit; R3 lists."""
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "evidence-review"), os.getcwd()]
from base import *
from cleverly.interventions.learned import LearnedRule
def run2(*a,**k):
    try: fit(*a,**k); print("fits")
    except Exception as e: print(type(e).__name__,str(e)[:330])
class Bomb(LinearRegression):
    def fit(self,*a,**k): raise RuntimeError("learner ran")
def seeds(i): return [int(j)%(2**31-1) for j in np.random.SeedSequence(i).generate_state(2)]
z=d.copy(); z.loc[fold(seeds(0)[1]),"w"]=0
run2(z,CTMLE,repeats=2,selection_folds=5,outcome_learner=Bomb())
z=d.copy(); f=fold(0); z.loc[f,"w"]=0
run2(z,t="ey_learned_rule",learned_rule=LearnedRule(),outcome_learner=Bomb())
z=d.copy(); lab=random_partition(n,5,seed=0).assignment; z.loc[lab<2,"a"]=0
run2(z,t="att",targeting_scheme="fold",outcome_learner=Bomb())
z["w"]=np.where(lab==4,2.,1.)
run2(z,t="att",cv_evaluation=True,outcome_learner=Bomb())
z=d.assign(w=np.where((lab==0)&(a==1),1e-300,1.))
run2(z,t="atc",targeting_scheme="fold",outcome_learner=Bomb())
