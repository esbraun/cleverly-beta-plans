# RM42b: notebook fits with no supported row (for the tutorial review threads)

Source: the RM42b phase-1 measurement (2026-10-15, branch at 0b221d1, before the X58a merge).
Each line is one fit configuration that the support classifier labels experimental.
"nearest" is the closest supported row and "differs in" names the axes that keep the fit off it.
The usual move is to change only that axis to the row's value; the row's study then backs the interval.
RM42b may still widen some rows (for example in-sample clustered binary fits), so recheck after RM42b merges:
re-run the notebook with `CLEVERLY_SUPPORT_RECORD=<dir>` set, or read the printed `experimental` marker.

Eric's rule (2026-10-15 17:57): notebooks demonstrate working analyses with point estimates and intervals; an incidental refusal may appear but must not hinder the example.

== collaborative-tmle: 5 experimental fits
  x5 TMLE._fit_single: engine=collaborative_tmle,greedy,None / family=P1 / outcome=gaussian,unbounded / missing=complete / treatment=binary / weighting=none / splitting=in_sample / dependence=iid | nearest T01.continuous differs in engine
== cross-fitting: 6 experimental fits
  x1 TMLE._fit_single: engine=tmle / family=P1 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=in_sample / dependence=iid | nearest T01.binary differs in outcome
  x1 TMLE._fit_single: engine=tmle / family=P1 / outcome=binomial / missing=complete / treatment=binary / weighting=none / splitting=stacked / dependence=below_floor | nearest T02.binary differs in dependence
  x2 TMLE._fit_single: engine=tmle / family=P1 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=stacked,supplied_plan / dependence=iid | nearest T02.continuous differs in splitting
  x1 TMLE._fit_single: engine=tmle / family=P1 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=fold_evaluated,supplied_plan / dependence=iid | nearest T02.continuous differs in splitting
  x1 TMLE._fit_single: engine=tmle / family=P1 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=fold_targeted,supplied_plan / dependence=iid | nearest T02.continuous differs in splitting
== dr-tmle: 6 experimental fits
  x2 TMLE._fit_single: engine=drtmle / family=P1 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=in_sample / dependence=iid / known_mechanism | nearest D06.qg differs in outcome
  x1 TMLE._fit_single: engine=tmle / family=P1 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=in_sample / dependence=iid / known_mechanism | nearest T31 differs in outcome
  x1 TMLE._fit_single: engine=drtmle / family=P1 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=in_sample / dependence=iid / known_mechanism | nearest D06.none differs in outcome
  x1 TMLE._fit_single: engine=drtmle / family=P1 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=in_sample / dependence=iid / known_mechanism | nearest D06.g differs in outcome
  x1 TMLE._fit_single: engine=drtmle / family=P1 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=in_sample / dependence=iid / known_mechanism | nearest D06.q differs in outcome
== interventions: 5 experimental fits
  x4 TMLE._fit_single: engine=tmle / family=P5 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=stacked / dependence=iid | nearest T02.continuous differs in family
  x1 TMLE._fit_single: engine=tmle / family=P9 / outcome=gaussian,bounded / missing=complete / treatment=binary / weighting=none / splitting=stacked / dependence=iid | nearest T02.continuous differs in family
== longitudinal-survival: 4 experimental fits
  x4 LTMLE.fit: engine=tmle / family=regimens,static,survival / outcome=binomial / missing=censoring / treatment=2,2 / weighting=none / splitting=in_sample / dependence=clustered | nearest G05.in_sample differs in family
== longitudinal-tmle: 2 experimental fits
  x2 TMLE._fit_single: engine=tmle / family=P1 / outcome=binomial / missing=complete / treatment=binary / weighting=none / splitting=in_sample / dependence=clustered | nearest T01.binary differs in dependence
== msm-projections: 14 experimental fits
  x2 TMLE._fit_single: engine=tmle / family=P1 / outcome=gaussian,unbounded / missing=complete / treatment=arms3 / weighting=none / splitting=in_sample / dependence=iid | nearest T01.continuous differs in treatment
  x4 TMLE._fit_single: engine=tmle / family=P10 / outcome=gaussian,unbounded / missing=complete / treatment=arms3 / weighting=none / splitting=in_sample / dependence=iid | nearest T18 differs in treatment
  x8 TMLE.retarget: engine=tmle / family=P10 / outcome=gaussian,unbounded / missing=complete / treatment=arms3 / weighting=none / splitting=in_sample / dependence=iid | nearest T18 differs in treatment
== point-treatment-tmle: 0 experimental fits
== survey-nonresponse: 9 experimental fits
  x1 TMLE._fit_single: engine=tmle / family=P1 / outcome=gaussian,unbounded / missing=outcome / treatment=binary / weighting=none / splitting=in_sample / dependence=iid | nearest T01.continuous differs in missing
  x8 TMLE.retarget: engine=tmle / family=P1 / outcome=gaussian,unbounded / missing=outcome / treatment=binary / weighting=none / splitting=in_sample / dependence=iid | nearest T01.continuous differs in missing
== twins-causal-inference: 4 experimental fits
  x1 TMLE._fit_single: engine=tmle / family=P1 / outcome=binomial / missing=complete / treatment=binary / weighting=none / splitting=in_sample / dependence=clustered | nearest T01.binary differs in dependence
  x1 TMLE.retarget: engine=tmle / family=P2 / outcome=binomial / missing=complete / treatment=binary / weighting=none / splitting=stacked / dependence=clustered | nearest T02.binary differs in dependence
  x1 TMLE._fit_single: engine=tmle / family=P2 / outcome=binomial / missing=complete / treatment=binary / weighting=none / splitting=stacked / dependence=clustered | nearest T02.binary differs in dependence
  x1 LTMLE.fit: engine=tmle / family=end_of_study,regimens,static / outcome=binomial / missing=complete / treatment=2,2 / weighting=none / splitting=cross_fitted / dependence=iid | nearest G02 differs in missing
