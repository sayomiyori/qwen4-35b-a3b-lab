# Agent loop results

Raw output of [`bench/agent_loop.py`](../agent_loop.py), one JSON line per attempt. Nothing here is hand-edited; the summary table in the main README is generated from these files by [`bench/agent_report.py`](../agent_report.py).

```bash
python bench/agent_report.py "bench/results/agent-*.jsonl" --csv bench/results/agent-runs.csv
```

| File | Run | Server |
| :--- | :--- | :--- |
| `agent-strata-pilot.jsonl` | 3 tasks, one per scenario, serial | Strata 3-card batch, `unbound-3gpu-mtp.json`, batch 32, ctx 32768, model `qwen4-35b-unbound-3gpu` |
| `agent-strata-p1.jsonl` | all 9 tasks, serial | same server, same session |
| `agent-strata-p4.jsonl` | all 9 tasks, 4 in flight | same server, same session |
| `strata-p1.summary.txt`, `strata-p4.summary.txt` | the loop's own summary block, copied verbatim | — |
| `agent-runs.csv` | flattening of the three JSONLs | generated |

## What these runs are not

- **Not clean-room.** The engine was also serving the machine owner's requests during the runs. Every figure here is a floor: another client's prompt can only take throughput away.
- **Not the requested comparison.** The plan was seppia on one card against vLLM with 24 slots. All three GPUs were occupied by the owner's 3-card batch when the harness was ready, so the runs below target that server instead. The seppia and vLLM arms are still to run.
- **Not statistically strong.** Nine tasks, one attempt each. One task flipping moves the success rate by 11 points.

## What is worth reading closely

`a3-parse-duration` failed in the serial run and passed at 4-way concurrency. Same prompt, same budget, `temperature=0`. Batch slot scheduling changes kernel shapes and therefore the sampled numerics, so a marginal solution can land on either side of the grader. That is a property of batched local inference, not a typo, and it is why the caveat above says "one attempt each".

The aggregate throughput did **not** improve with four streams: 249.2 tok/s serial against 131.0 tok/s at 4-way, while mean per-task wall clock went from 6.0 s to 22.1 s. Per-request decode fell from ~312 to ~55 tok/s, so four streams produced less total work per second than one. On this configuration concurrency bought latency, not throughput.
