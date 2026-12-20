"""Shared downstream checks. Record refusals separately, never treat them as failures per se."""
import tempfile
import warnings
from pathlib import Path
import cleverly as cl
from cleverly import plotting
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def look(key, call):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            obj = call()
            text = str(obj)
            print(key, type(obj).__name__, text[:950], flush=True)
            return obj
        except Exception as exc:
            print(key, type(exc).__name__, str(exc)[:450], flush=True)
        finally:
            if ws:
                print('warnings', len(ws), sorted({str(w.message)[:250] for w in ws})[:5])


def inspect_result(r, plot='forest', refits=True):
    if r is None:
        return
    look('summary', r.summary)
    look('table', lambda: r.to_frame())
    look('support', lambda: r.diagnostics.support())
    look('assess', lambda: r.assess().summary())
    look('sensitivity', lambda: r.sensitivity.evalue().summary())
    if refits:
        look('refute', lambda: r.diagnostics.refute(random_state=19, n_replicates=3).summary())
    try:
        look('plot', lambda: plotting.notes(getattr(plotting, plot)(r)))
    finally:
        plt.close('all')
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as td:
        p = Path(td) / 'fit.joblib'
        def compare():
            r.save(p)
            restored = cl.load(p)
            print('restored type', type(restored).__name__)
            return (str(r.summary()) == str(restored.summary()),
                    str(r.to_frame()) == str(restored.to_frame()))
        look('save/load expected (True,True)', compare)
