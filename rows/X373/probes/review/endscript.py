"""A script that starts a TMLE on a plain thread and ends without joining it. Python waits for the thread, so the fit must finish.
argv: label, then `before` (the fit starts after the main thread ended) or `during` (the main thread ends inside the fit)."""
import sys,threading,time,warnings,os
from pathlib import Path
import tests.unit.test_threads_per_fit as t
import torch; torch.set_num_threads(4)
inside=threading.Event()
def note(*_):
    inside.set(); threading.main_thread().join(); time.sleep(.01)
t._Logged._note=note
def work():
    if sys.argv[2]=="before": threading.main_thread().join(); time.sleep(.2)
    est=t._tmle(Path(os.devnull),threads_per_fit=1,n_jobs=1); est.n_folds=5
    try: print(sys.argv[1],sys.argv[2],"estimate",round(est.fit(t._frame(),outcome="Y",treatment="A",covariates=["W1","W2"]).single().estimates["ate"].psi,5))
    except BaseException as e: print(sys.argv[1],sys.argv[2],type(e).__name__,e)
    print("  torch count after",torch.get_num_threads(),flush=True)
threading.Thread(target=work).start()
if sys.argv[2]=="during": inside.wait()
