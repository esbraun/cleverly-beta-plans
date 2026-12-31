from base import *
d=7.5e-10
x=np.array([[1,0,0,0],[1,d,0,0],[1,-d,0,0],[0,1,0,0],[0,0,1,1],[0,0,1,-1.]])
if __name__=='__main__':
 for a in (x,x[[1,0,2,3,4,5]]):
    print(piv(a),both(a),both(a,s=0))
