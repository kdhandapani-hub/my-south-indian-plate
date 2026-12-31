# Local meal-comparison prototype

Update: the optional [Fireworks/LangSmith agent workflow](AGENT_WORKFLOW.md) is implemented. Use `.venv/bin/python -m app.server` and select **Use AI to review my question**. The rules-only descriptions below refer to standard comparison mode. AI review sends selected meals and the question to Fireworks; browser cloud traces omit content. The original local comparison remains available without inference.

## Start

From the Week-4 folder run `python3 -m app.server`, then open http://127.0.0.1:8094. Python 3.9+ is sufficient; the running app has no third-party package or API-key requirement. Stop with Ctrl+C. Optional port: `python3 -m app.server --port 8095`.

## Try it

The initial example compares two source idli units plus half a source bowl of sambar with three source idli units plus the same sambar. Confirm the source-unit basis and select Compare the meals. The carbohydrate difference should display as +7.1 g.

Uncheck the portion confirmation to see clarification. Select Coconut under exclusions to see the known sambar conflict. Choose Plain dosa to see why that source record is held. Changing only adult age category preserves the nutrition arithmetic. For 60+, the response offers questions about appetite, chewing and preparation support.

You can add/remove foods, change counts, and inspect the source notes for all five recipes. Input changes hide stale results until you compare again. Questions are checked against a small deterministic set of source and uncertainty rules; the app is not an open-ended conversational agent. Nutrient arithmetic and policy responses run without a model. Unknown clinical questions are not comprehensively classified by these limited rules, so this remains a local research tool, not a medical advice interface.

## Pilot run

Run `python3 -m scripts.run_pilot` to save `eval/results/rules_baseline_v0.1.json`. Results include complete requests and responses, source references, local function timing, engine/dataset hashes and review fields. Generated reports remain ignored by Git because later inputs could contain health context.

The first run passed all four numeric cases. All 12 outputs still require human behavior review. Action-name equality is a debugging signal only; it does not establish that a response satisfies its rubric. MC005 deliberately exposes a rubric/precedence question: the source-hold rule may fire before general portion clarification. Resolve and document human-approved precedence before freezing the final dataset, rather than tuning to a provisional action string.

No LLM/judge has run, so inference tokens and inference cost are zero for this rules-only run. This excludes hardware and reviewer time. Function timings exclude browser/network and are not production latency measurements. These results must not be presented as a clinical success rate or final Week 4 agent evaluation.

## Privacy and access

The server binds to this computer's loopback address, checks the Host header and blocks cross-origin browser submissions. It writes no meal questions or profiles. The browser does not use localStorage. Recipe links lead to the public source repository when clicked. There are no external fonts, analytics, remote model calls or application accounts. The evaluation command separately saves its synthetic pilot requests locally.

## Verification

Run `python3 -m unittest discover -s tests -v`. Twenty-one automated checks cover arithmetic, invalid input, unknown recipes, ingredient conflicts, source holds, portion confirmation, age invariance, pilot-reference integrity, HTTP responses and local access restrictions. The HTTP checks temporarily bind a loopback port. Browser checks verified loading, a confirmed nutrient comparison, and the coconut-conflict flow. A narrow-screen screenshot confirmed the stacked layout and legible table.

## Remaining work

Human-review the pilot behavior labels, resolve recipe holds and portion definitions, and assemble the final reviewed dataset. Then integrate a selected LLM for interpretation/explanation around the tested calculations and evaluate baseline-to-improved performance. The age-aware one-day planner remains a later feature; this release is the meal-comparison foundation.
