"""Single-thread shortcut for independent-review/crossfit.py only, unit weights.
Use the same sklearn losses, scipy solves and tree builders without per-fold validation.
"""
import numpy as np
from scipy import linalg
from scipy.special import expit
from scipy.optimize import _lbfgsb
from sklearn.tree import _classes as trees
from sklearn.linear_model._logistic import LinearModelLoss, HalfBinomialLoss
from cleverly.estimators import reduced
import crossfit as c

loss=LinearModelLoss(base_loss=HalfBinomialLoss(),fit_intercept=True)
def logistic(x,y):
    n=x.shape[1]+1
    b=np.zeros(n)
    i=lambda m:np.zeros(m,dtype=np.int32)
    f,g=0.,np.zeros(n)
    task=i(2)
    args=(np.zeros(25*n+1180),i(3*n),task,i(4),i(44),np.zeros(29),50,i(2))
    lo,hi,nb=np.zeros(n),np.zeros(n),i(n)
    w=np.ones(len(x))
    for _ in range(4000):
        _lbfgsb.setulb(10,b,lo,hi,nb,f,g,64.,1.e-4,*args)
        if task[0]==3:
            f,g=loss.loss_gradient(b,x,y,w,0,0.,1)
        elif task[0]!=1:
            return b
    raise ValueError('iterations')

rng=np.random.RandomState(0)
def predict(z,x,y,u):
    if isinstance(z,c.Means):
        return z.fit(x,y).predict(u)
    if isinstance(z,c.S.LinearRegression):
        mx,my=x.mean(axis=0),y.mean()
        b=linalg.lstsq(x-mx,y-my,cond=z.tol,check_finite=False)[0]
        return u@b+(my-mx@b)
    if isinstance(z,c.S.LogisticRegression):
        b=logistic(x,y)
        return expit(u@b[:-1]+b[-1])
    assert isinstance(z,(c.TR,c.TC)) and z.min_samples_leaf==40
    cls=isinstance(z,c.TC)
    counts=np.array([2 if cls else 1],dtype=np.intp)
    crit=trees.CRITERIA_CLF['gini'](1,counts) if cls else trees.CRITERIA_REG['squared_error'](1,len(x))
    splitter=trees.DENSE_SPLITTERS['best'](crit,1,40,0.,rng,None)
    tree=trees.Tree(1,counts,1,np.array([-1],dtype=np.intp))
    builder=trees.DepthFirstTreeBuilder(splitter,80,40,0.,2147483647,0.)
    builder.build(tree,x.astype('f'),y[:,None],np.ones(len(x)),None)
    return tree.predict(u.astype('f'))[:,int(cls)]

def slab(learner,*,matrix,training,companion,fit_mask,data,nuisance,clip,**kw):
    assert matrix.shape==(data.n,1) and np.all(data.weights==1)
    out=np.empty(data.n)
    extra=np.empty((len(training),data.n))
    for j,(train,test) in enumerate(nuisance.folds):
        rows=train if fit_mask is None else train[fit_mask[train]]
        x,y=training[j]
        u=np.concatenate((matrix[test],companion[j].reshape(-1,1)))
        a=predict(learner,x[rows].reshape(-1,1),y[rows],u)
        if clip is not None: np.clip(a,*clip,out=a)
        out[test]=a[:len(test)]
        extra[j]=a[len(test):]
    return out,extra

def install():
    reduced._slab_column=slab
