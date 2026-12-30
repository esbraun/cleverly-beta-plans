exec(open('scratch/mixed.py').read())
from cleverly.interventions import Incremental
for factor in [1.,2.]:
 r=LTMLE({"r":Incremental(factor)},n_folds=1,random_state=0,q_bounds=(-10,10),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
  f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]],treatment_probabilities=np.full((400,1),.5))
 plan=r.repeats[0].replay_recipe.plans[0]
 print(factor,plan.node_factors,plan.regimen,r.estimate.inference)
exec(open('scratch/tests.py').read())
