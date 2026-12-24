# X315 pilot amendment following the schedule stop

Applies to [pilot rev 2](safety-pilot.md) only. The [first attempt](pilot-stop.md)
stopped before any pilot file. This amendment changes allocation of conflicting
reduced fit seeds only. Do not change the study data, controls, settings, laws,
counts, reserves, thresholds, analysis or acceptance. Do not open phase 4.
No discretionary retries and no re-running phase 1.

## Allocation

Retain the original five-word entropy for every phase 3 data, fit and
resampling key. For fit keys the original uint32 is the first generated
word of SeedSequence as before. Reduced seeds have only 32 bits. A unique
entropy key by itself does not prevent a repeated learner seed.

Before any fit enumerate all original pilot candidates in declared law
order, then replicate order. Reserve the prior diagnostic integers, smoke
fit seeds, S fit seeds and CMC fit seeds or the actual reduced LTMLE law
seeds. Protect every original pilot candidate against use by a replacement.
The first claimant of an unreserved original value keeps it. A reserved
or repeated value alone requires the following deterministic correction.

1. Append the integer 1 to the original five fit words. Take the first
   generated uint32 from that SeedSequence. If reserved, protected or
   already assigned, increment the final counter until the first unused
   value. Never choose a replacement based on observed data or results.
2. Save original and assigned keys, counter, value, each rejection and
   reason. Keep a digest of the full assignments, inventory counts and
   hashes. Preserve sharing inside each paired comparison and between
   the declared targets on that draw.
3. Verify all final keys, actual generator states and reduced integer
   disjointness against the two source studies, prior diagnostics and
   each other before dispatch. Any unresolved collision still stops.
   Report the repair list. Do not assume which half of the original
   composite condition fired from the error message alone.

This gives sampling without replacement for conflicting fit integers
under the pseudorandom stream model. For F forbidden integers and 3,600
original candidates, at most F + 7,200 values are excluded at any
replacement step, out of 2³². The law of the generated sample and the
paired intervention remain unchanged. No result was used to select
a stream. This is a design safeguard against dependence from seed reuse,
not calibration evidence.

## Smoke continuity and gate

Require original smoke from plans checkpoint 04da85b0d689, manifest payload
8e6230893ffc4608a07e27fe09fb31ca1422537167b1d6ea58d9f9df022149ab and
summary payload 4df6224e9ab81abfd14c9c8ae5d53fa18eeebbf9abefeca8bf125dfc82d8e087.
Verify both exact digests, all 18 draws, all settings and versions, controls
and recomputed aggregates. Preserve the original header and files.
Check the source diff against library c7f6f61e36b, allowing only the reviewed
seed schedule and carry verification changes on measured paths.
A mismatch stops. Use a new manifest for pilot only and keep the repaired
head for forecast. Record both pins in the brief.

Independent implementation and §7 design reviews including this amendment
must clear before another attempt. No study scheduling or sample generation
locally. Use the same GCP setup and hours estimate from the first smoke.
This amendment supersedes the original fit-seed reduction and same-head
requirement only for this explicitly pinned smoke carry.
