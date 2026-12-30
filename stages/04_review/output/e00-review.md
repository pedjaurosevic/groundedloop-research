# E00 — deterministic policy review (2026-12-29)

12/12 manually specified expected policy cases passed. Without gating, the fixed candidate would repair six initially incorrect drafts but degrade four originally correct drafts. The gate admitted three repairs and degraded none. Exact answer counts: unchanged draft 5/12, supplied candidate 7/12, gated candidate 8/12, with seven unresolved cases. These are constructed examples: not a model benchmark, not a performance estimate, not proof of novelty. Synthetic evidence deliberately contains the trusted fact in some cases. Abstention keeps an existing draft but does not certify correctness.

The result establishes only that the initial software policy obeys its toy contract. We must next see whether a real model provides useful candidates under matched evidence and whether the gate reduces harmful revisions without excessive missed repairs. Compare also a simple oracle/structured lookup as a non-LLM control in this toy domain; for broader tasks, independent tests and source verification become central.

E01 was not started because the only inference slot on po-master:18083 was processing an existing request. Latest observed model Qwen4-35B-A3B-UD-IQ2_S-LoRA, 524288 context. No service changes, no GPU work. The prepared live command should be run only when idle, one call at a time. No claim of benefit until real model output exists.

[Related work](../../01_question/output/related-work.md).
