"""One cell in a fresh process: ``child.py traced N OUT CELL.json`` or ``child.py rss OUT CASE N JOBS``.

``traced`` runs ``grid.py N OUT @CELL.json`` (tracemalloc peak, with its warm-up fit); ``rss`` runs
``rss_gap.py``'s child mode (resident rise).  Both import the patched builder of ``cases_ext.py``
first.  Copied from plans ``rows/X106/D/evidence/2026-11-28-allowance/child.py`` with the scripts in
this directory.
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cases_ext  # noqa: E402,F401

mode, rest = sys.argv[1], sys.argv[2:]
script = os.path.join(HERE, "grid.py" if mode == "traced" else "rss_gap.py")
sys.argv = [script] + rest
runpy.run_path(script, run_name="__main__")
