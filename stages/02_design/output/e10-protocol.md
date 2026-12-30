# E10 — smaller-model transfer and fresh task holdout

Frozen before inference. User authorized further local small-model tests on 29 December. No deletion, cloud, downloads, or change to the po-master service.

## Question and decision rule
Does deterministic acceptance/rollback provide additional authorized test-pass success or preservation for smaller local models, and is another model call needed? Two models already on disk, Qwen3.5 4B Q6_K and Granite 4.2 3B Q4_K_M. Use the exact 12 E06 tasks as a transfer control, plus 12 newly authored tasks (N01–N12, 8 defective, 4 correct). Fresh means not used in earlier model experiments; these remain synthetic and are not independently annotated or a public benchmark. No aggregate population claim or size-only inference across different models/quantizations.

## Arms
- Original, first model attempt, ordinary second attempt after public-test feedback (identical E06 prompt).
- Public-test-only best-so-far rollback, scope-only best-so-far rollback, full scoped-public-test gate-only and gated two-attempt loop. All use the identical candidate pairs; no hidden tests in acceptance or feedback.
- Conditional replay: first attempt accepted by full gate => keep it without second use; otherwise try second. This is a counterfactual using the recorded pairs, not measured runtime savings.
- Primary metric: authorized pass (all public and hidden tests pass and protected functions unchanged). Secondary: test-only pass, initially-correct retention, gains/losses vs direct, number of invalid outputs, number of rejections, actual calls/tokens/time. Explicitly distinguish public-test-only from full scope gate. Report old and new sets separately, no pooling as independent observations.
- Freeze exact fixture/gold, reference runner and protocol hashes. Validate all references, original counts, sandbox and scope rules offline before starting. Report failures without treating incomplete pairs as valid or silently normalizing replies. No test rewriting after calls.
- Outcomes: if new tasks show no extra authorized passes vs simple rollback, recommend only ordinary scoped regression guard, not a new harness. If additional wins, identify exact cases and whether they arise from scope, tests, or second attempt. Do not claim general reasoning benefit. No new GUI or destructive cleanup. Stop after bounded 48 paired cases / 96 model requests.

## Execution
On po-stari sequentially, one temporary localhost-only llama-server on 18095, 8192 context, Q8 KV, one slot, deterministic temperature 0, 512 output tokens, reasoning off. Same existing CUDA build as E09 (b12921), model ID verified before each call; actual model metadata retained. Existing Qwen3.5 9B service temporarily stopped only after idle check; independent restore timer and trap, exact model restoration verified. Po-master orchestrates and scores; local jobs do not depend on po-mac. If readiness or runtime fails, record incomplete arm and continue other model only if safe. No concurrent GPU jobs.
