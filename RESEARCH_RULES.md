# Research rules
- GroundedLoop is an evidence-gated correction protocol, not a claim of subjective consciousness.
- Hypothesis: independently supported criticism can improve accuracy without degrading correct drafts. A model's confidence, agreement or disagreement is not evidence.
- KEEP (verified draft supported), REVISE (evidence supports proposed different value), UNRESOLVED (insufficient or conflicting evidence; retain draft explicitly unverified). Preserve correct content; never silently upgrade uncertainty to fact.
- Define the task, oracle, controls and measures before execution; distinguish a deterministic policy test from model capability and end-to-end results.
- Compare paired cases, include false criticism of correct answers, valid criticism of wrong answers, missing evidence, stale evidence, wrong entity and contradictory evidence. Measure degradation, repair, overall accuracy, unresolved rate, throughput/latency/tokens. Match model, prompts, budgets, and tool access across relevant controls. Report sample sizes and limitations.
- Preserve original inputs, exact prompts, model ID, timestamps, outputs, errors and scoring. Never silently drop failed cases. Do not store hidden model reasoning.
- Live work on po-master: check /v1/models and /slots first and before each call, stop if busy or endpoint/model changes. No service restart, GPU switching, or concurrent inference. Keep first live pilot at 8 calls or fewer, max 96 output tokens each; no cloud requests.
- No private Resident transcript or credentials in public artifacts. Prior project sources are read-only. No public upload.
