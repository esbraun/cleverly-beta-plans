"""Force the two quadrature readers onto retries and poison expanded coefficients."""
import inspect
import numpy as np
from scipy.special import expit
from amend import retry as r, kernel
from tests.studies import oat_parametric_quadrature as two, oat_multi_arm_quadrature as three

kernel()
def basis(f,q):
    m,s,b=f.diagnostics_.retry
    return r.basis(f.design_matrix(q)[:,1],m,s,len(b)-1)

def derivative(f,q):
    m,s,b=f.diagnostics_.retry
    return np.column_stack((np.zeros(len(q)),
        basis(f,q)[:,:-1]*np.arange(1,len(b))/s*f.derivative(q)[:,1,None]))

def exercise(module,args,kwargs):
    ref=module.population_fit(*args,**kwargs)
    source=inspect.getsource(module.population_fit)
    source=source.replace('gammas.append(mechanism.coef_)','gammas.append(mechanism.diagnostics_.retry[2])')
    for name in ('mechanism_template','template'):
        source=source.replace('basis='+name+'.design_matrix','basis=lambda q,f=mechanism: basis(f,q)')
        source=source.replace('basis_derivative='+name+'.derivative','basis_derivative=lambda q,f=mechanism: derivative(f,q)')
    ns=vars(module).copy()|dict(basis=basis,derivative=derivative)
    exec(source,ns)
    solver=r.p.logistic_newton
    def force(*args,**kw):
        if kw['label']=='ParametricMechanism':
            raise r.p.DataError('injected')
        return solver(*args,**kw)
    def fitted(self,*args,**kw):
        f=r.fit(self,*args,**kw)
        f.coef_[:]=np.nan
        return f
    try:
        r.M.fit,r.M.predict,r.p.logistic_newton=fitted,r.pred,force
        alt=ns['population_fit'](*args,**kwargs)
    finally:
        r.M.fit,r.M.predict,r.p.logistic_newton=r.base,r.predict,solver
    for j,arm in enumerate(alt.problem.arms):
        q=expit(arm.features@alt.theta[alt.problem.slices['beta']])
        p=expit(arm.basis(q)@alt.theta[alt.problem.slices['gamma[%d]'%j]])
        assert max(abs(p-r.pred(arm.basis.__defaults__[0],q)))<1e-10
    for fn in [module.arm_curves,module.shipped_curves]+([two.kappa,two.closed_form_curves] if module==two else []):
        error=np.max(abs(fn(ref)-fn(alt)))
        print(len(alt.problem.arms),fn.__name__,error)
        assert error<1e-8

exercise(two,(two.BINARY_ACTIVE,),dict(nodes=8))
exercise(three,(three.THREE_ARM_ACTIVE,*three.hermite_nodes(8)),{})
