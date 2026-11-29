# R1 sources: Chernozhukov, Newey and Singh, journal locators and tuning

Local research session on Eric's machine, 2026-11-28, answering `rows/R1/sources.md` section 6.
**[derivation]** marks this session's own reasoning.

**Two results.** The typeset *Econometrica* article was not obtained, so the published numbering
and page numbers stay unchecked. The journal's public replication code, however, **uses half the
penalty that the printed Appendix A states** (section 4), which bears on the R1 direct learner.

## 1. What was read

| source | read? | note |
| --- | --- | --- |
| typeset article, *Econometrica* 90(3), 967-1027, doi:10.3982/ECTA18515 | **no** | Wiley redirects to the abstract; the Econometric Society page asks for a login; MIT DSpace holds only the "Original manuscript" |
| authors' manuscript dated 7 Oct 2021, NSF PAR (`par.nsf.gov/servlets/purl/10469495`) | yes | not the journal typesetting |
| arXiv:1809.05224v5 (21 Oct 2022) | yes | |
| journal supplement `18515_Data_and_Programs.zip`, which the Econometric Society page calls "the replication files for the manuscript" | yes, the R scripts; **nothing was run** | public; SHA-256 `89b0e810319eec93bc40418ac802820d27c96d3c1bf6ea9786f6b75fffa169db` |

**Difference between the two manuscripts: none in the text, formulas or numbers** apart from the
NSF grant line (other differences in the extracted text are extraction artifacts). One manuscript
predates the May 2022 issue and one follows it, which makes it likely, but does not show, that the
journal numbering matches. Locators below are arXiv v5, with its page numbers.

Where to keep citing "arXiv:1809.05224v5, <locator>": everywhere. Someone with journal access
would have to compare the typeset article.

## 2. Statements

Page images were checked for (3.2), (3.3), (3.7), Assumptions 2-11, Theorems 1-3, Corollary 4 and
Appendix A.1 and A.2.1. (2.1)-(2.6), (3.1) and Assumption 1 come from the PDF text layer.

- **(2.1)** $E[m(W,\gamma)] = E[\alpha_0(X)\gamma(X)]$ for all $\gamma$ with
  $E[\gamma(X)^2] < \infty$.
- **(2.2)** $\gamma(F) = \arg\min_{\gamma\in\Gamma} E_F[\{Y-\gamma(X)\}^2]$.
- **(2.3)** $\bar\alpha = \arg\min_{\alpha\in\Gamma} E[\{\alpha_0-\alpha\}^2]$.
- **(2.4)** $\psi(w,\theta,\gamma,\alpha) = m(w,\gamma) - \theta + \alpha(x)[y-\gamma(x)]$.
- **(2.5)** for $\gamma,\alpha\in\Gamma$:
  $E[\psi(W,\theta,\gamma,\alpha) - \psi(W,\theta,\bar\gamma,\bar\alpha)] =
  -E[\{\alpha-\bar\alpha\}\{\gamma-\bar\gamma\}]$.
- **(2.6)** $E[\psi(W,\theta_0,\bar\gamma,\bar\alpha)] =
  -E[\{\bar\alpha-\alpha_0\}\{\bar\gamma-\gamma_0\}]$, zero when $\bar\gamma=\gamma_0$ or
  $\bar\alpha=\alpha_0$. The text states identification when $\bar\gamma = E[Y\mid X]$ or
  $\alpha_0\in\Gamma$.
- **(3.1)** $\hat\theta = n^{-1}\sum_\ell\sum_{i\in I_\ell}\{m(W_i,\hat\gamma_\ell) +
  \hat\alpha_\ell(X_i)[Y_i-\hat\gamma_\ell(X_i)]\}$,
  $\hat V = n^{-1}\sum_\ell\sum_{i\in I_\ell}\hat\psi_{i\ell}^2$, with $\hat\psi_{i\ell}$ the same
  summand minus $\hat\theta$.
- **(3.2)**, p. 15, Auto-TML: $\tilde\theta = n^{-1}\sum_\ell\sum_{I_\ell}
  m(W_i,\tilde\gamma_\ell)$,
  $\tilde\gamma_\ell = \hat\gamma_\ell + \frac{\sum_{I_\ell}\hat\alpha_\ell(Y-\hat\gamma_\ell)}
  {\sum_{I_\ell}\hat\alpha_\ell^2}\hat\alpha_\ell$.
- **(3.3)**, p. 15: $\hat\alpha_\ell(x) = (n-n_\ell)^{-1}\sum_{i\notin I_\ell} m(W_i,1) +
  b(x)'\hat\rho_\ell$,
  $\hat\rho_\ell = \arg\min_\rho\{-2\hat M_\ell'\rho + \rho'\hat G_\ell\rho +
  2r\sum_{j=1}^{J}|\rho_j|\}$, $\hat M_\ell$ and $\hat G_\ell$ averaged over $i\notin I_\ell$, each
  $b_j$ standardized to mean 0 and sd 1. **`sources.md` section 2 omits the first term of
  $\hat\alpha_\ell$.** The printed upper limit $J$ is not defined there ($b$ is $p$-dimensional).
  After (3.3) the paper drops the standardization and writes (3.4) $\hat\alpha = b'\hat\rho$.
- **(3.7)** $\hat\rho = \arg\min_\rho\{-2\hat M'\rho + \rho'\hat G\rho + 2r\|\rho\|_1\}$,
  $\|\rho\|_1 = \sum_{j=1}^p|\rho_j|$.
- **Assumption 1** $b=(b_1,\dots,b_p)'$ with (i) $b_j\in\Gamma$; (ii) for any $\alpha\in\Gamma$
  and $\varepsilon>0$ there are $p$ and $\rho$ with $E[\{\alpha-b'\rho\}^2]<\varepsilon$.
- **Assumption 7**, p. 22: $\bar\alpha = \sum_{j\ge1}\rho_{j0}b_j$,
  $\sum|\rho_{j0}|<\infty$, and for $C>0$, $\bar s = C\sqrt n$, the $b_j$ of the $\bar s$ largest
  $|\rho_{j0}|$ are in $b$.
- **Assumption 9** $E[\{Y-\bar\gamma(X)\}^2\mid X]$ and $\bar\alpha(X)$ are bounded.
- **Assumption 11**, p. 23: with probability approaching one $\hat\gamma_\ell\in\Gamma$;
  $\|\hat\gamma-\bar\gamma\| = O_p(n^{-d_\gamma})$, $d_\gamma>0$; and either Assumptions 2 and 3
  with (4.1) $\xi/(2\xi+1)+d_\gamma>1/2$, or Assumption 7 and $d_\gamma>1/4$.
- **Theorem 3**, p. 23: Assumptions 1-5 and 8-11 give
  $\sqrt n(\hat\theta-\bar\theta)\to_d N(0,V)$; with Assumption 7 also $\hat V\to_p V$
  ($\bar\theta = E[m(W,\bar\gamma)]$, $V = E[\psi^2]$). A trimmed $\hat\alpha$ could give a
  consistent variance without Assumption 7; the demonstration is omitted. **[derivation]** As
  printed, Theorem 3 lists Assumptions 2 and 3 even where Assumption 11 takes its Assumption 7
  branch.
- **Corollary 4**, p. 24, Auto-TML: Assumptions 1-5 and 8-11, $E[m(W,\gamma)^2]\le
  C\|\gamma\|^2$ for all $\gamma\in\Gamma$, and $\bar\alpha(X)\ne0$ give
  $\sqrt n(\tilde\theta-\bar\theta)\to_d N(0,V)$. It states nothing about a variance estimator
  for $\tilde\theta$.
- **Corollary 7** (average treatment effect), p. 24: Assumptions 1, 4-5, 9, 11 and
  $\pi_0(Z)\in[C,1-C]$; Assumption 7 for $\hat V$.

## 3. The other conditions the rates need

The R1 plan writes "under CNS Assumptions 1-2" for the default sieve. The theorems need more.

| item | content (v5, pp. 20-22) |
| --- | --- |
| Assumption 2 | approximate sparsity: $s$ terms approximate $\bar\alpha$ to $Cs^{-\xi}$, for $s\le C\varepsilon_n^{-2/(2\xi+1)}$ |
| Assumption 3 | $E[bb']$ has bounded largest eigenvalue; sparse eigenvalue condition on $\hat G$ |
| Assumption 4 | $\sup_j |b_j(X)|\le C$ |
| Assumption 5 | $\varepsilon_n = o(r)$, $r = o(n^c\varepsilon_n)$ for all $c>0$, $p\le Cn^C$ |
| Assumption 6 | $\|\hat M-M\|_\infty = O_p(\varepsilon_n)$ |
| Assumption 8 | $\max_{j\le p}|m(W,b_j)|\le C$ |
| Assumption 10 | $E[m(W,\gamma_0)^2]<\infty$ and $\int[m(w,\hat\gamma)-m(w,\bar\gamma)]^2F_W(dw)\to_p0$ |
| Theorem 1 | Assumptions **1-6**: $\|\hat\alpha-\bar\alpha\| = o_p(n^c\varepsilon_n^{2\xi/(2\xi+1)})$ |
| Theorem 2 | Assumptions 1 and 5-7 and $\|\hat G-G\|_\infty = O_p(\varepsilon_n)$: $o_p(n^c\sqrt{\varepsilon_n})$ |

$\varepsilon_n$ converges no faster than $\sqrt{\ln p/n}$, and under Assumption 8 equals that rate.

**[derivation]** Two gaps between these theorems and the Appendix A tuning:

- Assumption 5 asks for a penalty that shrinks **slower** than $\sqrt{\ln p/n}$. The tuned
  $r_L = c_1(n-n_\ell)^{-1/2}\Phi^{-1}(1-c_2/2p)$, with $c_1$ from a finite set, is of exactly that
  order, so it does not satisfy $\varepsilon_n = o(r)$ as written.
- Theorems 1-3 analyse the unweighted penalty of (3.3). Appendix A adds data-driven loadings
  $\hat D$ and a down-weighted intercept. A.1.3 justifies the tuning by analogy with Theorem 1 of
  Belloni et al. (2012), not by these theorems.

## 4. Appendix A and the replication code

### Printed (arXiv v5 pp. 39-41; same in the 2021 manuscript)

- **A.1.1**, on $i\notin I_\ell$, $b_1 = 1$. (1) $\hat\rho = [(\hat G^{low})^{-1}\hat M^{low};0]$.
  (2) $\hat G$, $\hat M$. (3) Until converged:
  $\hat D = \mathrm{diag}\{(n-n_\ell)^{-1}\sum[b(X_i)b(X_i)'\hat\rho - m(W_i,b)]^2\}^{1/2}$;
  $r_L = \frac{c_1}{\sqrt{n-n_\ell}}\Phi^{-1}(1-\frac{c_2}{2p})$;
  $\hat\rho = \arg\min\rho'\hat G\rho - 2\rho'\hat M + 2r_Lc_3|\hat D_1\rho_1| +
  2r_L\sum_{j\ge2}|\hat D_j\rho_j|$.
  "In practice": $\dim(b^{low}) = \dim(b)/40$, $(c_1,c_2,c_3) = (1,0.1,0.1)$, $\hat D+0.2I$, at
  most 10 iterations, warm start.
- **A.1.2** $c_1\in\{5/4,1,3/4,1/2\}$ minimising
  $CV(c_1) = \sum_{\ell}\sum_{i\in I_\ell}[-2m(W_i,b)'\hat\rho_\ell(c_1) +
  \{b(X_i)'\hat\rho_\ell(c_1)\}^2]$.
- **A.2.1** for $(1/2)\rho'G\rho - \rho'M + r_L\|D\rho\|_1$ (split, moments, normalization and
  intercept suppressed): $z_j = G_{jj}$, $\pi_j = M_j - \sum_{k\ne j}\rho_kG_{jk}$;
  $\rho_j = (\pi_j+D_jr_L)/z_j$ if $\pi_j<-D_jr_L$; $0$ if $|\pi_j|\le D_jr_L$;
  $(\pi_j-D_jr_L)/z_j$ if $\pi_j>D_jr_L$.
- **A.2.2** derives the update from the subgradient and cites Tseng (2001) for convergence.

### What the code does

Files: `rrr_oct7/rrr_lasso_NSW_blackbox/{stage0,stage1,stage2,cv,main_nsw}.R`, and the Nielsen
folder's `stage1.R` and `main_nielsen.R`.

| item | printed | code |
| --- | --- | --- |
| penalty multiplier | $r_L = c_1\Phi^{-1}/\sqrt{n}$, objective penalty $2r_L\lVert\hat D\rho\rVert_1$ | same objective with `lambda = c*qnorm(1-alpha/(2*p))/sqrt(n)`, `c` **half of $c_1$** |
| CV grid | $c_1\in\{5/4,1,3/4,1/2\}$ | `c_vals=c(5/4,1,3/4,1/2)*0.5 # 0.5 since objective has 2r x \|rho\|` |
| without CV (Nielsen) | $c_1 = 1$ | `c=0.5` |
| $c_2$, $c_3$, $\hat D$ offset, iterations | 0.1, 0.1, 0.2, at most 10 | same (`alpha=0.1`, `l=0.1`, `D_add=.2`, `max_iter=10`) |
| low-dimensional start | $\dim(b)/40$ | NSW: `p0=ceiling(p/4)`, and `ceiling(p/40)` only when `p>60`; `p0` counts **raw covariates**, and `p` is the dictionary length. Nielsen: `p0=10` |
| warm start | yes | no: `RMD_lasso` is called without `beta.start`, so each pass starts at zero |
| stopping | "converged" | outer: $\lVert\Delta\rho\rVert_2\le10^{-6}$ or 10 passes; coordinate descent: $L_1$ change below $10^{-5}$ or 999 sweeps; coefficients below $10^{-6}$ set to 0 |
| when $c_1$ is chosen | held-out loss over folds | once, on the whole sample, before estimation (`cv.R`); the loss is the mean over folds of per-fold means |

The coordinate-descent code solves $(1/2)\rho'G\rho - \rho'M + \lambda\lVert\cdot\rVert_1$ with
$\lambda$ = `lambda * L * D`, the A.2.1 update with $r_L$ = `lambda`.

**[derivation]** So at the same $c_1$ the objective's penalty is $2c_1\Phi^{-1}/\sqrt n$ as printed
and $c_1\Phi^{-1}/\sqrt n$ in the code. In units of $\Phi^{-1}/\sqrt n$ the printed grid spans
1 to 2.5 and the code's 0.5 to 1.25. The paper does not say which was intended. A.1.3 says the
formula for $r_L$ matches Belloni et al. (2012) eq. 2.4 after the change of normalisation; that
source was not read, so it settles nothing here. The code comment shows the halving is deliberate.

The two application `stage2.R` scripts compute the debiased (3.1) or plug-in estimate only; no
(3.2) Auto-TML step was found in the R scripts.

## 5. Points for the R1 thread

These are facts for the plan owner; this note chooses nothing.

1. **Penalty scale.** `plan.md` takes $r_L = c_1(n-n_\ell)^{-1/2}\Phi^{-1}(1-c_2/2p)$ inside
   $+2r_L\sum\hat D|\rho|$, as printed. The authors' code penalises half as much.
2. **D13.** "dim(b)/40 is below 2 at R1's sizes" holds for the printed text. The NSW code uses a
   $p/4$ rule at $p\le60$.
3. **Conditions text.** Rate and interval statements need Assumptions 1-5 and 8-11 (Theorem 3),
   with 7 for $\hat V$, not Assumptions 1-2 alone. Assumption 5 and the tuned penalty do not match
   (section 3).
4. **D12** agrees with the code: $c_1$ is picked on the whole sample.
5. **(3.3)** has the term $(n-n_\ell)^{-1}\sum m(W_i,1)$ beside $b'\hat\rho$, with standardized
   $b_j$. The code instead puts the constant in the dictionary.
