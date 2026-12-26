# Methodology

How every number in this repository was produced, and what makes them comparable (or not) to numbers published elsewhere.

---

## Hardware

| Part | Detail |
|---|---|
| GPU | 3× NVIDIA RTX 3090, 24 GiB, 350 W stock limit, sm_86 |
| Interconnect | GPU0 <-> GPU1 through a PCIe host bridge (`PHB`); GPU2 behind a second host bridge in the **same** NUMA node (`NODE`); PCIe 4.0 ×16 capable (idles at gen 1); **no NVLink**. Dec 8–10 runs: stock driver without P2P (`CNS`); Dec 12–26 runs: **native bare-metal 3× 32 GiB BAR1 P2P** (`OK` across all 6 pairs via `gpu-unlock/2.0.0` + `geforce-bar1-resize` + `nvidia-open-p2p/580.196.07` DKMS + root-port ACS off on `80:01.1`, `80:03.1`, `c0:03.1`; `26.30–26.40 GB/s` uni, `51.96–52.14 GB/s` bi, `1.03–1.06 us`) |
| CPU | AMD EPYC 7543, 64 threads, NUMA node 0 for the GPUs |
| RAM | 503 GiB usable |
| Disk | NVMe, 915 GiB |
| OS / driver | Ubuntu 24.04.5 (kernel 6.8.0-151), CUDA 12.8–13.5, NVIDIA driver **580.178.04** (Dec 8–10) / **580.196.07** (Dec 12–26, `nvidia-open-p2p` DKMS, persistence mode enabled) |

Snapshots from the host, including the full topology and P2P matrices: [`logs/rig/rig-snapshot-2026-12-09.txt`](../logs/rig/rig-snapshot-2026-12-09.txt) (stock `CNS`), [`logs/rig/rig-snapshot-2026-12-12-p2p.txt`](../logs/rig/rig-snapshot-2026-12-12-p2p.txt) (BAR1 P2P `OK`), and [`benchmarks/raw/logs/stage33_seppia_v082_rebar_p2p.txt`](../benchmarks/raw/logs/stage33_seppia_v082_rebar_p2p.txt) (`3× 32 GiB ReBAR` + ACS `c0:03.1`).

Measured with `nvidia-smi`: idle draw 17–30 W per card. All main tables run at stock clocks (`0 MHz`, `350 W` TDP limit; GPU 0 daily power limit set to `320 W` in Stage 33 for thermal margin). The single isolated reversible GDDR6X `+1000 MHz` (`10,501 MHz`, NVML `+2000`) series in Stage 28 is always labeled explicitly and reset back to `0 MHz` on exit.

---

## What runs where

| Port | Engine | Weights | Card |
|---:|---|---|---|
| 8003 | seppia (`v0.8.2` `ddf065c`, CUDA 13.4, live GPU 0; `v0.8.5` / `v0.8.6-pre` tested isolated on GPU 1 `:18085` / `:18086`) | stock `UD-IQ4_XS` + `Tree-DFlash2 int8 + Suffix`, `seal2` 512K | GPU 0 (daily) / GPU 1 (bench) |
| 8095 | Strata (`ead3842`) | Unbound v1.1 `IQ3_XXS` | GPU 2 (512K) or all three (batch) |
| 8080 | QEngine `2.5.0` / `2.4.0` / `2.2.0` | `A-KF` &amp; `B` + adaptive `DFlash2` | 1 card / TP2 / TP3 / `mixed` / `--replicas 3` |
| 8018 | `qwen4_fast v0.4.1` / `llamAmpere v0.9.1.2` | stock `UD-IQ4_XS` | GPU 1 (benchmark only) |
| 8017 | vLLM 0.34.0 | `W4A16-FP8PLE` | GPUs 1,2 (`TP2` / `PP2`, benchmark only) |
| 8090 | Maya v1.2.8 | stock `UD-IQ4_XS` | GPU 1 (benchmark only) |

---

## Prompts

### B-tree task (long code)

A Russian prompt asking for a complete Python B-tree: `BTreeNode`, `BTree` with insert/search/delete/range_query, a `ThreadSafeLRUCache` with `_CacheEntry`, and six unittest classes with 12+ checks each. Greedy, thinking off, `max_tokens` 12 288–16 384.

Good output is 9 000–10 900 tokens and compiles. Two of the three engines produce all ten classes.

### Short code probe (600 tokens)

Thread-safe LRU cache with TTL, hit metrics and unit tests. Used for the 565 / 398 / 155 numbers because a short prompt isolates decode speed from prefill.

### c1json (third-party harness)

Fourteen committed prompts in seven kinds — `toolcall`, `extract`, `array`, `table`, `count`, `csv`, `free` — at about 1K and 8K tokens. Greedy, one request at a time, engine driven over its own line protocol (`GEN` / `T` / `STAT` / `DONE`), speed counted from the engine's `decode_ms`, no HTTP. Taken verbatim from `tools/bench/c1json` in the Strata fork.

### Needle (depth)

A filler protocol of ~98 000 or ~487 000 tokens with two control codes at 25 % and 75 %, then a request to name both. Counted: prompt tokens, TTFT, prefill tok/s, decode tok/s, and whether both needles were found.

### Concurrency

N identical 400-token requests launched from N threads at the same instant; aggregate = total completion tokens ÷ wall clock. Per-stream rates are reported too, because a batch slot can serialise badly and still look fine in aggregate.

---

## Counting rules

| Rule | Why |
|---|---|
| Decode tok/s = completion tokens ÷ (wall − TTFT) | Excludes prefill and queueing |
| Aggregate = all completion tokens ÷ wall | With one wall clock per wave, so it cannot hide serialisation |
| thinking off everywhere | `chat_template_kwargs.enable_thinking=false`; otherwise reasoning eats the token budget and the code gets truncated |
| `max_tokens` ≥ 12 288 for code | At 8 192 the B-tree is cut and "does not compile" — an artefact, not a model defect |
| Greedy T=0 unless stated | Sampling changes drafter acceptance; I measured both and greedy won |
| Cardinality | 1 run per cell except A/B cells (3 runs each, spread ≤ 0.5 %) |

---

## Comparing across engines and projects

A tok/s figure is only a measurement of the whole stack: prompt shape, quant, KV type, drafter, sampling mode, context depth and counter all move it. The same card here produced **554 tok/s** on a counter-copy prompt and **205 tok/s** on free prose in the same session, with the same weights and engine. So any cross-project table needs a correction list before it means anything:

| Difference | Correction applied here |
|---|---|
| Prompt shape | Report the workload next to the number (short code / long code / copy-heavy / free text / needle) |
| Quant | Name the file (`IQ4_XS` 19.3 GiB vs `IQ3_XXS` 14.8 GiB); on the same prompt that gap alone is 541.2 vs 403.1 |
| Drafter | Name it and its depth (`DFlash2`, `MTP n=4`, `auto`, none); `DFlash2` silently degrades to `MTP` under a layer split |
| Sampling | Greedy `T=0` unless stated; sampled `T=1.0 p=.95 k=20` costs 2–8 % here |
| Counter | HTTP wall clock (this repo's main tables) vs engine-side `decode_ms` (`c1json` rows); name which |
| Context depth | Decode at 0 / 100K / 487K measured 213 / 185 / 177 tok/s; a depth-free number is a best case |
| Concurrency | Single-stream and aggregate rates are different quantities; a slot that serialises badly still looks fine in aggregate |
| Run count | 1 run per cell here (±3 % noise), 3 runs for A/B cells (±0.5 %); third-party single-shot numbers carry the same caveat |

Where a correction cannot be applied — a claim with no prompt, no quant and no counter — it is listed as unverifiable rather than compared. That is the rule behind [`repos.md`](repos.md).

Machine-readable copy of the same numbers: [`benchmarks/results.json`](../benchmarks/results.json). Single-card conditions in full: [`single-rtx-3090-benchmarks.md`](single-rtx-3090-benchmarks.md).

---

## Quality checks

| Check | Result |
|---|---|
| Panel of 7 (smoke, ru, math, json, code, tool, catalog) | 7/7 on Unbound across all three engines |
| Refusal battery (10 prompts) | 0/10 on Unbound; 1/10 on Alesha uncensored |
| Code compiles (B-tree) | yes on seppia, QEngine, Strata, llama.cpp, Maya, vLLM |
| Needle at 100K, 487K and 974K (1M) | 2/2 at all depths on `seppia` (`seal2` required at 1M; `Strata` verified to 487K) |

One validator bug in my harness was found and fixed during this work: the `catalog` test marked a correct "the row is missing, so the stock is unknown" answer as a failure because the regex did not strip «нельзя …». Fixed in the harness, results above are post-fix.

Both states are published rather than just the good one: [`benchmarks/raw/panels/sp_ub_panel.json`](../benchmarks/raw/panels/sp_ub_panel.json) is the **6/7** run from before the fix, [`sp_ub_panel2.json`](../benchmarks/raw/panels/sp_ub_panel2.json) is **7/7** after it. The 7-check panel can be re-run against any endpoint with `python bench/panel.py URL MODEL LABEL`.

---

## Known measurement traps

| Trap | What happened |
|---|---|
| `--gpus` on `serve` | Engine exits with usage text; cards must be chosen with `CUDA_VISIBLE_DEVICES` |
| Busy card at split time | Layer split silently drops that card: «CUDA2 has only 1.44 GiB free … runs without it» — numbers then describe a 2-card run |
| Two engines on one port | A stale process keeps the port; the new one dies with «port already in use» and a "failed" run may actually have measured the old build |
| PowerShell and `\|` | Pipes inside ssh one-liners get split by the local shell, producing `bash: accept: command not found` instead of a grep result. Scripts are always copied as files |
| `tokenizers` versus llama.cpp vocab | The pack's `tokenizer.json` is llama.cpp format; `Tokenizer.from_file` rejects it (`ModelUntagged`). The HF-format copy lives in the Strata weights directory |
| `{% generation %}` in chat templates | jinja2 has no such tag; it must be stripped before the template can be compiled |

---

## Where the original data lives

| Layer | Location |
|---|---|
| Curated numbers with conditions | [`benchmarks/results.json`](../benchmarks/results.json) |
| One row per measured request (TTFT, prompt/completion tokens, wall clock, decode tok/s) | [`benchmarks/raw/runs.csv`](../benchmarks/raw/runs.csv), generated by [`bench/parse_raw.py`](../bench/parse_raw.py) from the files below |
| Raw probe output: 7-check panels, MTP/DFlash sweeps, `c1json` runs with per-prompt `decode_ms` and output token ids | [`benchmarks/raw/`](../benchmarks/raw/README.md) |
| Engine startup logs, batch per-stream lines, failed runs (TP1 OOM, 1M HTTP 400) | [`logs/`](../logs/README.md) |
| The probes themselves | [`bench/`](../bench/README.md) |

`runs.csv` is a flattening, not a re-derivation: if a source file has no `ttft_ms`, the cell is empty. When a table here and a raw file disagree, the raw file wins and the table is a bug.

---

## What is deliberately missing

- **Public suites beyond 164-task OpenAI HumanEval** — `SWE-bench`, `MMLU`, and `GPQA` were not run here; **OpenAI HumanEval (`164` tasks, isolated `python -I` `pass@1`) IS verified** via [`bench/humaneval_probe.py`](../bench/humaneval_probe.py) (`seppia v0.8.5 seal2` `155/164 = 94.5 %` in `41.1 s`, `qwen4_fast v0.4.1` `155/164 = 94.5 %` in `50.3 s`, `SC117 UD-IQ4_XS` `155/164 = 94.5 %`, `seppia d1d7b4f` &amp; `Unbound v1.1` &amp; `QEngine 2.2.0 A-KF TP3` `153/164 = 93.3 %`, `QEngine 2.4.0 A-KF TP3` &amp; `QEngine 2.2.0 B TP3` `151/164 = 92.1 %`, `QEngine 2.4.0 B TP3` `149/164 = 90.9 %`).
- **NVML memory clock offset units (RTX 3090, driver `580.196.07`)** — `nvmlDeviceSetClockOffsets` expects **2× effective MT/s** units on GDDR6X (`+2000` NVML = `+1000 MHz` real clock, raising P2/compute memory clock from `9,501 MHz` to `10,501 MHz`). All OC benchmarks explicitly reset offsets back to `0 MHz` on exit and stay strictly separated from stock results.
- **1M context on `int8` KV** — loads and then crashes in generation on `sm_86` (`qsa_indexer.cu:1409`); **1M context on `seal2` KV IS verified** (`974 063` tok stock at `136 tok/s`, `1 021 463` tok Unbound at `166 tok/s`, 2/2 needles).
- **Vision** — benchmarked on live `seppia` GPU 0 (`d1d7b4f` + `mmproj-BF16.gguf`, `seal2` 512K) via [`bench/vision_probe.py`](../bench/vision_probe.py) (`6/7` accuracy, `374.6 → 334.2 tok/s` cold sweep, `reuse=none`); not tested on `QEngine`, `Strata`, or `vLLM`.
- **Multi-hour repository agent traces** — the 9-task tool-calling suite ([`bench/agent_loop.md`](../bench/agent_loop.md)) tests short multi-step coding/repair tasks (median ~550 generated tokens), while the 4–32 stream tables test synthetic parallel throughput rather than multi-hour monorepo sessions.
