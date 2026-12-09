# Agent loop results

Raw output of [`bench/agent_loop.py`](../agent_loop.py), one JSON line per attempt. Nothing here is hand-edited; the summary table in the main README is generated from these files by [`bench/agent_report.py`](../agent_report.py).

```bash
python bench/agent_report.py "bench/results/agent-*.jsonl" --csv bench/results/agent-runs.csv
```

## Runs

| File | Run | Server configuration |
| :--- | :--- | :--- |
| `agent-seppia-p1.jsonl` | 9 tasks, serial | **seppia on one RTX 3090** (GPU 0), Unbound v1.1 `IQ4_XS` + `DFlash2`, `kv=int8`, ctx 262 144, port 8003 |
| `agent-seppia-p4.jsonl` | 9 tasks, 4 in flight | same process — seppia has no batch slots, so requests serialise |
| `agent-vllm-p1.jsonl` | 9 tasks, serial | **vLLM PP2 on two cards** (GPU 1+2), W4A16 checkpoint, ctx 32 768, `--max-num-seqs 24`, port 8017 |
| `agent-vllm-p4.jsonl` | 9 tasks, 4 in flight | same process |
| `agent-strata-p1.jsonl` | 9 tasks, serial | **Strata on three cards** (layer split), batch 32, ctx 32 768, model `qwen4-35b-unbound-3gpu` |
| `agent-strata-p4.jsonl` | 9 tasks, 4 in flight | same process |
| `agent-strata-pilot.jsonl` | 3 tasks, serial | same Strata server, used to validate the harness |
| `agent-runs.csv` | flattening of all JSONLs | generated |
| `*-p1.summary.txt`, `*-p4.summary.txt` | the loop's own summary block, copied verbatim | — |

## Reading these numbers

- **vLLM's 24 slots were not 24 slots at this context.** The engine logged `GPU KV cache size: 264,192 tokens, Maximum concurrency for 32,768 tokens per request: 8.06x` — at a 32K window the KV cache supports 8 concurrent requests, not 24. A 24-slot run needs an 8K window, which the `c1-price-rename` task (13 k prompt tokens) does not fit into.
- **The Strata arm shared the box.** Those two runs happened while the machine owner's requests were also being served, so both rows are a floor, not a clean measurement. The vLLM and seppia runs happened on an otherwise idle box.
- **One attempt per task per run.** A single task flipping moves the success rate by 11 points. `a3-parse-duration` passed on seppia and vLLM and failed on the Strata serial run with `ValueError: invalid segment: '1h30m'` — the model's own parser rejected valid input, not a grader bug.
- **Short tasks by design.** Median completion is ~550 tokens, largest prompt ~13 k. Single-stream decode speed dominates this workload; a multi-hour repository task would weight the batching engines very differently.

## What the runs show

At 9 tasks per run:

| Configuration | Wall, serial | Wall, 4 in flight | Passed |
| :--- | ---: | ---: | :--- |
| seppia, 1 card | **19.1 s** | **17.4 s** | 9/9 both |
| vLLM PP2, 2 cards | 39.5 s | 28.5 s | 9/9 both |
| Strata, 3 cards | 54.0 s | 58.0 s | 8/9, 9/9 |

vLLM is the only configuration that got faster when streams were added (39.5 → 28.5 s, aggregate 139 → 262 tok/s). seppia finished both runs sooner in absolute terms and did not scale, because it serves one request at a time. Strata's numbers are the least trustworthy of the three: another client was using it during the run.

The mechanism is visible in the per-request decode column of the generated table: seppia holds 427 tok/s per request regardless of concurrency, vLLM drops 184 → 109, Strata drops 312 → 55. A configuration that splits decode across streams trades per-agent speed for aggregate — and on tasks this short, wall clock is dominated by the number of turns, not by throughput.
