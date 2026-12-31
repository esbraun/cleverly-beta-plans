from tests.unit.test_drtmle_flexible import estimator,data
from cleverly.validation._fit_record import point_settings
from cleverly.validation import correction_check
from cleverly.sensitivity import truncation_curve
from cleverly import _support as S
import warnings,html
warnings.simplefilter("ignore")
for kn in (True,False):
 for cf in (True,False):
    s=estimator(cross_fit=cf,reduced_crossfit='pooled',repeats=2 if cf else 1,n_folds=5,simultaneous=not cf)
    d=data(kn)
    r=s.fit(d).single()
    raw=r.extra['drtmle']
    notice=raw.describe()
    print(kn,cf,notice)
    print('fit record',point_settings(r))
    print('text,html',notice in " ".join(str(r.summary()).split()),notice in html.unescape(r._repr_html_()))
    print('reduced text,html',notice in " ".join(str(raw.summary()).split()),notice in html.unescape(raw._repr_html_()))
    print('support',r.estimates['ate'].support)
    print('warnings',[(w.message,w.count) for w in r.fit_warnings if 'Flexible' in w.message])
    print('sweep rows',len(truncation_curve(r,bounds=[(.005,.995),(.01,.99)])))
    print('correction rows',len(correction_check(r,tolerance=.0001).rows),flush=True)
