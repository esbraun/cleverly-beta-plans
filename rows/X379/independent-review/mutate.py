import subprocess,sys,os,shutil,re
from concurrent.futures import ThreadPoolExecutor
R='/home/user/cleverly-tmle'
P='src/cleverly/learners/parametric.py';S='src/cleverly/estimators/_oat_stack.py'
M=[('control',P,'',''),
('parity',P,'(mixed % 2) != flips','(mixed % 2) == flips'),
('degree strict',P,'pure.size and roots <= degree','pure.size and roots < degree'),
('mixed roots dropped',P,'knots.size - pure.size + np.count','np.count'),
('zero weight knots kept',P,'_admit(z[positive, 1], y[positive],','_admit(z[:, 1], y,'),
('predict by coef_',P,'np.asarray(retry[2])','np.zeros(len(retry[2]))+self.coef_ @ np.eye(len(retry[2]))'),
('no flat guard',P,'s <= 16 * rho or noise','noise'),
('no slope guard',P,'s <= 16 * rho or noise > 1e-8','s <= 16 * rho'),
('no correction check',P,'if not np.max(abs(correction)) <= 1e-8:','if False:'),
('unweighted retry',P,'_LABEL)\n    except DataError as exc','_LABEL)\n    except DataError as exc'),
('retry weights lost',P,'logistic_newton(basis, y, t, label','logistic_newton(basis, y, np.ones_like(t), label'),
('recentre at predict',P,'basis = _centered_basis(raw, retry)','basis = _centered_basis(raw, (raw[:,1].mean(), raw[:,1].std(), retry[2]))'),
('1/s lost',P,'* basis[:, :-1] / s','* basis[:, :-1]'),
('clip mask lost',P,'slopes * derivative[:, 1, None]','slopes'),
('first fold record for all',S,'record := self.retry[j][k]','record := self.retry[j][0]'),
('stack keeps raw gamma',S,'gammas[j][k] = np.asarray(entry[2], dtype=float)','pass'),
('retry after validation swallowed',P,'except (DataError, np.linalg.LinAlgError):\n            pass','except np.linalg.LinAlgError:\n            pass'),
]
M=[m for m in M if m[0] in ('control','mixed roots dropped')]
def one(m):
    n,f,a,b=m; d='/tmp/r/mut_'+re.sub(r'\W','_',n); shutil.rmtree(d,ignore_errors=True); pass
    shutil.copytree('/tmp/r/base',d); t=open(d+'/'+f).read(); assert t.count(a)>=1,n
    open(d+'/'+f,'w').write(t.replace(a,b,1) if a else t)
    r=subprocess.run(['/tmp/v/bin/python','-c',f"import sys;sys.path[:0]=['{d}/src','{d}'];import cleverly;assert '{d}' in cleverly.__file__;import pytest;sys.exit(pytest.main(['-q','--no-header','-x','-p','no:cacheprovider','-k','polynomial','--rootdir','{d}','{d}/tests/unit/test_parametric_learners.py','{d}/tests/unit/test_oat_crossfit_stack.py','{d}/tests/unit/test_oat_repeated_stack.py']))"],capture_output=True,text=True,cwd=d,env=os.environ|{'OPENBLAS_NUM_THREADS':'1'})
    x=[l for l in r.stdout.splitlines() if l.startswith('FAILED')]; shutil.rmtree(d)
    return n,r.returncode,(x[0][:150] if x else (r.stdout.splitlines() or [r.stderr[-200:]])[-1])
with ThreadPoolExecutor(4) as e:
    for r in e.map(one,M): print(*r,flush=True)
