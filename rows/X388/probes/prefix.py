from blipcheck import *
import cleverly.longitudinal._prefix as pre
fold=pre._fold_regressions

def local(data,time,target,train,rows,learner):
    # Undo the adapter's global scale, then choose the training scale locally.
    own=target[train & rows]
    d=np.max(abs(own),axis=0,initial=0.)
    d[d==0]=1.
    predictions,diag=fold(data,time,target/d,train,rows,learner)
    return [x*d for x in predictions],diag

def copies(k):
    def attempt(node,data,rows,fit,phi,weight,kappa,prefix=None,**kw):
        # Use the actual fold-specific predictions in the stage adapter.
        if prefix is not None and k>1:
            orig=prefix
            def prefix(targeted,unused):
                d=np.sqrt(np.average(phi**2,weights=data.weights[rows]*weight,axis=0))
                z=phi/d if transform(phi,data.weights[rows]*weight) is not None else phi
                slots=bl._slot_values(node,fit)
                return orig(targeted,np.stack([bl._targets(node,z,weight,[v.fold_first[j] for v in slots]) for j in range(k)]))
        return mapped(node,data,rows,fit,phi,weight,kappa,prefix,**kw)
    bl._read_node=attempt
    law=b.laws.law_q()
    law=replace(law,features={3:law.features[3]})
    for m,s in [(0,1),cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12)]:
        def coding(*a):
            x=phi0(*a)
            x[:,1]=m+s*x[:,1]
            return x
        bl._phi=coding
        pre._fold_regressions=fold if (m,s)==(0,1) else local
        result=b.fit(law,copies=k)
        T=np.array([[1,m],[0,s]])
        ic=b.curves(result,3)@T.T
        if (m,s)==(0,1): ref=ic
        print(k,m,s,max(abs(T@b.reported(result,3)-b.truth(law,3))),np.max(abs(ic-ref)),flush=True)
if __name__=='__main__':
    start=process_time()
    enable()
    copies(1)
    copies(2)
    print('CPU',process_time()-start)
