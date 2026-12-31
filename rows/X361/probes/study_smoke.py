"""Paired smoke on one seeded draw in each distinct primary reduction family and spline."""
from pathlib import Path
from contextlib import redirect_stdout
from tests.studies import canonical_known_mechanism_drtmle as K, drtmle_one_wrong as L
from tests.studies import drtmle_foldwise as F, drtmle_foldwise_properties as P
from attack import compare, fitcase
from rule import install, flexible, declare
import time,warnings

def smoke():
    warnings.simplefilter('ignore')
    seed=361136
    f=K.law.sample(2000,seed)
    l=L.draw_law_l(4000,seed)
    g=P.GROUPS['spline_qr']
    x,y=P._draw((('spline_qr',0,0),))
    runs={'known-treatment-mechanism-drtmle':lambda:K.fit_cleverly(f,('Q','g')),
          'drtmle-one-wrong':lambda:L.fit(l,'q_wrong_g_known'),
          'drtmle-foldwise spline_qr':lambda:F.fit_cleverly(x,g.scenario,g.fits[0][3]),
          'tree fallback':lambda:fitcase('qr')}
    baseline={}
    for mode in ['main','rule']:
        if mode=='rule': install()
        for key,job in runs.items():
            t=time.process_time()
            r=job()
            c=time.process_time()-t
            e=r.estimates['ate']
            print(mode,key,len(r.data.outcome),round(c,4),e.psi,e.ci,e.support.label,e.support.row,
                  flexible(r.estimator,r.data),flush=True)
            if mode=='main': baseline[key]=r
            elif key!='tree fallback': compare(r,baseline[key])
    print('numeric comparisons passed')
if __name__=='__main__':
    with Path(__file__).with_name('smoke.txt').open('w',newline='\n') as h,redirect_stdout(h): smoke()
