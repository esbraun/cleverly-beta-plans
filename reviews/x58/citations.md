# X58 citation checks (local research session, relayed 2026-10-14 21:18Z)

Files on eudaimonia: C:\Users\erics\Documents\Projects\cleverly-references\x58 and \x41.

1. Saul and Hudgens (2020), JSS 92(2), doi:10.18637/jss.v092.i02, read from the published PDF.
   Section 2 "From M-estimation math to code", pp. 2-3: V(theta0) = A^{-1} B {A^{-1}}', A = E[-psi_dot], B = E[psi psi'].
   Eq. (2): empirical sandwich with A_i = -psi_dot(O_i, theta) at theta_hat (sample-average Jacobian; geex computes it numerically).
   Section 3.5, Example 5, p. 6, eq. (4): stacks psi = (psi_nu(O, nu), psi_beta(O, nu, beta)); later blocks read earlier parameters; sandwich (2) covers the whole theta.
   Regularity deferred to Boos and Stefanski (2013, section 7.2) and Stefanski and Boos (2002).
2. Stefanski and Boos (2002), TAS 56(1):29-38, read from the submitted version (Mimeo 2528); published pages unverified.
   Section 1 defines the partial M-estimator (cites Randles 1982). Section 3: sample variance stacked with the mean; the IV two-stage example; lower-triangular A when component k reads theta_1..theta_k.
   Cite section 1 and the section 3 IV example; pages ~29-30 inferred, not checked.
3. van der Vaart (1998), Theorem 5.21, section 5.3, p. 52. Verified through secondary sources (arXiv 2011.12858; Jordan, Stat 210B lecture 14), not the book.
   Conditions: Lipschitz ||psi_t1 - psi_t2|| <= psi_dot(x) ||t1 - t2|| with P psi_dot^2 < inf near theta0; P ||psi_theta0||^2 < inf;
   theta -> P psi_theta differentiable at theta0 with nonsingular derivative V. Conclusion: if P_n psi_hat = o_P(n^{-1/2}) and consistency,
   sqrt(n)(theta_hat - theta0) = -V^{-1} n^{-1/2} sum psi_theta0 + o_P(1). Check wording against the book before quoting.
