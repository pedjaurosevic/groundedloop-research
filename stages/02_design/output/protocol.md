# E00/E01/E02 — small experiments
E00: deterministic gate conformance. Each fixture supplies an initial draft, proposed revision, trusted source metadata and independent expected policy decision. Gate accepts only matching entity, field, approved source identifier, current revision and unambiguous observed value; a different candidate must match that value exactly. This is a deliberately narrow, synthetic trusted-data model, not general semantic evidence verification. A trusted but incorrect source remains a failure mode.

E01: paired live revision pilot. Use eight fixed draft/critique cases (first eight fixtures, predetermined). One model call per case receives exactly the same draft, critic feedback and evidence as the gate. Compare its candidate against (a) unchanged draft and (b) evidence-gated candidate. Gate does not read the oracle value. Score exact matches and correct→wrong / wrong→correct, unresolved separately; parse failures counted and retained. Same candidate controls compute, but does not compare all possible prompting methods. Do not infer general performance from eight synthetic cases. Model must be verified on port 18083 and slot idle; max 96 tokens/call, sequential, stop if any other work or model switch. Record partial runs clearly; continue only with same model.

E02: later end-to-end evaluation: use actual model-generated answers and independent critic on 20–40 held-out code/document tasks, with tool evidence and equal-compute self-critique control. Compare correction quality, degradation, latency and tokens. Predeclare dataset and scoring before running. Pending design review.

E03: later persistence/restart experiment: evidence-driven correction survives restart and model swap without converting unsupported belief into fact. Pending.

Advance only after E00 infrastructure passes and E01 result is reviewed. No claims of novelty or cloud transfer from these pilots.
