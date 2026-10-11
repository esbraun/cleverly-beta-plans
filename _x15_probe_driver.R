# Run every group of the subset in its own Rscript, one at a time, and record exit status.
subset <- "/probe/_x15_probe_subset.csv.gz"
truth <- "/probe/_x15_run2b_cache/truth.csv"
keys <- unique(read.csv(gzfile(subset), stringsAsFactors = FALSE)[c("scenario", "replicate")])
cat(sprintf("probing %d groups\n", nrow(keys)))
for (row in seq_len(nrow(keys))) {
  scenario <- keys$scenario[[row]]
  replicate <- keys$replicate[[row]]
  out <- suppressWarnings(system2(
    "Rscript",
    c("/probe/_x15_probe_one.R", subset, truth, scenario, replicate),
    stdout = TRUE, stderr = TRUE
  ))
  code <- attr(out, "status")
  code <- if (is.null(code)) 0L else code
  line <- grep("^RESULT", out, value = TRUE)
  if (code != 0L || length(line) == 0L) {
    cat(sprintf("CRASH %s %s status=%d\n", scenario, replicate, code))
    cat(paste0("  | ", utils::tail(out, 30)), sep = "\n")
  } else {
    cat(sprintf("ok %s %s %s\n", scenario, replicate, line))
  }
  flush(stdout())
}
cat("done\n")
