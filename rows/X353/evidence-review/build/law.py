import numpy as np
from tests.studies import thin_node_supplement as s
x=s.CELLS["unequal"]
f=s.draw(x,np.random.default_rng(778))
class Spy(s.LogisticRegression):
    def fit(self,X,y,*a,**kw):
        if len(X)==f.C1.sum():
            super().fit(X,y,*a,**kw)
            print(np.unique(X,axis=0).tolist(),self.C)
        else: super().fit(X,y,*a,**kw)
        return self
s.logistic=lambda:Spy(C=1e6,max_iter=3000)
s.fit(x,f)
A=np.array([[1,w,a,w*a] for w in (0,1) for a in (0,1)])
print(np.linalg.matrix_rank(A[:,:3]),np.linalg.matrix_rank(A))
