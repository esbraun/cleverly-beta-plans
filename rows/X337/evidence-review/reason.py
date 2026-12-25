from common import *
from f6 import fit,d,mu
from sklearn.linear_model import LogisticRegression
for U in (1e6,1e9,1e12): print("%.0e"%U, fit(d,lambda x:mu(x[:,0],x[:,1]),U,LogisticRegression())[0]["ate"].support.reason[:900])
