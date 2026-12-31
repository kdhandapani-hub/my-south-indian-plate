# My South Indian Plate — application architecture

This document separates the implemented local comparison/review app from the proposed one-day meal planner. It is based on the current code; planned components are not claimed as complete.

## Architecture decision

Use one modular Python application with a browser interface, a versioned recipe library, deterministic nutrition/constraint tools, a bounded Fireworks tool agent, and LangSmith tracing. Keep the planner in this same application when implemented. The current five-record library does not require a vector database or multiple specialist agents.

## System view

```mermaid
flowchart TB
  U[Adult user or family meal preparer] --> UI[Meal comparison interface]
  H[Human project reviewer] --> RUI[Pilot review interface]
  subgraph APP[Local Python application — implemented]
    API[Input validation and API routes]
    AG[Bounded agent controller]
    TOOL[Recipe lookup and Python comparison tools]
    OUT[Checked result renderer]
    REV[Review history and export service]
    API --> AG
    API --> TOOL
    AG --> TOOL
    TOOL --> OUT
  end
  UI --> API
  OUT --> UI
  RUI --> REV
  AG <--> FW[Fireworks model API]
  TOOL <--> DATA[Versioned local recipe JSON and source metadata]
  AG -. model/tool traces .-> LS[LangSmith]
  REV <--> LEDGER[Local append-only review events]
  RUNS[Saved pilot outputs and expected labels] --> REV
  subgraph NEXT[Planned extension]
    PROFILE[Planning profile and explicit targets]
    PLAN[Candidate meal builder and ranking]
    CHECK[Whole-day constraint and nutrition checks]
    PROFILE --> PLAN --> CHECK
  end
  UI -. future planning form .-> PROFILE
  PLAN -. eligible records only .-> DATA
  CHECK -. reuse arithmetic and source gates .-> TOOL
  CHECK -. future daily menu and alternatives .-> UI
```

## Implemented components

| Component | Responsibility | Code |
|---|---|---|
| Browser interface | Two meals, reference quantities, age category, dairy/coconut exclusions, optional AI question, sources and results | `app/static/index.html`, `app/static/app.js`, `app/static/style.css` |
| Local API | Serve UI, validate requests, restrict local Host/origin, dispatch comparison, agent and review requests | `app/server.py` |
| Recipe catalog | Source-unit nutrient estimates, ingredients, provenance, source limitations and use status | `data/anchors/recipes_v0.1.json` |
| Deterministic comparison | Validate quantities, preserve original inputs, identify recorded conflicts, hold unresolved recipes, calculate permitted nutrient totals/differences | `app/compare.py`; generic gram arithmetic in `app/nutrition.py` |
| Agent controller | Bounded model/tool loop; additive interpretation; validated tool arguments; evidence selection; explicit fallback | `app/agent.py` |
| Inference adapter | Fireworks HTTPS requests, required tool selection, timeout and sanitized error handling | `app/fireworks.py` |
| Tracing | Explicit root/model/tool spans, content omission for browser requests, full-content capture only for internal source pilot, trace read-back | `app/tracing.py` |
| Configuration | Literal local environment loading; keys excluded from status output and model context | `app/settings.py`, ignored `.env.local` |
| Human review | Review proposed labels and saved responses independently, preserve original records, store review events and source/run hashes | `app/reviews.py`, `app/static/review.html`, `app/static/review.js` |
| Evaluation commands | Rules baseline, live agent pilot, numeric reference checks, reviewed-label export | `scripts/run_pilot.py`, `scripts/run_agent_pilot.py`, `scripts/export_reviewed_pilot.py` |

## Current request flow

1. The user selects meals and quantities. Reference-unit confirmation is explicit. The browser calls `/api/compare` for local comparison or `/api/agent` when AI review is selected.
2. Python validates the original request before any model call. It preserves user-selected foods, quantities, exclusions, age category and confirmation.
3. The agent receives the request and the small recipe index. It can call `lookup_recipe` to inspect source metadata and `review_meals` to apply the calculator/checks. It may infer an additional stated dairy/coconut exclusion or a more restrictive question intent; interpretation accuracy still requires evaluation.
4. The Python review determines the result: comparison, clarification, ingredient conflict, source hold, missing field or unsupported request. Held recipes cannot be made eligible by the model. Numbers appear only when this path permits them.
5. After review, the only advertised tool is `finish_review`. The model chooses indices of existing findings to highlight. All other findings and warnings remain visible. Arbitrary provider prose is not displayed.
6. The interface renders calculated totals, differences, checked findings and source references. LangSmith receives the permitted trace data independently of the result.

The controller is a custom Python tool loop, not LangGraph. Limits are four model calls, eight tool calls and a 75-second loop budget, with at most 20 seconds for an individual provider call and no automatic provider retries. Tracing setup/read-back is outside that loop budget.

## Recipe and portion contract

Each record needs a stable recipe ID, exact variant, nutrient definitions/units, portion basis, source location/version, ingredient metadata, unresolved flags and review status. Missing nutrients remain unknown in our arithmetic; upstream missing-to-zero processing is disclosed as a source limitation.

Current idli and sambar records allow restricted source-unit arithmetic. Dosa, rasam and pesarattu remain held. None is approved for personalized meal planning. Summed ingredient mass is not a measured cooked portion; the application must not convert it into a household serving weight without evidence.

For the future planner, promote records through explicit states such as candidate, source-checked, portion-verified and planning-eligible. Define the evidence required for each state. A successful arithmetic check alone cannot promote a record to planning-eligible or establish allergen absence.

## Planned one-day planner

The planner will be a deterministic service with model-assisted interpretation and explanation, reusing the existing data and checks.

1. Collect adult age category, preferences, ingredient exclusions, desired meal windows, practical cooking constraints and any existing care-team targets with units and provenance. Ask only for inputs actually used. Do not infer calorie/carbohydrate targets from age alone.
2. Confirm enough planning-eligible recipes and portion evidence exist. Return clarification or a limited draft when coverage is inadequate; do not fill gaps with invented nutrient values.
3. Filter recipes against explicit hard constraints. Unknown required information produces an unresolved constraint, not a pass.
4. Build a bounded set of breakfast/lunch/dinner combinations with allowed portion choices. Rank eligible combinations by user preferences and variety. Price or preparation-effort ranking requires those data to exist.
5. Calculate meal/day totals and check supplied targets in Python. If constraints conflict, return no feasible plan with reasons rather than silently relaxing them.
6. Offer a draft and alternatives with sources, portion assumptions, assessed constraints and unknowns. Swaps trigger a complete recalculation.

Proposed output states: `draft`, `needs_clarification`, `professional_review_needed`, `no_feasible_plan`. The design does not include glucose forecasting, medication changes, photo estimation or a claim of clinical effectiveness. General timing education must use reviewed evidence; the current app does not have a broad clinical-guidance retrieval service.

## Data storage and external services

| Data | Current location | Handling |
|---|---|---|
| Recipe reference extract | Versioned local JSON | Source reuse terms remain unresolved for publication |
| Draft questions/rubrics | `eval/pilot/` | AI-authored origin retained after human label review |
| Pilot outputs/trace links | Ignored `eval/results/` | Local development evidence |
| Review decisions | Ignored `eval/reviews/` | Append-only events; reviewer identity is self-reported |
| Keys | Ignored `.env.local` or process environment | Server only; never part of browser API responses |
| Interactive request | In-memory request handling | No persistent user health profile or conversation memory |
| Fireworks request | External model API | Selected only by the optional AI-review path |
| Browser trace | LangSmith | Meal/question content omitted; retains coarse outcomes and numeric usage |
| Internal source-pilot trace | LangSmith | Captures inspectable source-derived prompts/tool evidence intentionally |

Persistent profiles, glucose journals, Mem0, Pinecone and a hosted user database are not implemented. Add them only for a concrete use case with a defined data lifecycle.

## Human review and evaluation architecture

Keep inference inputs, expected labels, output scores and source records separate. The model never receives expected answers. A reviewer can approve/correct/exclude labels and independently score saved responses. Reviews record dataset hashes and response-report hashes; changed references require rechecking. Clinical approval remains false in this project-review workflow.

The existing 12-case pilot supports development, not final submission claims. A reviewed 30–50-case dataset, human-calibrated behavior/evidence rubric, versioned LangSmith dataset/experiments, and measured effects of 3–4 targeted changes remain to be completed. Automated arithmetic passes and workflow completion are distinct metrics.

## Failure behavior

- Invalid input returns an actionable validation error.
- Unconfirmed real-world portions or unresolved sources return clarification/hold results rather than assumed precise nutrition.
- Malformed/unknown model tools cannot execute arbitrary actions.
- Provider failure, prose instead of tools or a budget limit returns a labeled fallback retaining available source checks. A completed restrictive review is not loosened by failure.
- Tracing delivery/read-back failure is reported separately and does not change the meal calculation.
- Corrupt review files are reported; stale references cannot be silently approved or scored.

These are implemented controls with finite coverage, not proof that every medical request or dietary risk is correctly classified.

## Deployment architecture

**Current:** browser and loopback-only Python standard-library server on the user's computer. No application login; Host/origin restrictions are local access controls, not user authentication.

**Proposed shared demo:** Replit hosts the frontend and a production-capable Python application server with environment-managed keys. Before hosting: replace the local development server, define allowed origins, add access control and reviewer roles, set request/concurrency/cost limits, and move writable review history to durable storage. Keep source data publication pending reuse resolution. Choose SQLite for a genuinely single-instance durable deployment or a managed relational database for multiple workers/instances; neither hosted configuration is implemented.

## Implementation order

1. Complete human pilot review and improve clarification language.
2. Expand portion-verified recipe coverage with a documented eligibility checklist.
3. Build the one-day candidate/constraint engine and explicit target handling.
4. Add its interface and bounded agent tools, then evaluate against reviewed planning cases.
5. Register the frozen LangSmith dataset/experiments and assemble the submission evidence.
6. Prepare a restricted hosted demo after the data and access requirements are resolved.
