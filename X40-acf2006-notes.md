# X40: Angrist, Chernozhukov and Fernández-Val (2006), as read

Relayed read by a local research session on Eric's machine, 2026-10-14 (files in
cleverly-references\x40b). Not read first-hand by a cloud session.

Version caveat: the published Econometrica 74(2):539-563 text is paywalled. Read the Dec 21, 2004
MIT Economics working paper, cross-checked against NBER WP 10428 (Apr 2004). Page, theorem and
equation numbers below are from the Dec 2004 paper (printed page = PDF page - 2). Published
numbering is unverified.

1. Pseudo-true coefficient. Eq. (2), p.3: beta(tau) := argmin_beta E[rho_tau(Y - X'beta)].
   Theorem 1 (approximation property), pp.3-4, under (i) f_Y(y|X) exists a.s., (ii) E[Y],
   E[Q_tau(Y|X)], E||X|| finite, (iii) beta(tau) unique: beta(tau) = argmin E[w_tau(X,beta)
   Delta_tau^2(X,beta)], w_tau = int_0^1 (1-u) f_Y(u X'beta + (1-u) Q_tau(Y|X) | X) du.
2. Influence function. Theorem 3, p.9, conditions: iid; f_Y(y|x) bounded and uniformly continuous
   in y uniformly in x; J(tau) = E[f_Y(X'beta(tau)|X) X X'] positive definite on T; E||X||^{2+eps}
   finite; T closed in [eps, 1-eps] (eq. 12). J sqrt(n)(betahat - beta) => Gaussian process with
   Sigma(tau,tau') = E[(tau - 1{Y < X'beta(tau)})(tau' - 1{Y < X'beta(tau')}) X X'] (eq. 13).
   Linear representation, App. A.2 eq. (23), p.19: J sqrt(n)(betahat - beta) =
   -G_n[(tau - 1{Y - X'beta(tau) <= 0}) X] + o_p(1) (printed (23) drops the trailing X; (20)-(22)
   include it). Sandwich J^-1 Sigma J^-1, footnote 10, p.10 (Hahn 1997 for a single quantile).
   The usual tau(1-tau) J^-1 E[XX'] J^-1 is inconsistent under misspecification (NBER Corollary 1).
3. Kernel Jacobian. p.11: Powell's estimator Jhat = (2 n h_n)^-1 sum 1{|Y_i - X_i'betahat| <= h_n}
   X_i X_i', box kernel, h_n -> 0 and n h_n^2 -> infinity; Koenker (1994) h_n = C n^{-1/3}.
   Uniform consistency in tau under misspecification: App. A.4, p.20, under Theorem 3's
   conditions plus E||X||^4 finite. Powell (1986) is pointwise only (footnote 21).
