import numpy as np
def keff(cells, counts):
    # cells: (C,p) phi patterns; counts: (C,L) level counts, level 0 = reference
    cells=np.asarray(cells,float); counts=np.asarray(counts,float)
    L=counts.shape[1]; p=cells.shape[1]
    J=np.zeros((p*(L-1),)*2)
    for phi,n in zip(cells,counts):
        nc=n.sum(); pc=n[1:]/nc
        J+=nc*np.kron(np.outer(phi,phi),np.diag(pc)-np.outer(pc,pc))
    Ji=np.linalg.inv(J); best=None
    for c,phi in enumerate(cells):
        for l in range(L-1):
            e=np.zeros(L-1); e[l]=1; v=np.kron(phi,e)
            q=v@Ji@v
            if best is None or q>best[0]: best=(q,c,l+1)
    # also coefficient-direction diag
    return 1/best[0], best[1:], 1/np.diag(Ji)
print("saturated {1,A1}, A1=1 cell 3 minority of 300, A1=0 cell 345/1700")
print(keff([[1,0],[1,1]],[[1355,345],[297,3]]))
print("complement: A1=0 weak")
print(keff([[1,0],[1,1]],[[997,3],[700,300]]))
print("balanced small cell 6/6")
print(keff([[1,0],[1,1]],[[1000,1000],[6,6]]))
print("additive A1+B, (1,1) empty, others thick")
print(keff([[1,0,0],[1,1,0],[1,0,1]],[[500,500],[400,100],[400,100]]))
print("additive, (1,1) occurring but determined (all level1), others thick")
print(keff([[1,0,0],[1,1,0],[1,0,1],[1,1,1]],[[500,500],[400,100],[400,100],[0,50]]))
print("additive all four cells, (1,1) thin 3")
print(keff([[1,0,0],[1,1,0],[1,0,1],[1,1,1]],[[500,500],[400,100],[400,100],[297,3]]))
print("additive all cells moderate 10 minority each in 3 cells")
print(keff([[1,0,0],[1,1,0],[1,0,1],[1,1,1]],[[990,10],[990,10],[990,10],[500,500]]))
print("3-level, intercept only, thin reference 4")
print(keff([[1]],[[4,1000,1000]]))
print("3-level, thin non-ref levels 6,6 thick ref")
print(keff([[1]],[[2000,6,6]]))
