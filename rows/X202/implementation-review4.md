Merge after fixes

0 blockers, 0 majors, 0 minors, 0 nits. No further fixes required in this repeat. Scope limited to implementation-review3.md and library diff `5028346c5fa..92487664471`.

## Verified, no finding

- Review 3 finding 1 is resolved. I probed fit properties raising TypeError and ValueError. Both sample-weight checks and the groups and units checks returned False for each. The exception handler still excludes pipeline resolution and actual fitting.
- All three test wrappers needed signature preservation. Running the old helpers from the base commit in isolation, I saw the labelled LogisticRegression and both class-wide patches independently hide named sample_weight. This explains why instrumentation interfered with known_sample_law and replicate_brr_refit. The decorators expose each original signature, including restrictions on groups and units. I verified signature equality for all four shared bases, counting subclasses created during patching, and all 39 distinct refit classes in this environment.
- I fitted a cloned counting classifier with weights and an unlabelled classifier under each patch. Each class-wide counter reported two fits, and the label accumulated one per context. Both patches restored the original methods. The runtime lookup, nesting guards and counter increments remain intact. No assertion, expected count, threshold or exemption changed. The shared edits preserve the independent count checks.
- Focused probes only. The CI cases themselves were rerun separately by the implementing thread.
