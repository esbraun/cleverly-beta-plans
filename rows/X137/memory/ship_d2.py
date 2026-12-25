"""ship_d2.py REC CODE: put the D2 records in CODE and print the fit; the constants are pasted from its output."""
import ast, json, re, subprocess, sys
from pathlib import Path
rec, code = Path(sys.argv[1]), Path(sys.argv[2]); D = code / "tests/diagnostics/x137_baseline_memory"
rows = [json.loads(p.read_text()) for p in sorted(rec.rglob("*.json"))]
(D / "records.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
out = subprocess.run([sys.executable, "-m", "tests.diagnostics.x137_baseline_memory.fit", str(D / "records.jsonl")], cwd=code, capture_output=True, text=True, check=True).stdout
C = json.loads(re.search(r"CONSTANTS = (\{.*?\n\})\n", out, re.S).group(1)); R = ast.literal_eval(re.search(r"^RANGE = (.*)$", out, re.M).group(1))
p = code / "src/cleverly/longitudinal/_baseline_memory.py"; t = p.read_text()
def put(name, text, until):
    global t
    i = t.index(name); j = t.index(until, i); t = t[:i] + text + t[j:]
put("CONSTANTS: dict[", f"CONSTANTS: dict[str, dict[str, dict[str, float]]] = {C!r}\n\n", "#: The counts of the fit cells")
put("BASELINE_RANGE: dict[", f"BASELINE_RANGE: dict[str, dict[str, tuple[int, int]]] = {R!r}\n\n", "#: The share of a replicate's largest phase that a bootstrap")
for ours, theirs in (("BOOTSTRAP_SHARE", "BOOTSTRAP_SHARE"), ("WORKER_SHARE", "WORKER_SHARE"), ("BASELINE_FACTOR", "FACTOR")):
    t = re.sub(rf"^{ours} = .*$", f"{ours} = {re.search(rf'^{theirs} = (.*)$', out, re.M).group(1)}", t, count=1, flags=re.M)
p.write_text(t); print(len(rows), "records"); print(out)
