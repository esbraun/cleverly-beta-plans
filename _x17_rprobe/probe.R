suppressPackageStartupMessages(library(drtmle))
options(digits = 17)
basis <- "qlogis(pmin(pmax(Q1W, 1e-6), 1 - 1e-6)) + I(qlogis(pmin(pmax(Q1W, 1e-6), 1 - 1e-6))^2) + I(qlogis(pmin(pmax(Q1W, 1e-6), 1 - 1e-6))^3)"
for (law in c("binary_active", "three_arm_active")) {
  frame <- read.csv(sprintf("/probe/%s.csv", law))
  arms <- sort(unique(frame$A))
  for (a in arms) {
    qa <- frame[[sprintf("q%d", a)]]
    fit <- drtmle::drtmle(
      W = frame[c("W1", "W2", "W3")],
      A = as.numeric(frame$A == a),
      Y = frame$Y,
      a_0 = c(1, 0),
      family = binomial(),
      adapt_g = TRUE,
      Qn = list(qa, qa),
      glm_g = basis,
      cvFolds = 1,
      guard = NULL,
      targeted_se = TRUE,
      tolg = 0.01,
      maxIter = 100,
      tolIC = 1e-10,
      returnNuisance = TRUE,
      se_cv = "none",
      use_future = FALSE
    )
    gn <- fit$nuisance_drtmle$gnStar[[1]]
    if (is.null(gn)) gn <- fit$gn[[1]]
    g_py <- pmin(pmax(frame[[sprintf("g%d", a)]], 0.01), 0.99)
    cat(sprintf(
      "%s arm %d: est %.12f se %.12f len %d max|gn-g_py| %.3g\n",
      law, a, fit$tmle$est[1], sqrt(fit$tmle$cov[1, 1]), length(fit$tmle$est),
      if (is.null(gn)) NA else max(abs(gn - g_py))
    ))
  }
}
