"""Apply each J2f mutation, run its tests, expect a failure (named), restore."""
import subprocess, sys, os, pathlib
ROOT = pathlib.Path("/tmp/claude-0/wt_a2a4")
D = ROOT / "src/cleverly/longitudinal/data.py"
T = "tests/unit/test_longitudinal_fit_cache.py"
MARKOV = "tests/unit/test_option_markov_order_witness.py"
MUT = [
 ("design_key_without_include_current", "(time, include_current),\n                lambda: self._history_design", "(time,),\n                lambda: self._history_design", [T]),
 ("held_key_without_panel", '"clean_blocks",\n            (self,),', '"clean_blocks",\n            (),', [T]),
 ("window_key_without_time", 'cached("window", (self,), time,', 'cached("window", (self,), None,', [T, MARKOV]),
 ("a4_widened_to_every_float", "if types and types <= _EXACT_FLOATS:", "if types and all(issubclass(k, (float, np.floating)) for k in types):", [T]),
 ("a4_always_per_cell", "        finite = _present_objects(values)\n", "        finite = np.asarray([_categorical_value_is_present(v) for v in values], dtype=bool)\n", [T]),
]
env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), OMP_NUM_THREADS="1")
for name, old, new, tests in MUT:
    src = D.read_text(); assert src.count(old) == 1, (name, src.count(old))
    D.write_text(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-n", "4", "-p", "no:cacheprovider", *tests], cwd=ROOT, env=env, capture_output=True, text=True, timeout=1800)
        lines = r.stdout.strip().splitlines() or ["?"]
        failed = "; ".join(l.split(" - ")[0].removeprefix("FAILED ") for l in lines if l.startswith("FAILED"))
        print(f"{name}: {'FAILS (caught)' if r.returncode else 'PASSES (NOT caught)'} | {lines[-1]} | {failed}", flush=True)
    finally:
        D.write_text(src)
