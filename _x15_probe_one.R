# Fit one (scenario, replicate) group with the runner's own fit_one, then print peak RSS.
# Usage: Rscript _x15_probe_one.R SUBSET.csv.gz TRUTH.csv SCENARIO REPLICATE
argv <- commandArgs(trailingOnly = TRUE)
code <- readLines("/fixture/known_mechanism_drtmle/run_study.R")
at_args <- grep("^args <- study_arguments", code)
at_groups <- grep("^groups <- split", code)
eval(parse(text = code[seq_len(at_args - 1L)]))
args <- list(samples = argv[[1]], truths = argv[[2]], output = "/dev/null")
eval(parse(text = code[(at_args + 1L):(at_groups - 1L)]))
frame <- samples[samples$scenario == argv[[3]] & samples$replicate == as.numeric(argv[[4]]), ]
rm(samples)
invisible(gc())
started <- proc.time()[["elapsed"]]
result <- tryCatch(fit_one(frame), error = function(e) paste("ERROR:", conditionMessage(e)))
elapsed <- proc.time()[["elapsed"]] - started
status <- grep("^VmHWM", readLines("/proc/self/status"), value = TRUE)
cat(sprintf(
  "RESULT rows=%s n=%d seconds=%.2f %s\n",
  if (is.data.frame(result)) nrow(result) else result,
  nrow(frame), elapsed, gsub("[[:space:]]+", " ", status)
))
