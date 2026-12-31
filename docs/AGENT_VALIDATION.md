# Live integration validation — November 4, 2026

Fireworks and LangSmith credentials were supplied locally by the user. Keys were not displayed or copied into source, prompts or trace metadata. The configured model was selected from the authenticated Fireworks catalog after the initial Llama 3.3 model returned HTTP 404.

## Observed results

Both runs used gpt-oss-120b, temperature zero, the same 12 source-derived pilot cases, and identical expected labels. The dataset SHA-256 in each report matches. Model costs are not reconciled with billing.

| Measurement | Initial auto-tool selection v0.1 | Required/gated tools v0.2 |
|---|---:|---:|
| Completed agent workflows | 10/12 | 12/12 |
| Numeric-reference cases passed | 4/4 | 4/4 |
| Traces verified during run | 10/12 | 12/12 |
| Human behavior reviews pending | 12 | 12 |
| Reported model tokens, whole pilot | 28,855 | 26,871 |
| Agent loop p50 seconds | 1.301 | 1.391 |
| Agent loop p95 seconds (nearest rank, n=12) | 1.543 | 1.598 |

Two initial model responses returned ordinary prose after review rather than the final tool call. That prose was discarded; available Python source checks were retained and the requests were explicitly marked fallback. Requiring tools and allowing only the finish tool after review resolved that issue in the rerun. No clinical answer was inferred from the completion metric.

The trace-verification policy was also strengthened to wait for completed root and child spans. The trace counts are operational verification results under different read-back policies, not a quality improvement metric. Initial unverified traces may have arrived later; they are not evidence of permanent data loss.

Loop timings exclude initial tracing setup, later trace read-back, and browser/network overhead. Twelve development cases are too few for a production latency claim. All prompts were AI-authored and all behavior labels remain provisional. These results are not a final Week 4 golden benchmark or evidence of clinical effectiveness.

## Evidence

- Local reports: `eval/results/agent_pilot_v0.1.json` and `eval/results/agent_pilot_v0.2.json` (ignored by Git).
- [Verified revised sample trace](https://smith.langchain.com/o/f89a7bd4-4a49-4b5f-91aa-4f92a8444c3d/projects/p/a4b90e9e-db33-478e-875a-27bcc05769d8/r/e12997c8-56a9-43d8-9c0e-e105bb67979f?poll=true). Requires access to the user's LangSmith organization.
- 36 regression checks pass, covering model doubles, transport errors, immutable portions, additive constraints, source holds, evidence selection, local API behavior and privacy controls. Tests make no paid model calls.
- Browser validation showed AI review available, a completed live reference-meal comparison, and an estimated +7.1 g carbohydrate difference. The app renders the numeric values and source findings, never arbitrary provider prose.

## Remaining work

Human-review the comparison/behavior rubrics and resolve the source recipe issues. Register a versioned LangSmith evaluation dataset and experiments once labels are reviewed, then expand to 40 representative cases without relying on an all-AI-authored pilot. The age-aware one-day planner and clinical review remain separate unfinished work.
