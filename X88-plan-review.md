# X88 plan review (rev 1, Opus 5.5 medium, 2026-10-23)

Verdict: REVISE. Structure sound; fixes needed before (0a). Rev 2 adopts every finding; X88-plan.md
section 10 maps each finding to its change.

1. Major. Three plain replacements in 1.3 are wrong: subset spread is not the SE (refute.py:30-34,
   reference SE*sqrt((n/m-1)n/(n-1)), about 0.65 SE at m = 0.7n); positivity differs by
   intervention (rule: assigned arm only; IPSI: none; shift: shifted dose in range; longitudinal:
   each time and staying enrolled), and "support" collides with support labels; double robustness
   holds for the point estimate in large samples, the interval needs both. Also: "identify" implies
   data verify assumptions; benchmark "at most this far" is a bound only for the omitted-variable
   benchmark; "here none does" false where L1 rows print; nuisance list misses response and
   censoring models.
2. Major. Section 6 applies the newcomer persona repo-wide, contradicting section 7 (technical
   reference keeps terms of art and tables). State the reader per area; limit the persona-review
   requirement to persona-reviewed rewrites.
3. Major. Section 6 drops still-needed rules: six-sentence paragraphs (gated by tests.prose
   paragraph-length); "check scientific claims against code, tests, artifacts, sources". "Stable
   anchor" does not exist: the link test resolves fragments only against headings
   (test_documentation_links.py:143). The renderer and prompts must live in cleverly-tmle, not the
   plans repo.
4. Major. (z) breaks about 20 inbound links to index.md#the-program, #the-shared-study-design,
   #the-retailer-program (all ten notebooks, quickstart.md:11, example-notebooks.md:59,134).
5. Major. (0c) is not mechanical (_interpretation.py:1340-1348; refute.py:800; ~8 unit tests;
   longitudinal code cell parses "Covered:"; collaborative_tmle.py:229-230; prose explains L0),
   collides with open X82 H and J, and its gate chains the pilot to X86 (j), which waits on SP/SG.
   Prefer R12 (print selected fields); Opus implements any library change.
6. Major. An Opus persona knows the jargon from training and can pass the quiz on undefined terms.
   Quiz answers cite cells; add mechanical gates; the accuracy reviewer approves key and Q7 first.
7. Major. Nothing measures "quickly grasp": set a main-path word budget and an At-a-glance check.
8. Major. H1 titles are program questions; the sidebar does not tell a data scientist which page
   fits their data situation. Use "<data situation>: <question>" or toctree captions.
9. Major. (0a) leaves most of example-notebooks.md unaddressed (markdown-cell rules 190-202 incl.
   "on this draw" 197; concept table 207-216; situation arrow table 79-85; refutation row 244;
   review-probe sentence 261; anchor note 219; "do not run nox -s docs" 348; "do not edit shared
   files" 352-363). Also roadmap.md:832 (X69 "keep a table where content is parallel").
10. Minor. R6 rationale wrong: the narration test accepts a value within half a unit of the last
    written place (tutorial_semantics/__init__.py:269-274); rounder prose needs no reprint.
11. Minor. Test gaps: callbacks read markdown cell ids (sequential_pricing.py _MARKDOWN_IDS,
    "cap" rule 1368-1370; text graph fence in title, offers :184, pricing :222);
    twins_causal_inference.py:58-64 asserts the opener; ~350 in-prose "Step N" references; cell
    reorder needs a stored-output diff; prose ledger --update right before each merge.
12. Minor. Missing tells: "X, not Y" antithesis; bold lead-in labels; heavy backticking; "on this
    draw" repeated; the new skeleton itself can become a template tell.
13. Minor. Landmarks: point-treatment Step 7 ("what happens when a model is wrong", incl. "why not
    just a regression") belongs on the main path; msm "summary, not a fitted curve" is the page's
    failure mode (main path); collaborative "each treatment model"; heading levels for Go deeper.
14. Minor. Anchor links come from six notebooks, not five.
15. Minor. (0b) baselines of a, c, f, j go stale; record the (a2)/(i2) handover in X86 plan and
    TRACKER.

## Re-review of rev 2 (Opus 5.5 medium)

Verdict: APPROVE WITH CHANGES. All 15 findings resolved; 1.3 replacements and 4.3 line ranges
verified. Rev 2.1 adopts every remaining finding:

1. Major. The pilot's heading rename breaks collaborative-tmle's two anchor links
   (`collaborative-tmle.ipynb:1210`, `:1274`) while X86 (c) owns it. Have X86 (c) make them file
   links, or the pilot after (c) merges.
2. Major. (L) can run alongside the (a2)/(i2) follow-ups. Gate (L) on them; twins re-execution
   needs network.
3. Minor. Path is `src/cleverly/validation/_interpretation.py`.
4. Minor. Count numbered headings (`## 1. Setup`, twins); report dropdown words so content cannot
   hide in Details.
5. Minor. Keep the calibration-reading rule (example-notebooks.md:199) and the
   shared-infrastructure report list (352-366).
6. Minor. Section 6 leaves other docs pages without a reader; scope the first bullet; allow method
   names in headings where the page compares methods.
