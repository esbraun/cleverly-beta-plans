## Fixed

- With a step bound and `iterate="best"`, TMLE now keeps a step that meets the stopping rule for a working model or conditional contrast. This also applies at each iterated-mean LTMLE working-model node. Previously an earlier step could change the estimate and interval and trigger a convergence warning.

The release editor adds the pull request link after merge.

Docs-waiver: docs/user-guide/longitudinal-estimators.md: The choice of estimator and its default remain unchanged. This page does not describe iterate selection.
Docs-waiver: docs/user-guide/longitudinal-plans.md: The intervention and regimen definitions do not change. This page does not describe iterate selection.
Docs-waiver: docs/user-guide/longitudinal.md: The workflow and its default walk are unchanged. The optional selection rule is described in settings and the technical reference.
