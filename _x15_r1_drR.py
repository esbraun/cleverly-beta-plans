from pathlib import Path

path = Path(
    "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/tests/canonical/known_mechanism_drtmle/run_study.R"
)
text = path.read_bytes().decode("utf-8")
assert "\r\n" not in text


def sub(old: str, new: str) -> None:
    global text
    assert text.count(old) == 1, old[:60]
    text = text.replace(old, new)


sub(
    """# R drtmle 1.1.2 with the design's known mechanism as gn, on the samples and the initial
# outcome regression the Python phase wrote.  tolg = 0.1 lies below every declared value, and
# the runner refuses a sample where the floor would bind.
""",
    """# R drtmle 1.1.2 with the design's known mechanism as gn, on the samples and the initial
# outcome regression the Python phase wrote.  tolg = 0.1 lies below every declared value, and
# the runner refuses a sample where the floor would bind.  The three-arm scenario passes the
# three levels in a_0, with one Qn and one gn per level, at guard = NULL.
""",
)
sub(
    """guards <- list(guard_none = NULL, guard_q = "Q", guard_g = "g", guard_qg = c("Q", "g"))
""",
    """guards <- list(
  guard_none = NULL, guard_q = "Q", guard_g = "g", guard_qg = c("Q", "g"),
  three_arm_guard_none = NULL
)
""",
)
sub(
    """  if (!scenario %in% names(guards)) stop(sprintf("unknown scenario %s", scenario))
  if (any(frame$gn1 <= tolg) || any(1 - frame$gn1 <= tolg)) {
    stop(sprintf("the tolg floor would bind for %s/%s", scenario, replicate))
  }
  fit <- drtmle::drtmle(
    Y = frame$Y,
    A = frame$A,
    W = frame[c("W1", "W2", "W3")],
    a_0 = c(0, 1),
    family = binomial(),
    Qn = list(frame$qn0, frame$qn1),
    gn = list(1 - frame$gn1, frame$gn1),
""",
    """  if (!scenario %in% names(guards)) stop(sprintf("unknown scenario %s", scenario))
  arms <- if (scenario == "three_arm_guard_none") 3 else 2
  levels <- seq_len(arms) - 1
  qn <- lapply(levels, function(code) frame[[sprintf("qn%d", code)]])
  gn <- lapply(levels, function(code) frame[[sprintf("gn%d", code)]])
  if (any(unlist(gn) <= tolg)) {
    stop(sprintf("the tolg floor would bind for %s/%s", scenario, replicate))
  }
  fit <- drtmle::drtmle(
    Y = frame$Y,
    A = frame$A,
    W = frame[c("W1", "W2", "W3")],
    a_0 = levels,
    family = binomial(),
    Qn = qn,
    gn = gn,
""",
)
sub(
    """  estimates <- as.numeric(fit$drtmle$est)
  covariance <- fit$drtmle$cov
  psi <- c(estimates[[1]], estimates[[2]], estimates[[2]] - estimates[[1]])
  se <- c(
    sqrt(covariance[1, 1]),
    sqrt(covariance[2, 2]),
    sqrt(covariance[1, 1] + covariance[2, 2] - 2 * covariance[1, 2])
  )
  names(psi) <- names(se) <- c("ey0", "ey1", "ate")
  initial <- c(mean(frame$qn0), mean(frame$qn1), mean(frame$qn1 - frame$qn0))
  names(initial) <- names(psi)
""",
    """  estimates <- as.numeric(fit$drtmle$est)
  covariance <- fit$drtmle$cov
  means <- sapply(qn, mean)
  contrast_se <- function(a) {
    sqrt(covariance[1, 1] + covariance[a, a] - 2 * covariance[1, a])
  }
  if (arms == 2) {
    psi <- c(estimates[[1]], estimates[[2]], estimates[[2]] - estimates[[1]])
    se <- c(sqrt(covariance[1, 1]), sqrt(covariance[2, 2]), contrast_se(2))
    initial <- c(means[[1]], means[[2]], means[[2]] - means[[1]])
    names(psi) <- names(se) <- names(initial) <- c("ey0", "ey1", "ate")
  } else {
    psi <- c(estimates, estimates[[2]] - estimates[[1]], estimates[[3]] - estimates[[1]])
    se <- c(sqrt(diag(covariance)), contrast_se(2), contrast_se(3))
    initial <- c(means, means[[2]] - means[[1]], means[[3]] - means[[1]])
    names(psi) <- names(se) <- names(initial) <- c(
      "ey[0.0]", "ey[1.0]", "ey[2.0]", "ate[1.0 vs 0.0]", "ate[2.0 vs 0.0]"
    )
  }
""",
)
path.write_bytes(text.encode("utf-8"))

node = Path(
    "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/tests/canonical/known_node_mechanisms/run_study.R"
)
text = node.read_bytes().decode("utf-8")
assert "\r\n" not in text
sub(
    """    coefficients <- first_q[, "Estimate"]
""",
    """    # drop = FALSE keeps the coefficient names of an intercept-only formula.
    coefficients <- first_q[, "Estimate", drop = FALSE][, 1]
    names(coefficients) <- rownames(first_q)
""",
)
node.write_bytes(text.encode("utf-8"))
print("ok")
