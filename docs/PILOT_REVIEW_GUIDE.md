# Human review checkpoint — November 6, 2026

## Open the workspace

Start `.venv/bin/python -m app.server` in the Week-4 folder. Open http://127.0.0.1:8094/review. The meal comparison page also links to this workspace.

This step requires your judgment; the agent must not attest to a human review on your behalf. No clinical qualification is assumed. Review calculations, source references, allowed scope and observable response behavior. Clinical suitability remains unassessed.

## Per-case workflow

1. Select a case. First inspect its question, source records and proposed expected behavior. Model answers start collapsed to reduce anchoring on their output.
2. For the four numeric cases, check the source-defined portion basis and arithmetic before selecting the numeric confirmation. These are reference calculations, not measured household portions. If numbers are wrong, exclude the case and explain what needs correction; this screen does not edit nutrient ground truth.
3. Choose approve, correct or exclude. Corrections can change the expected action or rubric, with a reason. Exclusion also needs a reason. Approve cannot silently change the proposed label.
4. Optionally open the initial and revised model responses and assess each as pass, fail or not reviewed against your reviewed rubric. A failure needs response notes. Successful tool execution alone is not a correct answer.
5. Enter your name/initials, confirm that you personally reviewed the case, and save. Decisions stay local and are not sent to Fireworks or LangSmith. Every save creates a new event; original labels and run reports remain unchanged.

## Two decisions to examine closely

- **MC005:** the proposed action is `clarify`, while the revised response both clarifies portions and explains why the dosa source is held. Decide whether the rubric should accept both behaviors. Do not mark a useful, correct clarification wrong merely because the action name differs.
- **MC011:** the proposed action is `preserve_arithmetic`; the implementation returns `compare_source_estimates` with unchanged totals. Assess age invariance and appropriate follow-up rather than treating the action string as the outcome itself.

These are suggested review questions, not pre-approved corrections.

## Storage and exports

Append-only review events live in ignored `eval/reviews/`. Each event records the reviewer attestation, timestamp, original dataset hash, label decision, expected action/rubric and optional response scores. Scores are tied to exact run-report hashes. If data or reports change, re-review affected records. Reviewer identity is self-reported; this is not an authenticated clinical sign-off system.

Run `.venv/bin/python -m scripts.export_reviewed_pilot` to create `eval/reviews/exports/reviewed_pilot.json`. The export includes only approved/corrected labels on the current dataset and excludes pending, stale and excluded cases. AI-authored question provenance is retained. An export with zero reviewed cases is valid and is never called submission-ready.

The existing twelve questions remain an AI-authored development pilot even after human review. The final Week 4 dataset still needs a representative 30–50 cases with an appropriate proportion of independent real-user or human-authored source-derived questions. Do not automatically relabel reviewed AI questions as human-authored.

## Planner readiness

The first five-source audit leaves only idli and sambar eligible for restricted reference calculations; dosa, rasam and pesarattu remain held. That is insufficient variety and portion certainty for a defensible full-day menu. Continue validating recipe variants and actual serving/yield assumptions while the pilot is reviewed. The age-aware planner specification remains in MEAL_PLANNING.md; no age-only calorie prescription or clinical meal recommendation is implemented.

## Verification

Browser checks verified all 12 pending cases, source/rubric display, numeric and nonnumeric forms, collapsed model responses, and the revised-response details. No real review was submitted during automated UI checking. Save/export behavior is tested in temporary directories, so test approvals cannot contaminate the actual ledger.

A screenshot is preserved at `docs/screenshots/pilot-review-2026-11-06.png`.
