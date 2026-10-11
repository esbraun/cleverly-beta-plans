suppressPackageStartupMessages(library(drtmle))
options(digits = 17)
basis <- "qlogis(pmin(pmax(Q1W, 1e-6), 1 - 1e-6)) + I(qlogis(pmin(pmax(Q1W, 1e-6), 1 - 1e-6))^2) + I(qlogis(pmin(pmax(Q1W, 1e-6), 1 - 1e-6))^3)"
frame <- read.csv("/probe/three_arm_active.csv")
n <- nrow(frame)
a <- 1
qa <- frame[[sprintf("q%d", a)]]
fit <- drtmle::drtmle(W = frame[c("W1", "W2", "W3")], A = as.numeric(frame$A == a), Y = frame$Y,
  a_0 = c(1, 0), family = binomial(), adapt_g = TRUE, Qn = list(qa, qa), glm_g = basis,
  cvFolds = 1, guard = NULL, targeted_se = TRUE, tolg = 0.01, maxIter = 100, tolIC = 1e-10,
  returnNuisance = TRUE, se_cv = "none", use_future = FALSE)
print(names(fit))
print(names(fit$nuisance_drtmle))
print(str(fit$ic_drtmle))
ic <- fit$ic_drtmle$ic[, 1]
cat("tmle se", sqrt(fit$tmle$cov[1,1]), " sd(ic)/sqrt(n)", sqrt(var(ic)/n), " drtmle se", sqrt(fit$drtmle$cov[1,1]), "\n")
cat("mean ic", mean(ic), "\n")
g <- fit$nuisance_drtmle$gnStar[[1]]
cat("gnStar null?", is.null(g), "\n")
Q <- fit$nuisance_drtmle$QnStar[[1]]
A1 <- as.numeric(frame$A == a)
D <- A1 / g * (frame$Y - Q) + Q - mean(Q)
cat("manual se", sqrt(var(D)/n), " mean(Q)", mean(Q), " tmle est", fit$tmle$est[1], " drtmle est", fit$drtmle$est[1], "\n")
cat("score", mean(A1/g*(frame$Y-Q)), "\n")
gn <- fit$gnMod
cat("diff ic", max(abs(D - fit$ic_drtmle$ic[,1])), "\n")
target <- fit$tmle$est[[1]]
offset <- qlogis(qa)
f <- function(eps) mean(plogis(offset + eps / g)) - target
eps <- uniroot(f, c(-10, 10), tol = 1e-15)$root
Qs <- plogis(offset + eps / g)
ic2 <- A1 / g * (frame$Y - Qs) + Qs - target
cat("rebuilt se", sqrt(var(ic2)/n), " tmle se", sqrt(fit$tmle$cov[1,1]), " rel", abs(sqrt(var(ic2)/n)/sqrt(fit$tmle$cov[1,1]) - 1), " score", mean(A1/g*(frame$Y-Qs)), "\n")
