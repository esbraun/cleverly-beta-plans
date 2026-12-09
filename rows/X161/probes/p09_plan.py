import warnings; warnings.simplefilter("ignore")
from base import *
from cleverly.interventions import LearnedRule
from cleverly.bases import Modifiers
df, _ = synth(n=2000, seed=3)
ep = LearnedRule(loss="ep", modifiers=Modifiers(["W1", "W2"], domains={"W1": (-6, 6), "W2": (-6, 6)}))
p = sstudy(df).planned_fits(LearnedRuleValue(rule=ep), method=smethod(n_folds=10))
print(p.summary() if hasattr(p, "summary") else p)
print(p.to_frame() if hasattr(p, "to_frame") else "")
