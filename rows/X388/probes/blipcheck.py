from routes import *
correct=bl._corrected
def mapped(node,data,rows,fit,phi,weight,kappa,prefix=None,**kw):
    w=data.weights[rows]*weight
    r=transform(phi,w)
    if r is None: return read(node,data,rows,fit,phi,weight,kappa,prefix,**kw)
    z=normalized(phi,r)
    saved=[]
    if prefix is not None:
        # Positive rescaling before stage B, no mixing of regressions.
        d=np.sqrt(np.average(phi**2,weights=w,axis=0))
        values=bl._slot_values(node,fit)
        stage=prefix(bl._targets(node,phi/d,weight,[v.raw for v in values]),
            bl._targets(node,phi/d,weight,[v.untargeted for v in values])[None])
        p=node.p
        g=bl._unvech(stage.means[None,p:],p)[0]
        gate(g,node.features)
        u=np.diag(d)@np.linalg.inv(r)
        def tr(x):
            return np.hstack([x[:,:p]@u,bl._vech(u.T@bl._unvech(x[:,p:],p)@u)])
        prefix=lambda *_:replace(stage,means=tr(stage.means[None])[0],curve=tr(stage.curve))
    def capture(*a,**kwargs):
        saved.append((a,kwargs))
        return ()
    bl._corrected=capture
    try: a=read(node,data,rows,fit,z,weight,kappa,prefix,**kw)
    finally: bl._corrected=correct
    beta=np.linalg.solve(r,a.beta)
    gram=r.T@a.gram@r
    args,opt=saved[0]
    if 'before' in opt: opt['before']=opt['before']@r
    rec=correct(*args[:4],phi,*args[5:7],list(beta.T),gram,**opt)
    return replace(a,beta=beta,alpha=np.linalg.solve(r,a.alpha),corrected=rec,
        curve=np.linalg.solve(r,a.curve.T).T,gram=gram)
if __name__=='__main__':
    warnings.simplefilter('ignore')
    enable()
    bl._read_node=mapped
    stress()
