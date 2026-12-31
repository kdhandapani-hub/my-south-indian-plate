# Project tooling decision

User-reported access, November 4, 2026: Replit, Mem0, Pinecone, Nebius Token Factory, LangSmith, Tavily, Toloka, Tendem, Fireworks AI, Keenable AI, Langfuse and ElevenLabs. Account balances, model entitlements and billing pages have not been inspected. The public cohort credits hub was inaccessible through the research tool; no credit amounts are assumed.

## Selected architecture

Browser -> application -> bounded interpretation/explanation model -> recipe lookup and deterministic comparison -> evidence checks -> response. Trace evaluation runs using synthetic/source-derived pilot inputs. Keep expected answers separate from model context.

| Role | Choice | Rationale |
|---|---|---|
| Model inference | Fireworks AI initially; configurable Nebius alternative | Existing Week 3 documentation shows a Fireworks integration. Select an actually available model after checking account access and a small pilot. Do not inherit old model names or pricing assumptions. |
| Tracing and evaluation | LangSmith | Fits Week 4 dataset, evaluator and experiment workflow and prior project experience. |
| Hosting | Replit after local validation and source reuse resolution | Retain the existing application source; adapt server, access and secrets configuration before hosting. No deployment has occurred. |
| Recipe data | Local versioned JSON | Five anchors do not justify a vector database. Store provenance and review status alongside records. |
| Calculation | Python | Nutrient arithmetic and constraints remain deterministic regardless of model output. |

Fireworks inference and LangSmith tracing are connected through the bounded [agent workflow](AGENT_WORKFLOW.md). The configured model is gpt-oss-120b after checking the account's live catalog. Browser trace content is omitted; source-pilot CLI capture is explicit. Live results are recorded in [validation](AGENT_VALIDATION.md). No hosting deployment or clinical validation has occurred.

## Defer

Pinecone until the reviewed evidence corpus makes semantic retrieval useful. Mem0 until there is a justified, explicit persistent-profile feature. Tavily may assist offline source discovery, while vetted snapshots supply runtime nutrition evidence. Use one evaluation platform for Week 4; Langfuse remains an alternative to LangSmith. Voice, additional agent platforms and labeling services are optional future work. A labeling marketplace does not by itself establish qualified clinical review.

## Credential setup when integration starts

Prepare provider configuration without secret values. Initial proposed names: FIREWORKS_API_KEY, MEAL_MODEL, LANGSMITH_API_KEY and LANGSMITH_PROJECT. Optional alternative: NEBIUS_API_KEY and NEBIUS_MODEL. Store actual keys in local environment configuration or Replit Secrets, never source code or chat. Confirm current endpoint/model availability before live calls. Do not automatically reuse or copy another week's secrets.

## References

- https://docs.fireworks.ai/getting-started/introduction
- https://github.com/nebius/token-factory-cookbook
- https://docs.langchain.com/langsmith/evaluation
- https://replit.com/help/answers/what-is-the-best-way-to-store-api-keys-securely-in-replit
