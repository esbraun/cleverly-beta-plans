import numpy as np
from scipy.interpolate import BSpline
from numpy.polynomial.legendre import leggauss
def bs(u,k):
    t=np.r_[[0]*4,np.linspace(0,1,k+2)[1:-1],[1]*4]; nb=len(t)-4
    return np.column_stack([BSpline(t,np.eye(nb)[i],3,extrapolate=False)(u) for i in range(nb)])[:,1:]
x,wq=leggauss(64); W1,W2=np.meshgrid(x,x,indexing='ij'); W1=W1.ravel();W2=W2.ravel(); wt=np.outer(wq,wq).ravel()/4
for law,extra in [("PL",0),("DL",1)]:
  for W3 in (0,1):
    pass
  rows=[]
  for k in (2,4,8,16):
    Xs=[];ys=[];ws=[]
    for W3 in (0,1):
      lp=0.3+0.9*W1-0.7*W2+0.8*W1*W2+0.3*W3+extra*0.6*np.sin(np.pi*W1)
      g=1/(1+np.exp(-lp)); u1=(W1+1)/2; u2=(W2+1)/2  # ECDF of U(-1,1)
      main=np.column_stack([u1,u2,np.full_like(u1,W3)])
      pp=np.column_stack([main[:,0]*main[:,1],main[:,0]*main[:,2],main[:,1]*main[:,2]])
      B=np.column_stack([np.ones_like(u1),main,bs(u1,k),bs(u2,k),pp])
      Xs.append(B);ys.append(1/g);ws.append(0.5*wt*g)   # treated-arm projection weight g
    B=np.vstack(Xs);y=np.concatenate(ys);w=np.concatenate(ws)
    sw=np.sqrt(w);coef,*_=np.linalg.lstsq(B*sw[:,None],y*sw,rcond=None)
    r=y-B@coef; rel=np.sqrt(np.sum(w*r**2)/np.sum(w*y**2)); rows.append((k,B.shape[1],np.sqrt(np.sum(w*r**2)),rel))
  for r in rows: print(law,"knots=%d p=%d  ||alpha0-alphabar||_L2(g)=%.4f  rel=%.4f"%r)
