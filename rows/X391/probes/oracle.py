import numpy as np
def check(blocks):
    num=den=loss=0
    for w in blocks:
        h=np.asarray(w)/sum(w)
        D=np.diag(h)@(np.eye(len(h))-h[None,:])
        retained=(D**2).sum(0)
        den+=h@h
        num+=retained.sum()
        loss=max(loss,2*h.max()-h@h)
        assert np.allclose(1-retained/h**2,2*h-h@h)
    print(len(blocks),len(blocks[0]),round(1-num/den,6),round(loss,6),num/den>=.93**2,loss<=.1351,min(map(len,blocks))>=8)
for m in [1,3,7,8,15,16,20]:
    check([[1]*m]*10)
    if m>1: check([[1]*(m//2),[1]*((m+1)//2)]*5)
check([[4]+[1]*11]*10)
check([[1]*8]*9+[[1]*7])
check([[4,1]*16]*10)
