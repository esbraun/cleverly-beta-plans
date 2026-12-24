**Implement the complete Q candidate only.** 0 blockers, 0 majors, 0 minors, 0 nits. Hold unchanged.

Plans rev 11 at `32919362e7a255c736ca57e683af573b5949e80e`, compared with
`3a2111a5125c`. Library reference `a0e7ec11fe2132f7e431afee41b6d7f080db9b61`.
Static repeat of the one shared finding in [panels §1](panels-review-10.md)
and [segment §1](segment-review-10.md), including both dispositions.
Only the changes in plan.md, frozen-acceptance.md and targeting-repair.md
were assessed. No implementation assessment, probe, replay or study.

| Claim checked | Verdict |
| --- | --- |
| Both former tests read the same local proposal | Pass. [Frozen acceptance](frozen-acceptance.md#read-ordinary-and-explicit-fits-first) lines 70–80 use each population's incoming state and full increment. Only requested numeric clipping changes h. Clipping compares r with h, and the group test uses h and its complement against fixed entries. Plan §3 and [targeting repair](targeting-repair.md) line 133 agree. |
| The examples distinguish the two tests | Pass. At .01 the automatic ratio is 4/1.03 and at .1 it is 5. Neither clips. The respective projected ratios 3/1.02 and 2.5 would both miss. The numeric upper limits .025 and .2 instead give ratios 2.5 and 2, with clipping and increments log 4 and log 9 both strictly above log 3. The required reader mutations expose endpoint substitution. |
| First hits remain interpretable | Pass. Frozen acceptance lines 82–96 exclude trials and unused rows, distinguish missing proposals and skipped carries from passes, retain denominators and reasons, and require both tests before short-circuiting. These are local diagnostics along the candidate path. They cannot establish what an earlier fit would have returned. |

No findings remain on either disposition. The outside candidate review and
availability requirements remain open. No launch or library merge clearance.
