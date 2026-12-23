implement

# X296 plan review, revision 2

Plans main `3554b50a3dab1c9d5dc83642986dd51a1f08538e` against cleverly-tmle `6a08da3dad963ac066f1ece5abcb7a0e8b53be9c`.

0 blockers, 0 majors, 0 minors, 0 nits. Static repeat review of the prior findings, remediation table and plan changes since `7a50a963939c3dafc70e126c73c021abef550caa`. No tests or studies run.

| Claim checked | Verdict |
| --- | --- |
| Finding 1, replay integrity | Resolved. Arm covariates can alias states in direct.py lines 121–171 and node histories can use cached views in longitudinal/data.py lines 3545–3550. Checking each requested observed column and the fold indices before gathering protects fixed-query support. The column check deliberately covers even rows outside that fold's training set. The proposed mutation controls distinguish changed support from changed queries. |
| Index ownership and persistence | No finding. learners/crossfit.py lines 472–483 and riesz/longitudinal.py lines 312–317 provide private index values. Sharing one owned vector with train_rows and checking its original digest covers writes after restoring write access. persistence.py lines 59 and 141–172 accept the proposed fields. Both round trips test preservation of the original digests, including edits before saving. |
| Working and retained memory | No finding. The bounded column buffer can be reused sequentially and contiguous index hashing needs no array copy. The digest count follows the shared stage source and fold vectors. engine.py lines 413–448 and longitudinal.py lines 853–924, 1112–1126 and 1222–1223 support counting resident digests across draws and requested prefixes separately from the largest sequential phase. diagnostics.py lines 332–350 allow one working dictionary across both passes. |
| Finding 2, classification and preparation | Resolved. dictionary.py lines 168–172 and 440–463 contain distinct masked gathers. The revision addresses both and retains the strict distinct-value boundary and original masks from direct.py lines 223–250 and longitudinal.py lines 257–287. It covers actual fit preparation at lines 453–463 as well as preflight. The positive allocation control and independent support spy test different failures. |
| Scope and documentation | No finding. The revision specifies a changed-input error and the inspection and memory costs. No change to learner roles, estimand, evidence claims or study scope. |

## Findings

None.
