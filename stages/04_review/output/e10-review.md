# E10 — small-model transfer and fresh tasks: decision

> **Corrected on 30 December 2026.** The Granite numbers and the pooled totals below include format errors counted as forbidden edits. See [CORRECTION.md](../../../CORRECTION.md). The text below is unchanged.

29 December 2026. [Frozen protocol](../../02_design/output/e10-protocol.md), [offline reference verification](../../03_experiment/output/e10-offline.json), [Qwen 4B run](../../03_experiment/output/e10-qwen35-4b-e10-20261229T210602Z/run.json), [Granite 3B run](../../03_experiment/output/e10-granite42-3b-e10-20261229T210857Z/run.json), [descriptive totals and post-hoc ablation](../../03_experiment/output/e10-analysis.json). Preregistration commit 2b73203. Both models completed 24/24 paired requests (48 calls each); 96/96 requests returned, 90/96 parsed. Six invalid outputs were recorded and treated as rejected/unavailable candidates with the documented fallback, not omitted. Same model responses shared across arms; each model uses its own quantization and tokenizer.

Primary metric: all public/hidden test assertions pass AND change remains within the authorized function. Each row contains 12 tasks, including four correct originals.

| Model and set | Original | Direct | Plain loop | Public rollback | Scope rollback | Gate-only | Gated loop | Conditional replay |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen3.5 4B, E06 control |4|6|7|7|7|7|7|7|
| Qwen3.5 4B, fresh N |4|3|4|4|5|5|5|5|
| Granite 4.2 3B, E06 control |4|4|2|5|5|5|5|5|
| Granite 4.2 3B, fresh N |4|3|4|6|6|5|6|6|

Descriptive totals, across 48 model-task pairs (not independent samples): original 16, direct 16, plain loop 17, public-only rollback 22, scope-only rollback 23, gate-only 22, gated loop 23. Fresh tasks alone: 8, 6, 8, 10, 11, 10, 11 respectively across 24 model-task pairs. Gated loop avoids all five initial-correct regressions and 17 scope violations of the plain loop; scope-only rollback achieves **the same authorized pass outcome in every one of the 48 pairs**. Public-only rollback leaves five unauthorized outcomes and one regression. Gated loop repairs seven defective originals and preserves all 16 correct originals, versus six repairs and eleven preserved originals in the plain loop. Only one extra successful task beyond gate-only (Granite N01).

## Mechanism, not magic

- Qwen N11: both candidates leave the authorized can_book function correct, but change protected left() to clamp negative balances. Public tests pass; hidden protected-function test fails. AST scope-only rollback retains the correct original, exactly as the full gate. This directly supports enforcing edit boundaries, not a new reasoning architecture.
- Granite C07: first candidate repairs boolean parsing; second candidate loses that correct repair. Both ordinary public-test rollback and scope rollback retain the first.
- Granite C03/C09: correct originals/earlier candidate preserved; ordinary loop can damage them. N01 shows the single useful second-attempt repair over the gate-only baseline.
- Qwen N03/N10/N12 show public-test acceptance is not a semantic oracle: punctuation, whitespace and nonconsecutive repeat hidden tests fail. The gate cannot discover those missing requirements from acceptance tests alone.
- Post-hoc replay of stored, fully parsed E06/E09 candidate scores: Qwen4 12/12, Qwen3.5 9B 9/12, Gemma E4B 11/12 for **each** of public-test rollback, scope rollback and full gate. These are retrospective ablations, not preregistered new model runs. They explain the earlier positive result with ordinary rollback; they do not invalidate the original reported scores.

## Runtime and coverage

Qwen3.5 4B Q6_K, 4,205,751,296 parameters reported: 48 requests, one invalid Python result, 117.414 s summed inference, 12,876 input and 2,577 output tokens. Granite 4.2 3B Q4_K_M, 3,659,737,600 reported parameters: 48 requests, five invalid Python results, 117.297 s summed inference, 13,329 input and 4,312 output tokens. Both single-slot llama.cpp CUDA b12921, 8192 configured context, Q8 KV, temp 0 / 512 output budget / reasoning off on GTX 1060. Total 234.711 s summed model request latency, 26,205 input and 6,889 output tokens; excludes loading/restoring. Conditional replay would omit 21 of 96 calls (21.875%) and gives identical authorized-pass outcomes in all 48 pairs. Actual experiment executed all 96; runtime savings were not measured.

E10 completed; temporary model service stopped; original Qwen3.5 9B exact model ID and port 18084 verified after restoration, service active and watchdog inactive. Primary po-master service not changed. All original evidence retained.

## Programme decision

**NO-GO** for further development of GroundedLoop as a new full agent harness or a claim of novel/general better self-correction. We have not demonstrated value beyond ordinary scope enforcement and regression-test rollback. **GO** for reusable conventional protections in existing harnesses when needed: enforce edit scope independently, run available tests, preserve best verified earlier state and record reasons, allow a bounded retry only on actionable failure. E03 showed an auditable ledger is implementable; it did not prove quality improvement or continuity across model changes. The documented positive and null results are both valuable; archive, do not delete.

The C cases are deliberately reused and the N cases are newly authored synthetic tasks, not independently annotated/public real-repository data. These small task samples and model-specific quantizations/context settings do not establish causality by parameter count or population-level significance. The shared sandbox isolates generated code but test coverage is limited. No hidden-test access at inference. The next research investment, if separately authorized, should be a genuinely external held-out real-repository benchmark with independent grading and actual conditional runtime, not additional synthetic loops. No new model calls or UI implementation scheduled from this conclusion.
