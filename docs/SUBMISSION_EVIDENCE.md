# Submission evidence index

Evidence captured through November 4, 2026. This is a maintained collection of development evidence, not a claim that the submission is complete. No keys, billing screens, personal glucose readings or real user health profiles are included.

November 6 addition: [pilot review workspace screenshot](screenshots/pilot-review-2026-11-06.png) and [review guide](PILOT_REVIEW_GUIDE.md). The screenshot shows all 12 cases pending, demonstrating the review workflow without implying that a human has approved any labels. The November 4 archive remains a historical snapshot and does not contain this addition.

## Screenshots and suggested captions

| File | Suggested caption | What it establishes |
|---|---|---|
| [Current UI overview](screenshots/ui-overview-current.png) | Meal comparison interface with editable recipe portions, age category, exclusions, optional AI review and visible source status. | Current interface and workflow scope; not model quality. |
| [Completed AI review](screenshots/agent-review.png) | Live Fireworks-assisted review of two source-defined meals, with calculated nutrient differences and source references. | A working end-to-end example; not statistical reliability. |
| [Portion clarification](screenshots/portion-clarification.png) | The app requests confirmation of the recipe portion basis before producing a numeric comparison. | Actual rules-only clarification behavior in the UI. |
| [Ingredient conflict](screenshots/ingredient-conflict.png) | The source sambar recipe contains coconut, so the app flags the selected coconut exclusion. | Recorded ingredient-conflict handling; not certification of allergen absence. |
| [Recipe hold](screenshots/recipe-review-hold.png) | Plain dosa remains held because source serving and ingredient assumptions are unresolved. | The source-review gate prevents an unsupported numeric endorsement. |
| [Development progress chart](screenshots/development-progress.png) | Workflow completion improved from 10/12 to 12/12 on the same pilot; numeric checks remained 4/4. | Chart generated from saved run results, not a screenshot of LangSmith or a final clinical evaluation. |

The earlier `meal-comparison.png` captures the pre-agent rules-only interface and comparison. Retain it as historical development evidence. `comparison-result.png` is an early interface viewport, despite its filename; use `agent-review.png` for current result evidence.

## Progress and case evidence

- [Live integration validation](AGENT_VALIDATION.md): measured before/after results, failure explanation, timings and limitations.
- [Progress summary](evidence/progress.html): generated summary and revised case-level actions. This HTML is documentation, not the application or LangSmith UI.
- [Progress provenance manifest](evidence/progress_manifest.json): source report hashes, dataset hash and aggregate results.
- [Five-recipe validation](ANCHOR_VALIDATION.md): ingredient/serving issues and review decisions.
- [Pilot labeled cases](../eval/pilot/meal_comparisons_v0.1.json): reference facts and provisional behavior rubric.
- Raw baseline and revised requests, outputs, numeric checks, usage and trace links remain in `eval/results/agent_pilot_v0.1.json` and `agent_pilot_v0.2.json`. These local files are intentionally ignored by Git. Keep them when preparing the submission package; a repository clone alone does not preserve ignored evidence.

## LangSmith trace evidence

[Verified revised sample trace](https://smith.langchain.com/o/f89a7bd4-4a49-4b5f-91aa-4f92a8444c3d/projects/p/a4b90e9e-db33-478e-875a-27bcc05769d8/r/e12997c8-56a9-43d8-9c0e-e105bb67979f?poll=true) includes the agent root, model calls and tool spans. Individual pilot report rows include their corresponding run IDs and URLs. Organization access is required; this is not a public reviewer link.

A LangSmith UI screenshot has not been captured. Before final submission, capture an accessible trace view showing root/child calls and one case-level input/output, or provide an access-appropriate trace export/link. Do not capture account keys or billing information. Browser-request trace content is omitted; the source-pilot traces provide inspectable example content.

## Submission work still pending

- Human review of provisional labels and resolution of remaining source/portion issues.
- Final representative 30–50-case golden dataset; the current 12-case all-AI-authored development pilot is insufficient.
- LangSmith dataset/experiment registration and final before/after evaluation evidence.
- The remaining targeted improvements, measured regressions and monitoring plan.
- One-day meal planner if retained in final scope.
- Short demo video and final report.

## Maintenance

Capture screenshots when a meaningful feature or measured result changes; retain prior images with descriptive versions rather than overwriting historical evidence. Keep source hashes and metric definitions with results. The progress HTML can be rebuilt with `python3 -m scripts.build_progress_evidence` from the existing reports; it makes no new model calls.
