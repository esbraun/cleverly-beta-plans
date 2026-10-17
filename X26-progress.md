# X26 progress (cloud session c3ei6p)

- 2026-10-15: claimed (plans #232). Plan rev 3 delta (section 8), reviewed (X26-plan-review-rev3.md: 0 blockers, 3 majors, all adopted as rev 3.1).
- Linear-remainder check: not exposed (X26-plan-review-rev3.md, section "Linear-remainder check"). Known mechanism: remainder zero (ey/ate) or O_p(1/n) (att/atc share). Logistic stack: the linear term is carried in psi^gamma; nothing is regressed on an estimated index.
- Core: cleverly-tmle 4dda1d98 (capture + stack). Scratch probe: the stacked curve matches the infinitesimal jackknife (newton-cg, tol 1e-14, eps 1e-4) to 1e-9 to 1.6e-8 relative in six variants (binary C=inf, binary C=1, binary C=1 cross-fit, three-arm C=inf, three-arm C=0.5 cross-fit, StandardScaler pipeline).
- Root step at the default lbfgs tol on make_linear_ate(n=1000), 20 seeds: max 0.0058 SE (median 0.0008) for C=inf, C=1 and C=1e6. ROOT_TOLERANCE 0.05.
- RM42b (3qebl2, 469994cc): labels attach to fits through SupportRows; X26 adds no refusal for unstudied compositions. X22 (l5rmbi, 3ac82690): PR expected within hours; X26 adds check 0 now.
