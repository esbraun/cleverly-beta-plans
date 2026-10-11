"""Assemble study_harness.R and splice the shared block into the three in-place runners.

Re-runnable: each runner's old block (between the markers) is replaced.
"""

from pathlib import Path

PLANS = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans")
REPO = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rrunner")
CANON = REPO / "tests" / "canonical"
BEGIN = "# ---- RM39 shared resilience functions: begin ----"
END = "# ---- RM39 shared resilience functions: end ----"


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def write(path: Path, text: str) -> None:
    path.write_bytes(text.encode("utf-8"))


block = read(PLANS / "_rm39a1_shared_block.R")
assert block.startswith(BEGIN) and block.rstrip("\n").endswith(END)
block = block.rstrip("\n") + "\n"

harness = read(PLANS / "_rm39a1_harness_head.R") + block + read(PLANS / "_rm39a1_harness_tail.R")
write(CANON / "study_harness.R", harness)


def splice(path: Path, anchor: str, tail_old: str, tail_new: str) -> None:
    text = read(path)
    if BEGIN in text:
        start = text.index(BEGIN)
        stop = text.index(END) + len(END) + 1
        text = text[:start] + block + text[stop:]
    else:
        assert anchor in text, (path, anchor)
        text = text.replace(anchor, anchor + "\n" + block, 1)
    if tail_old in text:
        text = text.replace(tail_old, tail_new, 1)
    else:
        assert tail_new in text, (path, "tail")
    write(path, text)


RUN = """# RM39: the shared functions above fit each group in a forked child, checkpoint it, retry a
# killed group once and resume a rerun from the checkpoints.  Every error is still fatal.
ids <- sprintf("g%09d", seq_along(groups))
seeds <- study_seeds(study_env("CLEVERLY_R_SEEDS"))
study_calibrate(groups, ids, {fit}, seeds, study_declared_groups())
dir <- study_checkpoint_dir()
study_startup(dir, study_env("CLEVERLY_R_META"), ids)
plan <- study_plan(study_granted(1L))
fit_id <- function(id) study_fit_group(id, groups[[match(id, ids)]], {fit}, dir, seeds)
study_retry(ids, fit_id, dir, plan$workers, study_chunk(length(ids), plan$workers))
results <- study_assemble(dir, ids)
"""

splice(
    CANON / "ctmle3_oat" / "run_ctmle3_oat.R",
    "options(digits = 17)\n",
    """requested <- suppressWarnings(as.integer(Sys.getenv("CLEVERLY_R_CORES", "1")))
cores <- if (is.na(requested) || requested < 1L) 1L else requested
results <- parallel::mclapply(groups, fit_group, mc.cores = cores, mc.preschedule = FALSE)
""",
    RUN.replace("{fit}", "fit_group"),
)

splice(
    CANON / "ctmle_selector" / "run_ctmle.R",
    "options(digits = 17)\n",
    """requested <- suppressWarnings(as.integer(Sys.getenv("CLEVERLY_R_CORES", "1")))
cores <- if (is.na(requested) || requested < 1L) 1L else requested
results <- parallel::mclapply(groups, fit_group, mc.cores = cores, mc.preschedule = FALSE)
# `mclapply` returns a `try-error` for a worker that failed rather than propagating it, so
# above one core a failed replication reaches `rbind` as a value.  The row count alone does
# not catch that; without this the study can publish a mangled frame instead of stopping.
""",
    RUN.replace("{fit}", "fit_group")
    + """# A failed replication stops the run before it leaves a checkpoint.  This check stays as a
# second line: a value that is a `try-error` must never reach `rbind`.
""",
)

splice(
    CANON / "drtmle" / "run_drtmle.R",
    "options(digits = 17)\n",
    """requested <- suppressWarnings(as.integer(Sys.getenv("CLEVERLY_R_CORES", "1")))
cores <- if (is.na(requested) || requested < 1L) 1L else requested
results <- if (.Platform$OS.type == "unix" && cores > 1L) {
  # Keep one fork per core.  Each child processes its assigned replicate stream, avoiding
  # thousands of expensive forks of the multi-gigabyte shared input frame.
  parallel::mclapply(groups, fit_one, mc.cores = cores, mc.preschedule = TRUE)
} else {
  lapply(groups, fit_one)
}
""",
    RUN.replace("{fit}", "fit_one").replace(
        "# killed group once and resume a rerun from the checkpoints.  Every error is still fatal.\n",
        "# killed group once and resume a rerun from the checkpoints.  Every error is still fatal.\n"
        "# A fork of the multi-gigabyte input frame is costly, so with several workers each chunk of\n"
        "# groups (`study_chunk`) shares one fork rather than taking one fork per group.\n",
    ),
)
print("ok")
