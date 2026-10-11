
study_cores <- function(groups) {
  # Capped by memory as well as by cores.  `mclapply` forks, and a forked worker that the
  # kernel kills does not raise: it returns a non-data-frame that `rbind` drops without a
  # word, which is how a run once lost 86 of 3,200 replications while reporting success.
  # `study_collect` refuses that outcome, and the retry loop refits the group; this cap and
  # the measured worker plan are what stop it happening.  In calibration mode the plan is not
  # read: `mclapply` evaluates its core count before its function, so this runs first.
  if (study_calibrating()) return(1L)
  cores <- study_granted(max(1L, parallel::detectCores()))
  memory_kb <- as.numeric(
    sub("[^0-9]*([0-9]+).*", "\\1", grep("MemTotal", readLines("/proc/meminfo"), value = TRUE))
  )
  footprint_kb <- as.numeric(utils::object.size(groups)) / 1024
  affordable <- max(1L, as.integer(floor(memory_kb * 0.5 / max(footprint_kb * 0.5, 1))))
  if (affordable < cores) {
    cat(sprintf("capping %d cores to %d for memory\n", cores, affordable))
    cores <- affordable
  }
  cores <- study_plan(cores)$workers
  study_state$workers <- cores
  cat(sprintf("fitting %d samples on %d cores\n", length(groups), cores))
  cores
}

study_fitter <- function(groups, fit_one, progress_every = 10L) {
  # Returns the function `mclapply` is handed.  Each call fits one group in a forked child and
  # checkpoints its result.  `study_collect` then retries what a kill lost and assembles the
  # table from the checkpoints, so what `mclapply` hands back is only a progress signal.
  ids <- sprintf("g%09d", seq_along(groups))
  seeds <- study_seeds(study_env("CLEVERLY_R_SEEDS"))
  study_calibrate(groups, ids, fit_one, seeds, study_declared_groups())
  dir <- study_checkpoint_dir()
  study_startup(dir, study_env("CLEVERLY_R_META"), ids)
  expected <- length(groups)
  study_state$ids <- ids
  study_state$dir <- dir
  study_state$stream <- FALSE
  study_state$fit <- function(id) {
    study_fit_group(id, groups[[match(id, ids)]], fit_one, dir, seeds)
  }
  function(index) {
    result <- study_fit_group(ids[[index]], groups[[index]], fit_one, dir, seeds)
    if (index %% progress_every == 0) {
      cat(sprintf("completed %d/%d samples\n", index, expected))
    }
    result
  }
}

study_refuse_failures <- function(results) {
  # Applied by `study_collect` to the assembled table.  An error stops the run before it
  # leaves a checkpoint, so this refusal is a second line, kept for a value that carries the
  # class without having raised.
  failed <- vapply(results, inherits, logical(1), what = "study_error")
  if (!any(failed)) {
    return(invisible(NULL))
  }
  messages <- vapply(
    results[failed],
    function(error) {
      if (is.null(error$index) || is.na(error$index)) {
        sprintf("%s: %s", error$label, error$message)
      } else {
        sprintf("%s (group %s): %s", error$label, error$index, error$message)
      }
    },
    character(1)
  )
  stop(paste(messages, collapse = "\n"))
}

study_stream <- function(sample_path, fit_one, expected, chunk_lines = 64000L) {
  # For a study whose sample archive does not fit in memory beside its fits.  Reads the archive
  # in replicate-aligned chunks and fits each chunk across the planned workers, so only one
  # chunk is ever resident.  The last replication in a chunk is carried forward rather than
  # fitted, because a panel split across two reads is not a panel.
  #
  # A kill is retried inside its chunk, while the chunk is still in memory, and the halved
  # worker count carries into the next chunk.  Results stay in checkpoints, not in memory, and
  # `study_collect` assembles them.  Calibration fits the first chunk only and quits.
  calibrating <- study_calibrating()
  seeds <- study_seeds(study_env("CLEVERLY_R_SEEDS"))
  dir <- study_checkpoint_dir()
  workers <- 1L
  if (!calibrating) {
    study_startup(dir, study_env("CLEVERLY_R_META"))
    workers <- study_plan(study_granted(max(1L, parallel::detectCores())))$workers
    cat(sprintf("fitting %d samples on %d cores\n", expected, workers))
  }
  connection <- gzfile(sample_path, open = "rt")
  on.exit(close(connection), add = TRUE)
  header <- readLines(connection, n = 1L)
  carry <- NULL
  every <- character(0)
  highest <- -Inf
  completed <- 0L
  repeat {
    lines <- readLines(connection, n = chunk_lines)
    at_end <- length(lines) == 0L
    current <- if (at_end) {
      NULL
    } else {
      as.data.frame(data.table::fread(text = paste(c(header, lines), collapse = "\n")))
    }
    frame <- if (is.null(carry)) current else if (is.null(current)) carry else rbind(carry, current)
    carry <- NULL
    if (!is.null(frame) && nrow(frame) && !at_end) {
      last_replicate <- frame$replicate[[nrow(frame)]]
      carry <- frame[frame$replicate == last_replicate, ]
      frame <- frame[frame$replicate != last_replicate, ]
    }
    if (!is.null(frame) && nrow(frame)) {
      groups <- split(frame, frame$replicate)
      replicates <- as.numeric(names(groups))
      # A group id is its replicate, so a replicate that reappears in a later chunk would
      # overwrite a checkpoint.  The archives are written in replicate order; refuse otherwise.
      if (min(replicates) <= highest) {
        stop(sprintf(
          "study_stream needs the samples in replicate order: replicate %s follows %s",
          min(replicates), highest
        ))
      }
      highest <- max(replicates)
      ids <- sprintf("r%09d", as.integer(replicates))
      study_calibrate(groups, ids, fit_one, seeds, study_declared_groups())
      fit <- function(id) study_fit_group(id, groups[[match(id, ids)]], fit_one, dir, seeds)
      workers <- study_retry(ids, fit, dir, workers, study_chunk(length(ids), workers))
      every <- c(every, ids)
      completed <- completed + length(ids)
      cat(sprintf("completed %d/%d samples\n", completed, expected))
    }
    if (at_end) break
  }
  study_state$ids <- every
  study_state$dir <- dir
  study_state$stream <- TRUE
  invisible(list())
}

study_collect <- function(results, expected, output, versions, key = "replicate", na = "") {
  # The registered groups are retried until each has a checkpoint, and the table is assembled
  # from the checkpoints.  The `results` argument can hold NULLs from killed slices, so the
  # three refusals below apply to the assembled list.  They are not the same refusal.  A worker
  # that returned no result at all was killed rather than having errored, so it carries no
  # message and has to be reported by index.  A worker that errored carries one.  A run where
  # neither happened can still be short, because `rbind` of a list with a NULL in it is simply
  # narrower, so the replication count is checked against what was drawn rather than against
  # what came back.
  if (!is.null(study_state$ids)) {
    if (!isTRUE(study_state$stream)) {
      workers <- study_state$workers
      if (is.null(workers)) workers <- study_plan(study_granted(max(1L, parallel::detectCores())))$workers
      study_state$workers <- study_retry(
        study_state$ids, study_state$fit, study_state$dir, workers,
        study_chunk(length(study_state$ids), workers)
      )
    }
    study_check_fatal(study_state$dir)
    results <- study_assemble(study_state$dir, study_state$ids)
  }
  malformed <- which(
    !vapply(results, is.data.frame, logical(1)) &
      !vapply(results, inherits, logical(1), what = "study_error")
  )
  if (length(malformed)) {
    stop(sprintf(
      "%d of %d workers returned no result at all (groups %s); they were killed rather than erroring",
      length(malformed), expected, paste(utils::head(malformed, 10), collapse = ", ")
    ))
  }
  study_refuse_failures(results)
  out <- do.call(rbind, results)
  observed <- length(unique(do.call(paste, unname(as.list(out[key])))))
  if (observed != expected) {
    stop(sprintf(
      "wrote %d of %d replications; a silently dropped replication is not a shorter study",
      observed, expected
    ))
  }
  write.csv(out, output, row.names = FALSE, na = na)
  for (line in versions) cat(line, "\n", sep = "")
  cat("R ", R.version.string, "\n", sep = "")
  invisible(out)
}

study_version <- function(package) {
  paste(package, as.character(packageVersion(package)))
}
