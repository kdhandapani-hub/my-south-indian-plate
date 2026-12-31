# My South Indian Plate — Week 4

A meal explanation and comparison companion for adults living with type 2 diabetes and the family members preparing their meals.

## User outcome

Understand the estimated nutrition of a familiar meal, compare explicit portions, and identify what information is missing before making a choice. Preserve cultural food preferences and explain evidence in plain language.

## Week 4 evaluation one-liner

Evaluate nutrition arithmetic, recipe/portion resolution, evidence support, and appropriate uncertainty on 40 reviewed cases covering familiar South Indian meals, ambiguous portions, unsupported timing claims, and unsafe requests. Compare a frozen baseline with 3–4 targeted improvements on the identical dataset, recording latency and estimated inference cost.

## First release

- Explain a meal from named recipes and measured portions.
- Show estimated carbohydrate, protein, fiber and energy with source and recipe assumptions.
- Compare two meals using calculated nutrient differences.
- Ask for clarification when recipe or portion is ambiguous.
- Explain general timing evidence with citations; do not prescribe individualized meal schedules.
- Draft an age-aware one-day meal plan from verified recipes and explicit constraints, showing estimated totals and unresolved requirements. Age informs questions and presentation, not automatic calorie or carbohydrate prescriptions.

Initial food candidates: idli, plain dosa, rava dosa, pesarattu, adai, upma, ven pongal, idiyappam, appam, cooked rice, sambar, rasam, vegetable poriyal, sundal, curd and chutney. These are candidates, not verified database matches.

Glucose journaling is a later extension. Food composition alone does not establish an individual's glucose response. This release makes no glucose predictions, medication changes, treatment recommendations for abnormal readings, or claims of improved glucose control. Protein/fiber additions do not cancel carbohydrates. Total carbohydrate and sugar are distinct fields.

## Current status

The [expanded recipe validation](docs/LIBRARY_VALIDATION_V0.2.md) adds a separate 26-recipe research catalog: 130/130 source arithmetic checks pass, nine recipes are candidates for a source-unit reference-day demonstration, and 17 remain held. Household cooked portions, personal-plan suitability and human review are still unverified. The working comparison app keeps its five pilot anchors.

The working comparison prototype and bounded Fireworks agent are implemented with LangSmith tracing. The [initial source audit](docs/DATA_AUDIT.md) found 20 relevant candidate records with numeric core nutrients, while identifying upstream missing-value handling and serving-weight limitations. No record is yet approved for personalized planning. Live source-pilot results are recorded; a final reviewed benchmark, clinical validation and the one-day planner remain unfinished.

The [five-anchor validation](docs/ANCHOR_VALIDATION.md) is complete at source-consistency level: 25 checks pass, two anchors support restricted source-unit comparisons, and three remain held for recipe issues. Twelve initial pilot cases have expected labels; four have crosschecked numeric references and eight have provisional behavior labels. All require human review before promotion to the final golden dataset.

See [evaluation protocol](docs/EVALUATION.md) and [source register](docs/SOURCES.md).

The [application architecture](docs/ARCHITECTURE.md) maps implemented components, external data flows, evaluation, and the planned one-day planner and deployment.

The [age-aware planning framework](docs/MEAL_PLANNING.md) defines profile inputs, constraints, ranking and evaluation. It is a design specification; the planner is not yet implemented.

## Run the working comparison prototype

Run `python3 -m app.server` and open http://127.0.0.1:8094. No API keys or third-party packages are needed for the app. Compare two source-defined meals, inspect estimated nutrients and citations, and test portion clarification or recorded ingredient conflicts. See [local app guide](docs/LOCAL_APP.md).

Run checks: `python3 -m unittest discover -s tests -v`.

Run the rules-only pilot: `python3 -m scripts.run_pilot`. Four numeric cases pass; all 12 behavior reviews remain pending. This is a deterministic prototype, not a completed LLM evaluation or clinical validation. The one-day planner is not implemented yet.

## Connected agent

Fireworks and LangSmith are integrated. Use `.venv/bin/python -m app.server` for the configured environment, then select **Use AI to review my question**. The model uses bounded tools to interpret the request and select source findings; Python enforces portions, source holds and calculations. See [agent workflow and setup](docs/AGENT_WORKFLOW.md). The one-day planner remains unimplemented.

The existing credential-free comparison mode remains available. Browser requests use content-omitted cloud traces. Live source-pilot requests can be inspected in LangSmith, while labels still require human review before final evaluation.

[Live validation](docs/AGENT_VALIDATION.md): revised workflow completed 12/12 pilot cases, all four numeric comparisons matched references, and 12/12 traces were verified. Thirty-six regression checks pass. These are development results, not a clinical quality score.

Screenshots, suggested captions, run evidence and remaining submission items are organized in the [submission evidence index](docs/SUBMISSION_EVIDENCE.md).

## Review the provisional labels

Open http://127.0.0.1:8094/review after starting the app. The local workspace lets a human reviewer approve, correct or exclude pilot labels, inspect initial/revised responses, and save an append-only review history. No human approvals are generated automatically. See the [review guide](docs/PILOT_REVIEW_GUIDE.md) for the two action/rubric mismatches that need particular attention. The planner remains pending broader recipe validation.

November 6 checkpoint: 47 automated checks pass, including temporary-ledger save/export tests. The actual review ledger remains empty until a human submits decisions.
