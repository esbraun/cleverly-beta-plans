"""Run each X41 mutation once against the baseline witnesses and record the red tests."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path("/home/claude/cleverly-tmle")
B = "src/cleverly/longitudinal/baselines.py"
S = "src/cleverly/longitudinal/sequential.py"
V = "src/cleverly/data/validate.py"
M = {
 "M1 drop the censoring factor from lambda": (S, "            if data.censoring_names:\n                running = running * censoring\n", ""),
 "M2 Hajek denominator without the ratio": (B, "    mass, mass_curve = means(weighted, horizon)", "    mass, mass_curve = means(weights * (clever > 0.0), horizon)"),
 "M3 carry a fluctuated prediction in g-computation": (B, "                targeted=node.initial,\n                clever=clever,", "                targeted=np.clip(node.initial + 1e-3 * clever, 0.0, 1.0),\n                clever=clever,"),
 "M4 policy average with uniform weights": (S, "    return np.asarray(np.sum(policy * by_arm, axis=1), dtype=float)", "    return np.asarray(np.mean(by_arm, axis=1), dtype=float)"),
 "M5 drop (1 - Y_t)": (S, "        return np.asarray(failed + (1.0 - data.event_by(time)) * carried)", "        return np.asarray(failed + carried)"),
 "M6 drop the b term": (B, "            curve = curve + factor.projected @ slope\n", "            curve = curve + 0.0 * (factor.projected @ slope)\n"),
 "M7 drop the N_t link of the chain": (B, "        chain = link.T @ projection\n", "        chain = 0.0 * (link.T @ projection)\n"),
 "M8 arm-2 column off by one": (V, "    block = np.column_stack([(c == float(level)).astype(float) for level in range(1, n_levels)])", "    block = np.column_stack([(c == float(min(level, 1))).astype(float) for level in range(1, n_levels)])"),
 "M9 drop the event-free factor of R_t in HT survival": (B, "            term, term_curve = means(weights * clever[time] * terms[time], time)", "            carried = clever[time - 1] * terms[time - 1] if time > 1 else 0.0\n            term, term_curve = means(weights * (clever[time] + carried) * terms[time], time)"),
 "M10 flip the sign of b": (B, "            slope = -(moving[:, None] * factor.log_derivative).sum(axis=0) / self.n", "            slope = (moving[:, None] * factor.log_derivative).sum(axis=0) / self.n"),
}
only = sys.argv[1:]
out = {}
for name, (path, old, new) in M.items():
    if only and name.split()[0] not in only: continue
    f = ROOT / path
    text = f.read_text()
    assert text.count(old) == 1, name
    f.write_text(text.replace(old, new))
    try:
        r = subprocess.run([str(ROOT/".venv/bin/pytest"), "-q", "-n", "4", "-p", "no:cacheprovider",
                            "tests/unit/test_sequential_baselines.py"], cwd=ROOT, capture_output=True, text=True, timeout=1500)
    finally:
        f.write_text(text)
    failed = sorted({l.split(" ")[1].split("::")[1].split("[")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")})
    summary = r.stdout.strip().splitlines()[-1]
    out[name] = {"red": failed, "summary": summary}
    print(name, "->", summary, failed, flush=True)
Path("/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/mutations.json").write_text(json.dumps(out, indent=1))
