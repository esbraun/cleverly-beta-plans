# The collection half of every canonical reference runner.
#
# A runner's own half is its fits.  The other half -- take three paths off the command line,
# split the rows by replication, fit them across the cores the driver granted, refuse the run
# if a worker failed or a replication went missing, write the table and print what was pinned
# -- is the same for all of them, and it was written out twelve times before this file
# existed.
#
# The cost of that was not the duplication.  It was that a fix landed in the copy the author
# happened to be in.  The tmle3 runner grew the memory cap and the malformed-worker check
# below after a run lost 86 of 3,200 replications while reporting success; the runners cloned
# from other copies did not.  Two of them later grew the cap without the reasoning, and one
# still has neither.
#
# Every divergence between the old copies is an argument here rather than a branch, so a study
# keeps the semantics it published under.  The table does not depend on how many workers ran,
# which is what lets the core count be decided per machine.  Each fit runs after `set.seed`
# with the seed the driver declared for its replicate, so a resumed or retried group draws what
# it drew the first time.  A runner that seeds inside its own fit overrides that seed -- see
# tests/canonical/ctmle_selector/run_ctmle.R, which does, and says why.
#
# RM39 made the run survive a killed worker and a killed container.  Each group's result is
# checkpointed as it finishes, a killed group is retried once, and a rerun resumes from the
# checkpoints.  Every error is still fatal.

study_arguments <- function(usage) {
  # The driver passes exactly samples, truths and output, in that order.  A runner that reads
  # them positionally without checking writes its results over one of its inputs the day the
  # contract changes.
  args <- commandArgs(trailingOnly = TRUE)
  if (length(args) != 3) stop(usage)
  list(samples = args[[1]], truths = args[[2]], output = args[[3]])
}

#: What `study_fitter` or `study_stream` registered for `study_collect`.
study_state <- new.env(parent = emptyenv())

