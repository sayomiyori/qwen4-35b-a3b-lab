# Machine-readable benchmarks

`results.json` is a copy of every figure published in [the README](../README.md) and [`docs/`](../docs), keyed so a script or an assistant can read it without parsing Markdown tables.

Two rules it follows:

1. **No number without its conditions.** Each record carries engine, engine version, weights, drafter, KV type, context window, workload and prompt. A bare `decode_tps` is not comparable to anything.
2. **No number without a source.** `source` points at the section of the repo where the run is documented; `runs` says how many repetitions back it.

```bash
# every single-card result above 500 tok/s
jq '.results[] | select(.gpu_count == 1 and .decode_tps > 500)' benchmarks/results.json

# aggregate batch runs and their per-stream rate
jq '.results[] | select(.aggregate == true) | {id, decode_tps, per_stream_tps}' benchmarks/results.json
```

Fields where the source publishes a range use a two-element array; a `null` means *not measured*, never *zero*. `verified: false` would mark a third-party claim — the claims this repo checked and did not reproduce are in `claims_reviewed_not_reproduced` instead, next to what was measured locally.

This file is a convenience layer, not the primary record. If the two ever disagree, [`docs/stages.md`](../docs/stages.md) wins, and the discrepancy is a bug worth reporting.
