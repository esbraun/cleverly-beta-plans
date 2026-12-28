"""ownership of every fit-kind's results for FrozenEstimator in SuperLearner dict / list libs, stacking"""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import *
from sklearn.ensemble import StackingRegressor, VotingRegressor
from sklearn.model_selection import GridSearchCV
from sklearn.compose import TransformedTargetRegressor
from cleverly.learners._settled import own_copy
from cleverly import SuperLearner
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
from tests.unit._settings_ownership_support import walk
X=np.random.rand(20,2); m=Ridge().fit(X,X[:,0]); fz=FrozenEstimator(m)
import inspect; print(inspect.signature(SuperLearner))
for name,l in {'stack':StackingRegressor([('a',fz),('b',Ridge())],final_estimator=fz),'vote':VotingRegressor([('a',fz)]),'grid':GridSearchCV(Ridge(),{'alpha':[1.]}),'gridgrid':GridSearchCV(TransformedTargetRegressor(Ridge()),{'regressor':[fz,Ridge()]}),'ttr':TransformedTargetRegressor(fz)}.items():
    c=own_copy(l,{}); w=walk(c); print(name,'shares model:',id(m) in w, w.get(id(m),('',))[0])
for lib in ([('a',fz),('b',Ridge())],[fz,Ridge()],{'a':fz}):
    try:
        l=SuperLearner(lib); c=own_copy(l,{}); w=walk(c); print('SL',type(lib).__name__,id(m) in w, w.get(id(m),('',))[0])
    except Exception as e: print('SL',type(e),str(e)[:100])
