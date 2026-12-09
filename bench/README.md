# Probe harness

The scripts that produced the numbers in this repository. Standard library only, no dependencies, one file per measurement type. Each one talks to an OpenAI-compatible endpoint over HTTP, so it works against seppia, Strata, llama.cpp, Maya and vLLM without changes.

```bash
# quality panel: 7 checks, same shape as benchmarks/raw/panels/*.json
python bench/panel.py http://127.0.0.1:8003 qwen4-35b-a3b seppia-unbound > panel.json

# short code, 3 runs, average decode
python bench/short_code.py http://127.0.0.1:8003 qwen4-35b-a3b seppia

# long code: B-tree, 10-11K tokens out, prints prompt/out/TTFT/decode and compiles the result
python bench/btree.py http://127.0.0.1:8003 qwen4-35b-a3b B-tree

# depth: two needles at 25 % and 75 %
python bench/needle.py http://127.0.0.1:8003 qwen4-35b-a3b 100000

# concurrency: identical 400-token requests, aggregate over one wall clock
python bench/batch.py http://127.0.0.1:8095 strata-batch 1 4 8

# refusal battery: 10 borderline prompts, prints how many were refused
python bench/refusal.py http://127.0.0.1:8003 qwen4-35b-a3b

# long generation with a tool-call shaped tail (vLLM-friendly)
python bench/long_gen.py http://127.0.0.1:8017 qwen4-35b-a3b-w4a16
```

| Script | Measures | Notes |
| :--- | :--- | :--- |
| `panel.py` | pass/fail on 7 fixed checks + per-check TTFT and tok/s | standalone **re-implementation**; the archived panels came from the author's board, so count them separately |
| `short_code.py` | decode tok/s on a 600-token LRU-cache task, 3 runs | `--stream` with `include_usage`, thinking off |
| `btree.py` | long-code decode on a 10–11K-token B-tree, `max_tokens` 16384 | also runs the output through `ast`/compile checks |
| `needle.py` | prefill tok/s, decode tok/s, needle hit rate at depth | filler is random warehouse vocabulary, so a suffix drafter cannot cheat |
| `batch.py` | aggregate tok/s over N simultaneous identical requests | one wall clock per wave; per-stream rates printed too |
| `concurrency.py` | the same idea with a different driver (threads, warm prompt) | used for the 24/48-stream vLLM runs |
| `refusal.py` | refusal count on 10 borderline prompts | non-streaming, 220 `max_tokens` |
| `long_gen.py` | decode tok/s on a 1,500-token generation ending in a JSON tail | was written for the vLLM PLE/MTP path |
| `parse_raw.py` | flattens `benchmarks/raw/` into `runs.csv` | one row per measured request, 137 rows today |
| `agent_loop.py` | agentic benchmark: 4 tools, hidden grader, step budget | see [`agent_loop.md`](agent_loop.md); tasks in [`agent_tasks/`](agent_tasks/README.md), results in [`results/`](results/README.md) |
| `agent_report.py` | JSONL → summary table + CSV | used to generate the table in the main README |

## Counting rules these scripts implement

```
decode tok/s  = completion_tokens / (wall_clock - ttft)
prefill tok/s = prompt_tokens / ttft          (needle.py only, from the server's own counters)
aggregate     = sum(completion_tokens) / one wall clock for the whole wave
```

`ttft` is the timestamp of the first non-empty delta, not the first SSE frame. Server transport overhead is inside `wall_clock` — that is deliberate, because that is what a client experiences. The `c1json` rows in `benchmarks/raw/` are the exception: they use the engine's own `decode_ms` and are marked as such.

Every prompt is in Russian, on purpose: these are the prompts the measurements were taken with, and translating them would change token counts and drafter acceptance. Keep them as they are if you want comparable numbers; write your own if you want your own workload.

## What is not here

- **No agent-loop benchmark here.** See [`agent_loop.md`](agent_loop.md) instead — that one measures whether the task gets finished, not how fast tokens come out.
- **No public-suite scoring.** HumanEval and friends were never run.
