import warnings; warnings.simplefilter("ignore")
from base import *
from cleverly import LearnedRuleContrast
from cleverly.interventions import Static
from sklearn.linear_model import LogisticRegression
r0 = np.random.default_rng(1); n=3000; W1,W2=r0.normal(size=n),r0.normal(size=n); A=r0.binomial(1,expit(0.3*W1)).astype(float)
Y=r0.binomial(1,expit(-0.3+0.6*W2+2*A)).astype(float); df=pd.DataFrame(dict(W1=W1,W2=W2,A=A,Y=Y))
r = sstudy(df).estimate(LearnedRuleContrast(against=(Static(1),)), method=smethod(n_folds=5, fold_evaluation=False, q=LogisticRegression(max_iter=1000)))
C = r["ate_learned_rule[learned rule vs always 1]"]
for a in ['psi','std_error','variance','ci','residual_margin','rule_widened','range_interval','plugin_interval','plugin_std_error','interval_scale','inference','effective_df','reference_df','small_sample_df','variance_source']:
    print(a, getattr(C,a))
print(np.abs(C.influence_curve).max())
print(r.summary())
