# Fireworks and LangSmith workflow

## Run locally

The project environment is `.venv`. Start with `.venv/bin/python -m app.server`, open http://127.0.0.1:8094, confirm reference portions, and select **Use AI to review my question**. Standard comparison still works without a provider call.

Keys are read from the ignored `.env.local` file. The app never returns them through its status API, model context or trace metadata. Keep that file private. `.env.example` documents supported names. Recreate dependencies with Python 3.12+ and `pip install -r requirements-agent.lock.txt` inside an isolated environment.

The initial Llama 3.3 model returned HTTP 404. The live authenticated Fireworks catalog included `accounts/fireworks/models/gpt-oss-120b`, which completed the source-example check. This is the configured model, not a claim of comparative model superiority. No other week's secrets were copied.

## Workflow

```mermaid
flowchart TD
  A[Selected meals and question] --> B[Validate input and preserve original constraints]
  B --> C[Fireworks selects a permitted tool]
  C --> D[Look up recipe evidence]
  D --> C
  C --> E[Review original meals in Python]
  E --> F[Check exclusions, source holds and portions; calculate permitted estimates]
  F --> G[Fireworks selects existing findings to highlight]
  G --> H[Render checked findings, numeric table and citations]
  C --> I[On error or budget limit: retain available source checks]
  I --> H
  B -.-> J[LangSmith root trace]
  C -.-> J
  E -.-> J
  G -.-> J
```

Tools: `lookup_recipe`, `review_meals`, `finish_review`. The model interprets the question, may add a stated dairy/coconut restriction, chooses evidence lookups, and prioritizes existing findings. It cannot modify selected portions, age, source-unit confirmation, nutrient records or recipe holds. Model-provided exclusions may be incorrect and therefore require evaluation. A second review cannot loosen the first interpretation.

Model-authored free prose is not rendered. Final explanations are selected source-checked findings with every warning retained. This intentionally bounded first agent is not a general medical chatbot or a personalized one-day planner. It is a custom Python tool loop; no LangGraph implementation is claimed.

Budgets: four model calls, eight tool calls, 75 seconds for the loop, and at most 20 seconds for any one provider request. No automatic provider retries. Token use is recorded where reported; unknown usage stays unknown. Dollar costs are unavailable until pricing/billing is reconciled. Tracing setup/read-back is measured separately from the inference-loop budget.

## Tracing and data boundaries

One root run per invocation has nested LLM/tool spans and prompt/agent/model/case metadata. UI invocations omit inputs/outputs except token usage and coarse outcomes; questions, age and exclusions are not placed in metadata. The browser cannot request full-content tracing.

The internal source-pilot CLI deliberately captures the existing AI-authored source-based cases so prompts, tool inputs and outputs can be inspected. Expected labels never enter the model request. Those pilot records do not represent real user health histories. No live personal glucose data or persistent health profile is implemented.

Tracing uses the LangSmith Python SDK with explicit RunTree instrumentation, including safe error codes. The SDK's legacy read helpers remain supported during their documented transition; verification waits for the root end time and all expected child end times. A submitted trace is not marked verified until read back. Trace delivery problems do not change a meal decision.

## Commands

- `.venv/bin/python -m scripts.agent_smoke --verify-trace`: one source-derived live request and trace read-back.
- `.venv/bin/python -m scripts.run_agent_pilot --verify-traces`: run all 12 development cases; save local outputs, numeric checks, usage and trace links.
- `.venv/bin/python -m unittest discover -s tests -v`: offline behavior/transport doubles plus local HTTP regression checks; no paid inference.

Reports are written under ignored `eval/results/`. The first pilot (`agent_pilot_v0.1.json`) retains the initial auto-tool-selection outcome. The revised pilot (`agent_pilot_v0.2.json`) uses required tool calls and exposes only `finish_review` after the Python review. Compare these on the identical case hash; do not replace the initial evidence with the rerun.

This release records traces and local evaluation output. A LangSmith dataset/experiment comparison has not yet been registered. Human-review the labels before preparing the frozen 40-case submission dataset. Twelve pilot cases remain AI-authored; the pilot does not meet the handout's final generated-case requirement by itself.

## References

- https://docs.fireworks.ai/guides/function-calling
- https://docs.fireworks.ai/api-reference/post-chatcompletions
- https://docs.langchain.com/langsmith/annotate-code
- https://docs.langchain.com/langsmith/mask-inputs-outputs
