"""Which natural models escape the column count, or are counted wrongly. 10 covariates, n = 2,500."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import *
from sklearn.pipeline import make_pipeline, make_union
from sklearn.compose import ColumnTransformer, make_column_transformer
from sklearn.preprocessing import *
from sklearn.model_selection import GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.kernel_approximation import Nystroem
from sklearn.decomposition import PCA
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_selection import SelectKBest
from types import SimpleNamespace
from cleverly._design_width import fitted_columns
from cleverly._support import nuisance_class
from cleverly.data import CausalData
from cleverly.learners import GLM, SuperLearner
from tests.studies import ovb_limit_plain as s
fr=s.draw("B5",2500,3); data=CausalData.from_frame(fr,outcome="Y",treatment="A")
lr=lambda **k: LogisticRegression(max_iter=2000,**k)
P2=lambda: PolynomialFeatures(2,include_bias=False)
class Sub(LogisticRegression): pass
M={
"main logistic":(lr(),10),
"poly2 pipeline":(make_pipeline(P2(),lr()),65),
"scaler+poly2":(make_pipeline(StandardScaler(),P2(),lr()),65),
"minmax scaler+poly2":(make_pipeline(MinMaxScaler(),P2(),lr()),65),
"robust scaler+poly2":(make_pipeline(RobustScaler(),P2(),lr()),65),
"poly2 + scaler":(make_pipeline(P2(),StandardScaler(),lr()),65),
"poly2+logisticCV":(make_pipeline(P2(),LogisticRegressionCV(Cs=3,max_iter=2000)),65),
"poly2+L1 fixed":(make_pipeline(P2(),lr(C=.1,l1_ratio=1,solver="saga")),65),
"interaction_only":(make_pipeline(PolynomialFeatures(2,interaction_only=True,include_bias=False),lr()),55),
"GLM(interactions=2)":(GLM(interactions=2),55),
"spline pipeline":(make_pipeline(SplineTransformer(),lr()),60),
"column transformer poly2":(make_pipeline(ColumnTransformer([("p",P2(),slice(0,10))],remainder="passthrough"),lr()),65),
"column transformer spline":(make_pipeline(ColumnTransformer([("p",SplineTransformer(),slice(0,10))],remainder="passthrough"),lr()),60),
"feature union":(make_pipeline(make_union(P2(),SplineTransformer()),lr()),125),
"function transformer":(make_pipeline(FunctionTransformer(lambda x: np.column_stack([x]+[x[:,[i]]*x[:,i:] for i in range(x.shape[1])])),lr()),65),
"grid search over C of poly2":(GridSearchCV(make_pipeline(P2(),lr()),{"logisticregression__C":[.1,1,10]}),65),
"KBins one-hot":(make_pipeline(KBinsDiscretizer(5),lr()),40),
"subclass of LogisticRegression, main terms":(Sub(),10),
"poly2 + subclass":(make_pipeline(P2(),Sub()),65),
"SGDClassifier":(SGDClassifier(loss="log_loss"),10),
"poly2+SGD":(make_pipeline(P2(),SGDClassifier(loss="log_loss")),65),
"calibrated poly2":(CalibratedClassifierCV(make_pipeline(P2(),lr())),65),
"nystroem 100":(make_pipeline(Nystroem(n_components=100),lr()),100),
"PCA":(make_pipeline(PCA(5),lr()),5),
"BayesianRidge main":(BayesianRidge(),10),
"MLP":(MLPClassifier(),None),
"RBF SVC":(SVC(probability=True) if False else SVC(),None),
"forest":(RandomForestClassifier(),None),
"default (None)":(None,None),
"SuperLearner()":(SuperLearner(),None),
"SL[glm,poly2]":(SuperLearner([lr(),make_pipeline(P2(),lr())]),65),
"SL[poly2,forest]":(SuperLearner([make_pipeline(P2(),lr()),RandomForestClassifier()]),65),
"SL[column transformer poly2, main]":(SuperLearner([lr(),make_pipeline(ColumnTransformer([("p",P2(),slice(0,10))],remainder="passthrough"),lr())]),65),
}
from cleverly.learners import *
import cleverly.learners as L
print([n for n in L.__all__])
for k,(m,true) in M.items():
    est=SimpleNamespace(outcome_learner=lr(),treatment_learner=m); c=fitted_columns(est,data)
    est2=SimpleNamespace(outcome_learner=m,treatment_learner=RandomForestClassifier()); co=fitted_columns(est2,data)
    est3=SimpleNamespace(outcome_learner=RandomForestClassifier(),treatment_learner=m); ct=fitted_columns(est3,data)
    print(f"{k:45s} class={nuisance_class(m):10s} as g: {ct} as Q: {co} true {true}  {'ESCAPES' if true and true>11 and (ct or 0)**2/2500<=.05 else ''}")
