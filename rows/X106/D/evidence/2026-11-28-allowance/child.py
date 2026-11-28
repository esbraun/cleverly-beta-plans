"""One cell in a fresh process: ``child.py traced N OUT CELL.json`` or ``child.py rss OUT CASE N JOBS``.

``traced`` runs ``../2026-11-25-j2d-recal/grid.py N OUT @CELL.json`` (tracemalloc peak, with its
warm-up fit); ``rss`` runs ``../2026-11-26-guard-main/rss_gap.py``'s child mode (resident rise).
Both import the patched builder of ``cases_ext.py`` first.  With ``ALLOWANCE_UNPIN=1`` the
learners' own native thread limit is lifted too (``set_thread_limit(None)``), not only the
environment's.
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cases_ext  # noqa: E402,F401

if os.environ.get("ALLOWANCE_UNPIN") == "1":
    from cleverly.learners._threads import set_thread_limit

    set_thread_limit(None)

mode, rest = sys.argv[1], sys.argv[2:]
if mode == "traced":
    script = os.path.join(HERE, "..", "2026-11-25-j2d-recal", "grid.py")
else:
    script = os.path.join(HERE, "..", "2026-11-26-guard-main", "rss_gap.py")
sys.argv = [script] + rest
runpy.run_path(script, run_name="__main__")
