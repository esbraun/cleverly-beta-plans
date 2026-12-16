import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
from cleverly import AdaptiveTMLEMethod, CrossFitting, Targeting, TMLEMethod
print(CrossFitting().stratify_by)
for kw in (dict(stratify_by="treatment"), dict(stratify_by="outcome"), dict(targeting_scheme="fold"), dict(fold_evaluation=True)):
    check("348 cross_fitting "+str(kw), lambda kw=kw: AdaptiveTMLEMethod(cross_fitting=CrossFitting(n_folds=5, **kw)), "MethodConfigurationError", None)
