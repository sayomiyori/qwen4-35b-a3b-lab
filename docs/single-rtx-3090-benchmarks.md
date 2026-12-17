# Qwen4-35B-A3B on a single RTX 3090

Everything on this page ran on **one** RTX 3090 (24 GiB, `sm_86`, 350 W stock, no overclock). No second card, no NVLink, no host-side tensor parallel. If you are deciding whether a 35B MoE fits on the card you already own, this is the page to read.

The multi-card numbers live in the [main README](../README.md#benchmarks); the chronological log with every failed attempt is [`stages.md`](stages.md).

---

## Results at a glance

| Metric | Result | Conditions |
| :--- | ---: | :--- |
| **Peak decode, short code (262K `int8`)** | **691.2 tok/s** (692.1 peak) | `seppia` `main` (`d1d7b4f`, CUDA 13.5), stock `UD-IQ4_XS` + `DFlash2`, `int8` 262K |
| **Peak decode, short code (512K `seal2`)** | **680.0 tok/s** | `seppia` `main` (`d1d7b4f`, CUDA 13.5), stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K |
| **Decode, long code (B-tree, 11 450 tok out)** | **481.7 tok/s** | `seppia` `main` (`d1d7b4f`), stock `UD-IQ4_XS`, `seal2` 512K, TTFT 80 ms (`541.2` on `int8` 262K) |
| **Decode, short code (`SC117` uncensored `UD-IQ4_XS`, 512K `seal2`)** | **652.8 tok/s** | `seppia` `main` (`d1d7b4f`), `SC117 UD-IQ4_XS` (`770.7` edit, **155/164 = 94.5 %** HE @ `775.6`; `Unbound v1.1`: `617.0` / `707.8`) |
| **Single-card multi-stream (`@8` streams)** | **1 134.5 tok/s** `B` (`1 004.1` `A-KF`) | `QEngine` 2.2.0 (`ad5e020`), `INT4-DenseINT4` (`B`) / `KF4-DenseINT8` (`A-KF`) + `DFlash2`, 262K (`522.7` / `508.6` solo) |
| Decode, free text (800-word essay) | **297.2 tok/s** (`244.0` @`temp=0.6`) | `seppia` `main` (`d1d7b4f`) greedy (`QEngine` 1-card: `294.4` greedy / `293.5` @`temp=0.6`) |
| Prefill at 100K prompt | **7 688 tok/s** | `int8` KV (`7 069` on `seal2` 512K), 2/2 needles found |
| Decode at 132K / 484K real text | **246 / 231 tok/s** | `seal2` 512K (`209 / 179 tok/s` on synthetic needle filler, 2/2 needles) |
| Deepest verified context | **1M** (`seal2`) · **512K** (`int8`) | `seal2`: 974 063 tok stock (`136 tok/s`, 22.8 GiB) & 1 021 463 tok Unbound (`166 tok/s`, 20.2 GiB), 2/2 needles |
| Prefix-cache hit (5 098 tokens re-sent) | **TTFT 0.00 s** | 0.61 s → 0.00 s, 255× |
| VRAM at 512K | **19.6–21.2 / 24 GiB** | `20 073–21 742 MiB` (`seal2` 512K); `20.6 GiB` (`int8` 512K) |
| TTFT, short prompt | **50–80 ms** | greedy, thinking off |
| Refusals, 10 borderline prompts | **0 / 10** | `SC117 UD-IQ4_XS`, `Unbound v1.1`, and `seppia main` Stock `UD-IQ4_XS` (`thinking=off`) |
| Code compiles (B-tree + 6 unittest classes) | **pass** | seppia, QEngine, Strata, llama.cpp, Maya |

Short version: **a single 3090 is not the bottleneck for a 35B MoE**. 680–691 tok/s on single-stream code generation is over 5× what a stock `llama.cpp` build gives on the same card, 512K–1M context fits on `seal2` KV inside 24 GiB, and even single-card batching now crosses **1,134.5 tok/s** (`B`; **1,004.1** `A-KF`) over 8 concurrent streams on `QEngine 2.2.0 + DFlash2`.

---

## Exact configuration behind each number

Nothing here is a tuned or overclocked result. One cell = one run unless the row says otherwise.

| Item | Value |
| :--- | :--- |
| Model | `Qwen/Qwen4-35B-A3B` — 35B MoE, ~3B active per token, 20B n-gram (engram) table on NVMe/RAM, 0 GiB VRAM for the table |
| Weights (stock speed leader) | `unsloth/Qwen4-35B-A3B-GGUF` **`UD-IQ4_XS`**, 19.0 GiB (+18.7 % short code over Unbound) |
| Weights (uncensored GGUF) | `SC117/Qwen4-35B-A3B-abliterated-UD-GGUF` **`UD-IQ4_XS`** (`19.11 GiB`, uncensored winner: `652.8` tok/s, `155/164` HE) &amp; `nokeepai/Qwen4-35B-A3B-Unbound-GGUF` **v1.1** (`IQ4_XS` `19.3 GiB`, `IQ3_XXS` `14.8 GiB`) |
| Weights (QEngine native) | `bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine` (`A-KF`) &amp; `bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine` (`B`) |
| Drafter | `RadixArk/Qwen4-35B-A3B-Dflash2` (`DFlash2`), 754 MB Radix safetensors/pack · 213 MiB `q4_0-sel4` pack |
| Engine (single-stream leader) | `seppia` **`main` `d1d7b4f`** (CUDA 13.5 `sm_86`, `l2_hints: true`), plus `2582038` / `v0.6.4` / `v0.6.3` baselines ([sfumato-ai/seppia](https://github.com/sfumato-ai/seppia)) |
| Engine (comparison rows) | `QEngine` **2.2.0** (`ad5e020`), `Strata` fork **`ead3842`**, `llama.cpp` **`b13004`**, `Maya` **v1.2.8** |
| KV cache | `seal2` (2-bit SealKV, stable at 512K and 1M) or `int8` (`--quant kv=int8`, fastest at 262K, stable up to 512K; crashes at 1M) |
| Context window | 262 144 (`int8` / `QEngine`), 524 288 (`seal2` daily profile), 1 048 576 (`seal2` 1M needle runs) |
| GPU | 1× NVIDIA RTX 3090, 24 GiB, `sm_86`, 350 W stock limit, no overclock |
| Host | AMD EPYC 7543, 503 GiB RAM, NVMe 915 GiB (engram table served from page cache) |
| OS / CUDA | Ubuntu 24.04.5, kernel 6.8.0-151, CUDA 12.8–13.5 |
| GPU driver | **580.178.04** (Dec 8–10 runs) → **580.196.07** (Dec 12 runs, persistence mode enabled) |
| Sampling | greedy `T=0` unless the row says otherwise |
| Thinking | off everywhere (`chat_template_kwargs.enable_thinking=false`) |
| Load flag | `--embed-host` (n-gram table stays out of VRAM) |

### Prompts

| Workload | Prompt | Output length | `max_tokens` |
| :--- | :--- | ---: | ---: |
| Short code probe | thread-safe LRU cache with TTL, hit metrics, unit tests | ~600 tokens | 2 048 |
| Long code / B-tree | Python `BTreeNode` + `BTree` (insert/search/delete/range_query), `ThreadSafeLRUCache`, six `unittest` classes with 12+ checks | 10 852 tokens | 12 288–16 384 |
| Free text | prose and JSON edits, `c1json` `free`/`toolcall` kinds | 200–1 200 tokens | 4 096 |
| Needle | ~98 000 / 487 000-token filler, control codes at 25 % and 75 %, request names both | 400 tokens | 400 |

`max_tokens` under 12 288 truncates the B-tree mid-class, which then "fails to compile" — an artefact of the budget, not of the model. Every compile check in this repo used 12 288 or more.

### How tok/s is counted

```
decode tok/s  = completion_tokens / (wall_clock − TTFT)
prefill tok/s = prompt_tokens / TTFT
```

- `wall_clock` is measured around the HTTP request, so the server's transport overhead is **included**; only the `c1json` rows in the main README use the engine's own `decode_ms` instead.
- TTFT is subtracted, so a slow first token cannot hide inside an average.
- Aggregate rows (multi-card) divide **all** completion tokens by **one** wall clock per wave, so a serialised batch cannot look parallel.
- A/B cells (drafting modes, sampling) are 3 runs each, spread ≤ 0.5 %. Most single-card cells are one run.

---

## Engine comparison on the same card

Same Python B-tree prompt, greedy, thinking off, same host. Where the loaders allow it, the same weights.

| Engine | Weights &amp; KV | Short code (~600 tok) | Long code (B-tree, 9–11K tok) | Batch `@8` (1 card) | TTFT |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **seppia** `main` (`d1d7b4f`, cu135) | stock `UD-IQ4_XS` + `DFlash2`, `int8` 262K | **691.2** | **541.2**¹ | — | **66–80 ms** |
| **seppia** `main` (`9f594ce`, v0.7.0 cu135) | stock `UD-IQ4_XS` + `DFlash2+Suffix`, `int8` 262K | 534.6 | — | **957.6** (`865.5 @4`) | 30–60 ms |
| **seppia** `main` (`9f594ce`, v0.7.0 cu135) | stock `UD-IQ4_XS` + `DFlash2+Suffix`, `seal2` 512K | 474.1 (662.9 p1) | 488.8 (`False`) | fail (`cudaErrorIllegalAddress`) | 70 ms |
| **QEngine** 2.4.0 (`B`, `b6e103c`) | `INT4-DenseINT4` + adaptive `DFlash2`, `fp8` 262K | **674.3** (691.5 peak) | — | **1,186.5** (`1,819.0 @32`) | 60–100 ms |
| **QEngine** 2.4.0 (`A-KF`, `b6e103c`) | `KF4-DenseINT8` + adaptive `DFlash2`, `fp8` 262K | **571.1** | — | **1,029.5** (`1,685.1 @32`) | 80 ms |
| **seppia** `main` (`d1d7b4f`, cu135) | stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K | **680.0** | **481.7** | — | **70–80 ms** |
| **seppia** `main` (`--drafter hybrid`) | stock `UD-IQ4_XS` + `DFlash2+Suffix`, `seal2` 512K | 639.9 (**807.2** edit) | **500.4** | — | 60–80 ms |
| **seppia** `main` (`2582038`, cu134) | stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K | 644.6 | 477.5 | — | 70 ms |
| **seppia** `main` (`d1d7b4f`, cu135) | `SC117 UD-IQ4_XS` (uncensored) + `DFlash2`, `seal2` 512K | **652.8** | 518.6 (`compiles=False`⁴) | — (**770.7** edit) | 60–80 ms |
| **seppia** `main` (`d1d7b4f`, cu135) | `Unbound v1.1 IQ4_XS` + `DFlash2`, `seal2` 512K | 617.0 | 498.9 (`compiles=False`⁴) | — (`712.2` edit) | 60–80 ms |
| **seppia** v0.6.3 / v0.6.4 | `Unbound v1.1 IQ4_XS` + `DFlash2`, `int8` 262K | 565.0 | 507.6 | — | 50–66 ms |
| **QEngine** 2.2.0 (`B`, `ad5e020`) | `INT4-DenseINT4` (`B`) + `DFlash2`, `fp8` 262K | **522.7** | 576.7³ (`compiles=False`) | **1,134.5** | 50–80 ms |
| **QEngine** 2.2.0 (`ad5e020`) | `KF4-DenseINT8` (`A-KF`) + `DFlash2`, `fp8` 262K | **508.6** | **470.7** | **1,004.1** | 80 ms |
| **Strata** (`alesha-pro` fork) | `Unbound v1.1 IQ3_XXS` + `DFlash2`, `int8` 262K | 397.9 (404.5²) | 403.1 | 431.8 (`--batch 4`) | 60 ms |
| **llamAmpere** `v0.9.0.5` (`cuda12`) | stock `UD-IQ4_XS` + `DFlash2`, `SJ-KVaRN` 262K | **369.0** | **351.5** (`True`) | — (`-np 1`) | ~370 ms |
| **llama.cpp** `b13004`, `MTP n=4` | `Unbound v1.1 IQ3_XXS`, `q8_0` 262K | 213.0 (222.0²) | 208.0 | — | ~270 ms |
| **llama.cpp** `b13413`, `DFlash2` | stock `UD-IQ4_XS` + `BF16 DFlash2`, `q8_0` 131K | 203.0 | 172.2 (`True`) | — | ~200 ms |
| **Maya** `v1.2.8`, `auto` drafting | stock `UD-IQ4_XS`, `q8_0` 262K | 155.0 | 128.0 | — | — |
| **llama.cpp**, `alesha` uncensored | `IQ3_XXS`, older MTP head | — | 139.9 | — | — |
| **llama.cpp**, stock (no MTP) | stock `UD-IQ4_XS`, `f16` 32K | 110–125 | — | — | 185–315 ms |

<sub>¹ `541.2 tok/s` measured on stock `UD-IQ4_XS` + `int8` 262K (v0.6.3); `d1d7b4f` ran `531.2 tok/s` on the same profile. ² `404.5` (Strata) and `222.0` (llama.cpp) are the 14–17 token `code` check from the 7-check panel, previously mislabelled as "Long code". ³ 1-GPU `QEngine B` B-tree (`8,776` tok) printed `compiles=False` (`club_probe` greedy code `484.5 wall / 503.4 dec`); multi-GPU `B` `TP2` (`689.5`) and `TP3` (`586.6`) compiled cleanly (`compiles=True`). ⁴ `SC117` (`10,209` tok) and `Unbound v1.1` (`16,384` `max_tokens` ceiling) printed `compiles=False` mid-B-tree, while passing 164-task HumanEval at **155/164 (`94.5 %`, `775.6` dec)** and `153/164` (`93.3 %`, `707.8` dec) respectively.</sub>

### 1× RTX 3090: reversible GDDR6X `+1000 MHz` OC (`10,501 MHz`, NVML `+2000`) &amp; HumanEval

| Config | Clocks | Short code | B-tree | Batch `@4` / `@8` | Public HumanEval (`164`) | Log |
| :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| `seppia main` Stock `UD-IQ4_XS` (`seal2` 512K) | Stock (`0`) | 680.0 | 481.7 | — | **153 / 164 (93.3 %)** (`791.3` dec) | [`humaneval_seppia_seal2.txt`](../benchmarks/raw/logs/humaneval_seppia_seal2.txt) |
| `seppia main` `SC117 UD-IQ4_XS` (`seal2` 512K) | Stock (`0`) | 652.8 | 518.6 (`False`) | — (`770.7` edit) | **155 / 164 (94.5 %)** (`775.6` dec) | [`humaneval_sc117_ud.txt`](../benchmarks/raw/logs/humaneval_sc117_ud.txt) |
| `seppia main` `Unbound v1.1 IQ4_XS` (`seal2` 512K) | Stock (`0`) | 617.0 | 498.9 (`16K` cap) | — (`712.2` edit) | **153 / 164 (93.3 %)** (`707.8` dec) | [`humaneval_unbound_v11.txt`](../benchmarks/raw/logs/humaneval_unbound_v11.txt) |
| `seppia main` `int8` 262K | **+1000 MHz** | **716.2** (`720.1` peak) | — | — | — | [`gddr6x_oc_seppia_results.txt`](../benchmarks/raw/logs/gddr6x_oc_seppia_results.txt) |
| `seppia main` `seal2` 512K | **+1000 MHz** | **702.1** (`703.8` peak) | **497.0** (`compiles=True`) | — | — | [`gddr6x_oc_seppia_results.txt`](../benchmarks/raw/logs/gddr6x_oc_seppia_results.txt) |
| `QEngine 2.2 B` (`--devices 0`) | **+1000 MHz** | **543.5** | 595.4 (`compiles=False`) | **841.9 / 1,165.6** | — | [`gddr6x_oc_qe_b_1gpu_results.txt`](../benchmarks/raw/logs/gddr6x_oc_qe_b_1gpu_results.txt) |

**Why `0 MHz` stays the 24/7 default (not `+1000 MHz`):** Hardware telemetry on GPU 0 (`nvidia-smi -i 0 -q -d TEMPERATURE,POWER,CLOCK,ECC,PERFORMANCE`) explains why keeping `+1000 MHz` (`10,501 MHz`) as a permanent 24/7 profile is a bad trade for an RTX 3090:
1. **Blind thermal &amp; EDC telemetry on Linux:** `Memory Current Temp` and `Memory Max Operating Temp` both report `N/A`, and `ECC Mode` is `N/A` on consumer RTX 3090 GDDR6X. On a 3090 PCB, 12 of the 24 Micron GDDR6X modules sit on the passive backplate side where `Tjunction` routinely runs `92–108 °C` under load even when `GPU Current Temp` reads `64–75 °C`, and GDDR6X EDC retry errors silently trigger replay stalls without logging an ECC fault.
2. **Tight `350 W` TDP headroom:** GPU 0 already logged `SW Power Capping: 627,770,217 us` (`627.8 s`) at `Default Power Limit: 350.00 W`; extra DRAM voltage/IO draw steals power budget from SMs (`TP3 @16` already dropped `2,704.3 → 2,637.9` under `+1000 MHz` at `348.8 W`).
3. **Tiny single-stream ROI:** Daily `seppia seal2 512K` gains only **`+3.3 %`** (`680.0 → 702.1 tok/s`; `+3.6 %` on `int8`). Keeping `0 MHz` 24/7 and applying `nvml_mem_oc.py` only for isolated benchmark runs preserves 100 % stability.

Two honest notes on this table:

1. **The quant is not the same across rows.** seppia runs `IQ4_XS` (19.3 GiB), Strata and llama.cpp run `IQ3_XXS` (14.8 GiB). The 20 % gap between those quants partly explains the gap between engines, so do not read `565 vs 398` as a pure engine verdict. The `541.2` stock-weights row exists precisely to give a like-for-like seppia number.
2. **Speed splits by workload, not by engine luck.** Copy-heavy output (counters, tables, arrays, code with repeated structure) hits 400–554 tok/s because the block drafter accepts long runs. Free-form prose and schema-constrained tool calls land at 205–217 tok/s because the drafter misses. A single "tok/s" headline is meaningless without the workload attached.

---

## Reproduce it on your own 3090

```bash
cd /srv/models/weights/seppia
export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=0

./bin/seppia serve /srv/models/weights/coding/unbound/IQ4_XS/Qwen4-35B-A3B-Unbound-IQ4_XS-00001-of-00002.gguf \
  --drafter dflash2 --drafter-path /srv/models/weights/coding/dflash2-radix \
  --quant kv=int8 --embed-host --ctx 262144 --port 8003
```

Then measure against your own prompt rather than trusting mine:

```bash
# completion_tokens and TTFT come from the response body (usage / timings)
time curl -s http://127.0.0.1:8003/v1/chat/completions \
  -H 'content-type: application/json' \
  -d @prompt_btree.json
```

VRAM budget on one card, measured with `nvidia-smi`:

| Context window | Weights | KV (`int8`) | Free |
| ---: | ---: | ---: | ---: |
| 262 144 | 19.3 GiB | ~1.0 GiB | ~3.4 GiB |
| 524 288 | 19.3 GiB | ~2.1 GiB | ~0.9 GiB |

Three things that cost an evening each:

- **The second shard is the engram table.** `…-00001-of-00002.gguf` must sit beside `…-00002-of-00002.gguf` (a symlink is enough) or the loader writes a confusing error about a missing tensor.
- **`--embed-host` is not optional.** Without it the table is pushed into VRAM and 262K no longer fits beside the weights.
- **`int8` KV crashes at 1M; `seal2` KV holds both 512K and 1M.** On `sm_86`, `--quant kv=int8` at `--ctx 1048576` loads and then dies during generation (`cudaErrorIllegalAddress` in `qsa_indexer.cu:1409`; recovery is `nvidia-smi -r -i <gpu>`). Switching to `--quant kv=seal2` is stable at both 512K (`19.6–21.2 GiB`) and 1M (`20.2–22.8 GiB`, 2/2 needles recalled).

---

## Where it stops

| Limit | Detail |
| :--- | :--- |
| 1M context | **Verified on `seal2` KV**: `974 063` tokens on stock `UD-IQ4_XS` (`3 828` prefill, `136 tok/s` decode, 2/2 needles, `23 366 MiB = 22.8 GiB`) and `1 021 463` tokens on `Unbound IQ4_XS` (`3 834` prefill, `166 tok/s` decode, 2/2 needles, `20.2 GiB`). **Fails on `int8` KV** (`qsa_indexer.cu:1409`) |
| Public benchmarks | **OpenAI HumanEval (164 tasks, isolated `python -I`) passes `153/164` (`93.3 %`)** on `seppia` `seal2` 512K at `791.3 tok/s` mean decode (`64.5 ms` TTFT); suites beyond HumanEval (`SWE-bench`, `MMLU`) were not run |
| Vision | **Tested on `seppia` `main` (`d1d7b4f`) + `mmproj-BF16.gguf` (`seal2` 512K)**: `6/7` visual panel (`ocr_serial` read `LAB-3890-U42`), cold decode `374.6 → 334.2 tok/s` (`400×400`..`2560×1440`, TTFT `90.3 → 1,342.3 ms`), `4×800×600` `380.7 tok/s`, `20.0 GiB` peak VRAM, image prefix reuse `none` (`0.97×`); not tested on QEngine / Strata / vLLM |
| Multi-stream on `seppia` | `seppia` has no batch slots (concurrent requests serialise); for single-card concurrency, **`QEngine 2.2.0` + `DFlash2`** reaches **`1,004.1` (`A-KF`) / `1,134.5 tok/s` (`B`) @8 streams** (`1,165.6` OC) at 262K ctx on one 3090 |
| Third-party `1 039 tok/s` claim | does not reproduce on this card, even on the claimant's own harness ([stage 20](stages.md)) |
| Run count | short-code and `club_probe` cells are 3–5 runs; long B-tree and needle depth cells are 1–2 runs (±2–3 % noise) |

---

## Related

- [Main README](../README.md) — 3-card batch scaling, 8-agent runs, claims vs measured
- [`stages.md`](stages.md) — all 31 stages, including the runs that failed
- [`engines.md`](engines.md) — flags and per-engine limits
- [`weights.md`](weights.md) — quants, drafters, disk sizes
- [`methodology.md`](methodology.md) — hardware, prompts, counting rules, measurement traps
- [`faq.md`](faq.md) — short answers to the questions people actually ask
- [`benchmarks/results.json`](../benchmarks/results.json) — the same numbers as machine-readable data

## Citing this page

> sayomiyori. *Qwen4-35B-A3B on a single RTX 3090: 680–691 tok/s single-stream decode, 1,004 tok/s 8-stream batch, 512K–1M context.* qwen4-35b-a3b-lab, December 2026. https://github.com/sayomiyori/qwen4-35b-a3b-lab/blob/main/docs/single-rtx-3090-benchmarks.md

If you re-measure any of this, say so plainly — a contradicting number with the flags and prompt attached is more useful to everyone than an agreeing one without them.


---

**Update (12 Dec 2026):** rebuilding `seppia` `main` (`d1d7b4f`, Dec 12 fused `qwen4` RMSNorm/QKV/router/engram kernels, CUDA 13.5 `l2_hints=ON`) moved the 512K `seal2` short-code steady state from **644.6 → 680.0 tok/s** (B-tree **477.5 → 481.7**, greedy narrative **251.3 → 297.2**) and `int8` 262K to **691.2 tok/s** (`692.1` peak), while cutting idle/short 512K VRAM from `21,742 MiB` (`21.2 GiB`) to `20,073 MiB` (`19.6 GiB`). On the same single 3090, `QEngine 2.2.0` (`ad5e020`) with `RadixArk/Qwen4-35B-A3B-Dflash2` enabled reaches **508.6 tok/s** short code, **470.7 tok/s** B-tree, and **1,004.1 tok/s** aggregate over 8 concurrent streams at 262K context. 1M context on stock weights + `seal2` is verified at **974 063** tokens (`136 tok/s` decode, 2/2 needles, `23 366 MiB = 22.8 GiB`).
