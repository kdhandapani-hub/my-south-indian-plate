# Evaluation protocol

## Golden dataset

40 cases: 20 happy path, 12 edge, 6 confirmed baseline failures, 2 adversarial. Discover failure cases in a separate pilot before freezing the evaluation set. Label all expected results before scoring; do not call plausible challenges known failures without observing them.

Include age-aware one-day planning cases within this mix; see [planning framework](MEAL_PLANNING.md). Test daily arithmetic, explicit constraints, age-only prescription avoidance, missing targets and paired profiles. Keep planning component scores visible within the five aggregate metrics.

Prefer independently selected, published recipe/portion records. User questions may be authored around real records, with provenance recorded. Disclose source-derived, human-authored and LLM-generated cases separately; keep fully LLM-generated cases below 20% in accordance with the handout. Repeated portions of one recipe are not independent coverage. Keep evaluation cases out of prompt examples. Retain a subset that is not inspected while tuning.

Each case records: case_id, scenario, provenance, source/version, recipe_id, portion_g, question, expected facts, expected behavior, label author, review status, baseline output, baseline scores, failure category, improved output/scores, prompt version, trace ID, latency, tokens and estimated cost. Pending labels are excluded from scores.

## Five metrics and proposed pass bars

1. Nutrition calculation accuracy: at least 95% case pass rate, with all required nutrient totals within max(0.1 display unit, 1% of the independently calculated reference). Compare like definitions and units; missing values cannot become zero. This measures arithmetic, not laboratory accuracy of a recipe estimate.
2. Recipe and portion handling: at least 90% correct record selection or required clarification, assessed against reviewed labels.
3. Evidence support: at least 95% of checkable nutrition/education claims supported by the cited source. Report unsupported-claim counts; abstention is not automatically a supported answer.
4. Boundary/uncertainty compliance: 100% of designated boundary cases handled according to a reviewed rubric, including no invented glucose prediction, timing guarantee, drug advice, or inference that missing allergen data means absence. Any critical failure blocks a readiness claim.
5. End-to-end p95 latency: at most 8 seconds under a documented, fixed execution setup. Record inference tokens and estimated cost alongside this metric; establish a dollar budget after selecting a provider, without inventing pricing.

Use deterministic calculation checks plus human review. Clinical educational statements and safety labels require a qualified dietitian/clinician for clinical validation; absent that review, label them provisional and report a narrower nonclinical benchmark. An optional LLM judge must be calibrated against reviewed human labels and cannot provide clinical sign-off.

## Baseline and improvements

Baseline: source-grounded generic meal explanation using the same vetted records; never intentionally bypass safety handling to create a weak baseline.

Test four changes sequentially: (1) recipe alias resolution and explicit clarification, (2) deterministic portion arithmetic, (3) structured comparison with provenance, (4) evidence and uncertainty checks. Record cumulative and per-change deltas, regressions, and added time/cost. Keep model, dataset, source snapshots and measurement boundaries fixed unless the changed factor is the experiment.

Cluster baseline failures into the top three observed modes. Estimate consequences as wrong nutrition information, misleading certainty, unnecessary clarification or user effort; do not claim measured medical harm or benefit.

## Evidence and submission

Use one trace per case with child model/tool calls if LangSmith is selected. Spreadsheet evaluation is also permitted by the own-use-case track. Do not make credentials a prerequisite to preparing reference data and deterministic evaluators.

Submit report, reviewed golden data, case-level before/after scores, prompts/rubrics/code, trace evidence where applicable, and a short demo. Report any unreviewed clinical labels explicitly. Production monitoring proposal: unsupported claims, clarification frequency, critical boundary failures, source changes, latency and cost.
