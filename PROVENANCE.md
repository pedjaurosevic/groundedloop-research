# Provenance

The experiments ran on 29 December 2026 in a private git repository. This is a selected copy. The history below comes from that repository, with times in CET. It is my own record and has no independent timestamp. "Preregister" means that the protocol was committed before the run.

The files `e06-offline.json` and `e10-offline.json` hold SHA-256 hashes of the protocol, tasks, hidden tests and runner. They were written before the model runs, and the files here still match them.

## Not included

- Raw command-line agent traces from E04, E04b, E05, E07, E07b and E08. They contain local paths and internal prompts of third-party tools. Their protocols, tasks and reviews are included, but those results cannot be recomputed from this copy.
- Working notes, setup checks, and scripts and logs for starting and stopping models.

Machine names in the files: `master` ran Qwen4 35B-A3B (RTX 3060), `stari` ran the other models (GTX 1060).

## Original commits

| Commit | Time | Message |
|---|---|---|
| `28bfad1` | 2026-12-29 16:13 | M0: preserve initial ICM workspace and pilot results |
| `1474509` | 2026-12-29 16:14 | Preregister E02a document correction pilot and offline checks |
| `beca791` | 2026-12-29 16:16 | Record E02a run, parser failure and post-hoc diagnostics |
| `ad93cce` | 2026-12-29 16:17 | Preregister natural-text provenance shield diagnostic |
| `306249f` | 2026-12-29 16:18 | Record E02n natural-text scope enforcement results |
| `addd9b4` | 2026-12-29 16:28 | Preregister twenty-case temporal document update study |
| `2a7334a` | 2026-12-29 16:29 | Define E03 single-writer replayable correction ledger |
| `8401bcc` | 2026-12-29 16:30 | Record E02b full pipeline and E03 initial ledger conformance |
| `30dda16` | 2026-12-29 16:30 | Test late evidence conflicts and stale source revival |
| `c0d6668` | 2026-12-29 16:31 | Complete initial research review and v3 ledger conformance |
| `3974c3b` | 2026-12-29 16:50 | Preregister E04 CLI harness transfer and record compatibility checks |
| `3a1004d` | 2026-12-29 16:52 | Record E04 initial paired CLI run and adapter cleanup failure |
| `095d406` | 2026-12-29 16:54 | Review CLI transfer smoke and preserve cleanup retry |
| `3abb39c` | 2026-12-29 16:55 | Preregister E04b actual file tool comparison |
| `1181b6b` | 2026-12-29 16:58 | Record E04b verified file tool comparison and limitations |
| `102675c` | 2026-12-29 17:15 | Preregister cloud Codex same-fixture comparison |
| `840f20b` | 2026-12-29 17:18 | Record large Codex subscription model transfer result |
| `e06a04c` | 2026-12-29 17:38 | Preregister E06 held-out executable repair cases |
| `4806427` | 2026-12-29 17:38 | Freeze isolated E06 evaluator and offline validation |
| `46f4daf` | 2026-12-29 17:41 | Record E06 executable repair evidence and limitations |
| `08391e2` | 2026-12-29 17:54 | Preregister E07 multi-file CLI repair and validate isolation |
| `ad605a4` | 2026-12-29 18:06 | Preregister bounded supplemental Codex protocol |
| `a1b63c6` | 2026-12-29 18:08 | Preregister E08 independent fixture set and conditional stopping control |
| `db20a7c` | 2026-12-29 18:09 | Record E07 and bounded Codex partial results without hiding failures |
| `f141744` | 2026-12-29 18:09 | Add bounded autonomous E08 supervisor and report generation |
| `f452837` | 2026-12-29 18:14 | Record autonomous E08 conditional replay |
| `5f58b64` | 2026-12-29 21:52 | Preregister E09 Gemma E4B model-transfer experiment |
| `8ffb240` | 2026-12-29 21:52 | Add bounded E09 temporary-model supervisor and independent restore timer |
| `4cc9ba2` | 2026-12-29 21:55 | Record E09 Gemma model-transfer null result and verified Qwen restoration |
| `2b73203` | 2026-12-29 22:05 | Preregister E10 smaller-model transfer and fresh held-out tasks |
| `f743dfd` | 2026-12-29 22:12 | Record E10 small-model results and narrow no-go decision |
