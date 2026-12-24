# X316 census recovery repeat review

**O6 closed. No blocker or should-fix remains in this change.** This
static review covers only the helper split and affected recovery paths.
The census remains a draft pending the existing gates.

Compared plans `892607dc2e8461a06f483b6ccd270f5322528c0e` through
`914f9fe633383ba990334455b54c297bb599b638`, width-census-draft.md
blob `97792821eb478b105c144124ac62c554011d1610`, against library
`4332c5dfc7721a44a5da9f863219f77b1f2d248a`, curve_levels_recount.py
blob `1e23413a320e43f17133c04f6d0da55f58b670ac`.

The common block now ends at the heredoc terminator. Installing reduce
leaves a restored report outside the merge root untouched. Only a verified
merge with no prior report or unresolved attempt reaches write and save.
The library keeps exclusive creation for write and byte comparison for
`--verify` (lines 564?575). The helper still requires exit 0 for a clean
report or exit 1 and the exact final blocker message for an adverse one.

On restoration, the draft's recovery rules (lines 187?200) and incorporated
smoke receipts require reconciliation before dispatch. Match the restored
merge and report to their durable digests and original dispositions. Only
a pending check runs. A recorded complete check goes straight to handoff
after reconciliation. Missing or conflicting evidence stops recovery for
review. No tests, probes or runs were performed.
