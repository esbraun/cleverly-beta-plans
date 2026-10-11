"""Copy the RM40 probes into reviews/rm40/ with a provenance header (LF, no machine paths)."""

from pathlib import Path

SRC = Path(__file__).resolve().parent
DST = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/reviews/rm40")
DST.mkdir(parents=True, exist_ok=True)


def read(name: str) -> str:
    return (SRC / name).read_text(encoding="utf-8").replace("\r\n", "\n")


def write(name: str, text: str) -> None:
    with open(DST / name, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


DRDR_HEADER = '''# A probe, not a registered study. `cleverly` at 572501b8.
#
# The investigation of 2026-10-08 ran this script against `cleverly` at commit 572501b8. It is
# committed so that the numbers RM40 cites from `drdr_summary.log` have a command and seeds.
# Edits from the copy that ran: this comment block, and the script names in the usage text.
#
# | item | value |
# | --- | --- |
# | limits | `python reviews/rm40/drdr_sim.py limits` (2e6 draws, seed 12345). It writes `_drdr_limits.npz` beside the script. That file is not committed; this command regenerates it |
# | runs | `python reviews/rm40/drdr_sim.py run <setting> <n> <R> <out.csv> --procs 4 [--start <first rep>]`, with the settings, n and R of each row of `drdr_summary.log` |
# | seeds | replicate `rep` of setting `s` at size `n` uses `1_000_003 * (index(s) + 1) + 7919 * n + rep`, with `index` the position in `SETTINGS` |
# | top-up runs | `qwrong_gglm` n = 16,000: 400 reps, then 600 with `--start 400`. `qwrong_gslow` n = 16,000: 300, then 300 with `--start 300`. `qwrong_gknown` n = 4,000: 400, then 600 with `--start 400` |
# | analysis | `python reviews/rm40/drdr_analyze.py`, which reads `_drdr_runs/*.csv` beside it. The raw CSVs are not committed |
# | threads | one BLAS thread per process (`OMP_NUM_THREADS=1`) |
#
'''

LRA_HEADER = '''# A probe, not a registered study. `cleverly` at 572501b8.
#
# The linear-remainder audit of 2026-10-08 ran this script against `cleverly` at commit
# 572501b8. It is committed so that the numbers RM40 cites from `lra_summary.log` have a
# command and seeds. Edits from the copy that ran: this comment block, the script names in the
# usage text, and the removal of an assertion on the name of the audit's temporary worktree.
#
# | item | value |
# | --- | --- |
# | outcome limit | `q_limit`: 2e6 draws, seed 4242 (logged `Qbar_lim: [0.0267, 0.2936, -0.6687]`) |
# | runs | `python reviews/rm40/lra_mar_sim.py run <setting> <n> <R> <out.csv>`, one process, one thread: `pislow` at (n, R) = (1,000, 300), (4,000, 200) and (16,000, 60); `piglm` and `piknown` at (4,000, 150) |
# | seeds | replicate `rep` of setting `s` at size `n` uses `7_000_003 * (index(s) + 1) + 7919 * n + rep`, with `SETTINGS = ("pislow", "piglm", "piknown")` |
# | constant | `KAPPA = 2`, the logit offset `2 n^(-1/3) W2` of `pislow` |
# | analysis | `python reviews/rm40/lra_analyze.py`, which reads `_lra_runs/*.csv` beside it. The raw CSVs are not committed |
#
'''

# drdr_sim.py
sim = read("_drdr_sim.py")
sim = sim.replace("    python _drdr_sim.py time\n    python _drdr_sim.py run", "    python reviews/rm40/drdr_sim.py limits\n    python reviews/rm40/drdr_sim.py time\n    python reviews/rm40/drdr_sim.py run")
assert "_drdr_sim.py" not in sim.split('"""', 2)[1] or "reviews/rm40" in sim
write("drdr_sim.py", DRDR_HEADER + sim)

ana = read("_drdr_analyze.py")
write("drdr_analyze.py", DRDR_HEADER + ana)

log = read("_drdr_summary.log")
write("drdr_summary.log", DRDR_HEADER + "# The output of drdr_analyze.py follows.\n#\n" + log)

# lra
lsim = read("_lra_mar_sim.py")
old_assert = '    assert "lra_audit" in here, here\n'
assert old_assert in lsim
lsim = lsim.replace(old_assert, "")
lsim = lsim.replace("Usage: python _lra_mar_sim.py time | run", "Usage: python reviews/rm40/lra_mar_sim.py time | run")
write("lra_mar_sim.py", LRA_HEADER + lsim)

lana = read("_lra_analyze.py")
write("lra_analyze.py", LRA_HEADER + lana)

llog = read("_lra_runs/summary.log")
write("lra_summary.log", LRA_HEADER + "# The output of lra_analyze.py follows.\n#\n" + llog)

for path in sorted(DST.iterdir()):
    text = path.read_bytes()
    assert b"\r\n" not in text, path
    for needle in (b"C:/Users", b"C:\\Users", b"erics", b"AppData"):
        assert needle not in text, (path, needle)
    print(path.name, len(text))
