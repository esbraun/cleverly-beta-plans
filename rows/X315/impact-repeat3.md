# X315 independent repeat for nested, sparse and shared tracing

Pass. No blockers, majors or minors on 3d407d41288 and 01e82ac28be
against the [third review](impact-review3.md). Static inspection only.

N1 checks public SE eligibility and counts losses. N2 preserves guarded
S6 errors as misses and flags the separate registration refusal.
S1 stamps only estimator exceptions. A tracing failure stops the probe
even if a study handler catches the instrumentation exception, including
inside S6.
