"""Fits shared by the part_b_*.py probes. Run each with PYTHONPATH=<tree>/src, one BLAS thread; seeded."""
import os,sys,warnings,threading
warnings.simplefilter("ignore")
import numpy as np,pandas as pd
from array import array
from sklearn.base import BaseEstimator,RegressorMixin,clone
from sklearn.linear_model import LinearRegression,LogisticRegression,Ridge
from sklearn.ensemble import RandomForestRegressor,RandomForestClassifier
from sklearn.frozen import FrozenEstimator
from sklearn.compose import TransformedTargetRegressor
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from cleverly import *
from cleverly.datasets import make_linear_ate,make_longitudinal
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps,loads
from cleverly.longitudinal import LTMLE
from cleverly.validation import refute
from cleverly.validation._interpretation import fit_configuration as cfg
W=("W1","W2","W3","W4")
FRAME,_=make_linear_ate(n=300,seed=3)
ROLES=dict(outcome="Y",treatment="A",covariates=list(W))
POINT=PointTreatment(outcome="Y",treatment="A",adjustment=W)
PANEL,_=make_longitudinal(n=300,seed=12)
NODES=dict(outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"])
def ps(**c): return dict(outcome_learner=Ridge(),treatment_learner=LogisticRegression(),cross_fit=False,q_bounds=(-40.,40.),random_state=0)|c
def ls(**c): return dict(outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),random_state=5,n_folds=2,simultaneous=False)|c
def fit(m,**c): return TMLE(estimands=("ate",),**ps(outcome_learner=m,**c)).fit(FRAME,**ROLES).single()
def num(r): return [round(float(v.psi),10) for v in r.estimates.values()]
def refit(r): return num(r.estimator.refit(r.data,random_state=r.estimator.random_state))
X=np.column_stack([FRAME["A"],FRAME[list(W)]]); Y=FRAME.Y.to_numpy()
