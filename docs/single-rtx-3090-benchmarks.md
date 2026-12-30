# Qwen4-35B-A3B on a single RTX 3090

Everything on this page ran on **one** RTX 3090 (24 GiB, `sm_86`, 350 W stock, no overclock). No second card, no NVLink, no host-side tensor parallel. If you are deciding whether a 35B MoE fits on the card you already own, this is the page to read.

The multi-card numbers live in the [main README](../README.md#benchmarks); the chronological log with every failed attempt is [`stages.md`](stages.md).

---

## Results at a glance

| Metric | Result | Conditions |
| :--- | ---: | :--- |
| **Peak decode, short code (512K `seal2`, `320 W`)** | **693.5 tok/s** (`689.3` at `1M`) | `seppia` `PR #713` (`2329333d`, CUDA 13.5 `sm_86`, GPU 0 `320 W`), stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix`, `seal2` 512K (`298.9` `T=0.6` / `325.8` `T=0` prose; `--max-batch 4`: `1,088.3 @4` & `509.8` 4-stream JSON-schema) |
| **Peak decode, short code (262K `int8`)** | **691.2 tok/s** (692.1 peak) | `seppia` `main` (`d1d7b4f`, CUDA 13.5), stock `UD-IQ4_XS` + `DFlash2`, `int8` 262K |
| **Peak decode, short code (512K `seal2`)** | **680.0 tok/s** | `seppia` `main` (`d1d7b4f`, CUDA 13.5), stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K (`631.8` off / `681.1` low on `v0.8.5`; `614.3` off / `646.6` low on `v0.8.6-pre`) |
| **Single-card `QEngine` peak (`2.5.0` / `2.4.0` `B`)** | **680.7 tok/s** (`697.1` peak) | `QEngine` 2.5.0 `B` (`INT4-DenseINT4`, `1,198.2 @8`, `1,655.5 @32`; `2.4.0 B` hit `674.3` solo and **`1,819.0 @32`**) |
| **Single-card `qwen4_fast v0.4.1`** | **633.5 tok/s** (`155/164` HE) | `qwen4_fast v0.4.1` (`466.8` B-tree `True`, `155/164 = 94.5 %` HE in `50.3 s`, 1 slot) |
| **Decode, long code (B-tree, 11 450 tok out)** | **481.7 tok/s** | `seppia` `main` (`d1d7b4f`), stock `UD-IQ4_XS`, `seal2` 512K, TTFT 80 ms (`541.2` on `int8` 262K; `428.4 True` on `v0.8.6-pre`) |
| **Decode, short code (`SC117` uncensored `UD-IQ4_XS`, 512K `seal2`)** | **652.8 tok/s** | `seppia` `main` (`d1d7b4f`), `SC117 UD-IQ4_XS` (`770.7` edit, **155/164 = 94.5 %** HE @ `775.6`; `Unbound v1.1`: `617.0` / `707.8`) |
| **Single-card multi-stream (`@4` / `@8` / `@32`)** | **1,330.4 @8** (`seppia v0.8.5 int8`) · **1,819.0 @32** (`QEngine 2.4.0 B`) | `seppia v0.8.5 int8` 262K (`1,105.4 @4`, `1,330.4 @8`); `seppia v0.8.6-pre seal2` 512K (**`1,255.2 @4`**, `1,206.2 @8`); `QEngine 2.4.0 B` (`1,186.5 @8`, **`1,819.0 @32`**) |
| **Fastest HumanEval 164 on 1 card** | **155 / 164 (94.5 %)** in **41.1 s** | `seppia v0.8.5` stock `UD-IQ4_XS` `seal2` 512K (`800.4` agg wall); matched at `155/164` by `qwen4_fast v0.4.1` (`50.3 s`) and `SC117 UD-IQ4_XS` (`775.6` dec) |
| Decode, free text (800-word essay) | **297.2 tok/s** (`244.0` @`temp=0.6`) | `seppia` `main` (`d1d7b4f`) greedy (`seppia v0.8.5`: `298.6` greedy / `269.8` @`temp=0.6`; `QEngine 2.4.0 A-KF`: `307.9` / `303.1`) |
| Prefill at 104K real depth | **10,407 tok/s** (`int8`) · **9,622** (`seal2`) | `seppia v0.8.2` (`ddf065c`); `v0.8.5` hit `#605` (`1,017` on `seal2`); `v0.8.6-pre` restored **`7,665 tok/s`** (`13.6 s`, 7.5× fix) |
| Decode at 132K / 484K real text | **246 / 231 tok/s** | `seal2` 512K (`288.1` at 104K on `v0.8.2 int8`; `204.5` at 104K on `v0.8.6-pre seal2`; `209 / 179` on synthetic needle filler) |
| Deepest verified context | **1M** (`seal2`) · **512K** (`int8`) | `seal2`: 974 063 tok stock (`136 tok/s`, 22.8 GiB) & 1 021 463 tok Unbound (`166 tok/s`, 20.2 GiB), 2/2 needles; `v0.8.6-pre` `1M @214K` `6,295` prefill / `175.5` dec |
| Prefix-cache hit (5 098 tokens re-sent) | **TTFT 0.00 s** | 0.61 s down to 0.00 s, 255× |
| VRAM at 512K | **19.6–22.0 / 24 GiB** | `20 073 MiB` (`d1d7b4f`) to `22.02 GiB` (live `v0.8.2 ddf065c` 40/40 resident + `Tree-DFlash2`); `20.6 GiB` (`int8` 512K) |
| TTFT, short prompt | **50–80 ms** | greedy, thinking off |
| Refusals, 10 borderline prompts | **0 / 10** | `SC117 UD-IQ4_XS`, `Unbound v1.1`, and `seppia main` Stock `UD-IQ4_XS` (`thinking=off`) |
| Code compiles (B-tree + 6 unittest classes) | **pass** | `seppia`, `QEngine`, `qwen4_fast`, `llamAmpere`, `Strata`, `llama.cpp`, `Maya` |

Short version: **a single 3090 is not the bottleneck for a 35B MoE**. Single-stream code hits **680–691 tok/s** on `seppia` and **680.7 tok/s** on `QEngine 2.5.0` (over 5× stock `llama.cpp`), 512K–1M context fits on `seal2` KV inside 24 GiB, and single-card batching reaches **1,330.4 tok/s @8** on `seppia v0.8.5` (`int8` 262K), **1,255.2 tok/s @4** on `seppia v0.8.6-pre` (`seal2` 512K), and **1,819.0 tok/s @32** on `QEngine 2.4.0 B`.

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
| Engine (single-stream &amp; 512K/1M leader) | `seppia` **`v0.8.2` `ddf065c`** (live GPU 0, CUDA 13.4), **`v0.8.5`** (`cu134`), **`v0.8.6-pre` `62c734ba`** (CUDA 13.5), plus `d1d7b4f` / `2582038` / `v0.6.4` baselines ([sfumato-ai/seppia](https://github.com/sfumato-ai/seppia)) |
| Engine (comparison rows) | `QEngine` **2.5.0 / 2.4.0 / 2.2.0**, `qwen4_fast` **v0.4.1**, `llamAmpere` **v0.9.1.2 / v0.9.0.5**, `Strata` fork **`ead3842`**, `llama.cpp` **`b13413` / `b13004`**, `Maya` **v1.2.8** |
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
| **seppia** `PR #713` (`2329333d`, cu135, `320 W`) | stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix`, `seal2` 512K (`1M`) | **693.5** (**689.3** `1M`) | **455.1** (`True`) | `925.1` (`1,133.1` `mb4`; `1,270.7 @4` `int8`) | **30–80 ms** |
| **seppia** `main` (`d1d7b4f`, cu135) | stock `UD-IQ4_XS` + `DFlash2`, `int8` 262K | **691.2** | **541.2**¹ | — | **66–80 ms** |
| **QEngine** 2.5.0 (`B`) | `INT4-DenseINT4` + adaptive `DFlash2`, `fp8` 262K | **680.7** (697.1 peak) | 613.0 (`False`) | **1,198.2** (`1,655.5 @32`) | 60–100 ms |
| **seppia** `main` (`d1d7b4f`, cu135) | stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K | **680.0** | **481.7** | — | **70–80 ms** |
| **QEngine** 2.4.0 (`B`, `b6e103c`) | `INT4-DenseINT4` + adaptive `DFlash2`, `fp8` 262K | **674.3** (691.5 peak) | — | **1,186.5** (**`1,819.0 @32`**) | 60–100 ms |
| **seppia** `v0.8.5` (`cu134`) | stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix`, `seal2` 512K | **631.8** (`681.1` low) | **405.5** (`True`) | 882.0 (`909.5 @4`) | 60–80 ms |
| **seppia** `v0.8.5` (`cu134`) | stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix`, `int8` 262K | **621.7** | **407.9** (`True`) | **1,330.4** (`1,105.4 @4`) | 60–80 ms |
| **seppia** `v0.8.6-pre` (`62c734ba`, cu135) | stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix`, `seal2` 512K | **614.3** (`646.6` low) | **428.4** (`True`) | **1,206.2** (**`1,255.2 @4`**) | 60–80 ms |
| **seppia** `v0.8.6-pre` (`62c734ba`, cu135) | stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix`, `int8` 262K | 594.1 | — | **1,044.8** (`905.4 @4`) | 60–80 ms |
| **seppia** `main v0.8.8` (`8ab05461`, cu135, `320 W`) | stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix`, `seal2` / `int8` | 610.2 (`625.3` low) / 616.9 | 364.2 | `864.8` / **1,227.8** (`1,232.7 @4` `int8`) | 30–80 ms |
| **seppia** `v0.8.7` (`cu134`, `320 W`) | stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix`, `seal2` / `int8` | 604.5 (`619.2` low) / 609.1 | 361.6 | `851.9` (`1,194.0` `mb4`) / **1,197.2** `int8` | 30–80 ms |
| **qwen4_fast** `v0.4.1` | stock `UD-IQ4_XS`, 1-slot native engine | **633.5** (`455.6` low) | **466.8** (`True`) | 564.2 (1-slot serial) | 70 ms |
| **QEngine** 2.5.0 (`A-KF`) | `KF4-DenseINT8` + adaptive `DFlash2`, `fp8` 262K | **576.9** (586.6 peak) | — | **1,036.7** | 80 ms |
| **QEngine** 2.4.0 (`A-KF`, `b6e103c`) | `KF4-DenseINT8` + adaptive `DFlash2`, `fp8` 262K | **571.1** | — | **1,029.5** (`1,685.1 @32`) | 80 ms |
| **seppia** `v0.8.2` (`ddf065c`, live GPU 0) | stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix`, `int8` / `seal2` | 475.1 / 464.2 (`514.3` low) | 386.5 (`True`) / 360.2 | 481.1 / **791.9** (`@8`) | 60–80 ms |
| **seppia** `main` (`9f594ce`, v0.7.0 cu135) | stock `UD-IQ4_XS` + `DFlash2+Suffix`, `int8` 262K | 534.6 | — | 957.6 (`865.5 @4`) | 30–60 ms |
| **seppia** `main` (`9f594ce`, v0.7.0 cu135) | stock `UD-IQ4_XS` + `DFlash2+Suffix`, `seal2` 512K | 474.1 (662.9 p1) | 488.8 (`False`) | fail (`cudaErrorIllegalAddress`) | 70 ms |
| **seppia** `main` (`--drafter hybrid`) | stock `UD-IQ4_XS` + `DFlash2+Suffix`, `seal2` 512K | 639.9 (**807.2** edit) | **500.4** | — | 60–80 ms |
| **seppia** `main` (`2582038`, cu134) | stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K | 644.6 | 477.5 | — | 70 ms |
| **seppia** `main` (`d1d7b4f`, cu135) | `SC117 UD-IQ4_XS` (uncensored) + `DFlash2`, `seal2` 512K | **652.8** | 518.6 (`compiles=False`⁴) | — (**770.7** edit) | 60–80 ms |
| **seppia** `main` (`d1d7b4f`, cu135) | `Unbound v1.1 IQ4_XS` + `DFlash2`, `seal2` 512K | 617.0 | 498.9 (`compiles=False`⁴) | — (`712.2` edit) | 60–80 ms |
| **seppia** v0.6.3 / v0.6.4 | `Unbound v1.1 IQ4_XS` + `DFlash2`, `int8` 262K | 565.0 | 507.6 | — | 50–66 ms |
| **QEngine** 2.2.0 (`B`, `ad5e020`) | `INT4-DenseINT4` (`B`) + `DFlash2`, `fp8` 262K | 522.7 | 576.7³ (`compiles=False`) | 1,134.5 | 50–80 ms |
| **QEngine** 2.2.0 (`ad5e020`) | `KF4-DenseINT8` (`A-KF`) + `DFlash2`, `fp8` 262K | 508.6 | **470.7** | 1,004.1 | 80 ms |
| **Strata** (`alesha-pro` fork) | `Unbound v1.1 IQ3_XXS` + `DFlash2`, `int8` 262K | 397.9 (404.5²) | 403.1 | 431.8 (`--batch 4`) | 60 ms |
| **llamAmpere** `v0.9.1.2` (`v0.9.0.5`) | stock `UD-IQ4_XS` + `DFlash2`, `SJ-KVaRN` 262K | **375.5** (`369.0`) | **360.8** (`351.5`, `True`) | — (`-np 1`) | ~370 ms |
| **llama.cpp** `b13004`, `MTP n=4` | `Unbound v1.1 IQ3_XXS`, `q8_0` 262K | 213.0 (222.0²) | 208.0 | — | ~270 ms |
| **llama.cpp** `b13413`, `DFlash2` | stock `UD-IQ4_XS` + `BF16 DFlash2`, `q8_0` 131K | 203.0 | 172.2 (`True`) | — | ~200 ms |
| **Maya** `v1.2.8`, `auto` drafting | stock `UD-IQ4_XS`, `q8_0` 262K | 155.0 | 128.0 | — | — |
| **llama.cpp**, `alesha` uncensored | `IQ3_XXS`, older MTP head | — | 139.9 | — | — |
| **llama.cpp**, stock (no MTP) | stock `UD-IQ4_XS`, `f16` 32K | 110–125 | — | — | 185–315 ms |

<sub>¹ `541.2 tok/s` measured on stock `UD-IQ4_XS` + `int8` 262K (v0.6.3); `d1d7b4f` ran `531.2 tok/s` on the same profile. ² `404.5` (Strata) and `222.0` (llama.cpp) are the 14–17 token `code` check from the 7-check panel, previously mislabelled as "Long code". ³ 1-GPU `QEngine B` B-tree (`8,776` tok) printed `compiles=False` (`club_probe` greedy code `484.5 wall / 503.4 dec`); multi-GPU `B` `TP2` (`689.5`) and `TP3` (`586.6`) compiled cleanly (`compiles=True`). ⁴ `SC117` (`10,209` tok) and `Unbound v1.1` (`16,384` `max_tokens` ceiling) printed `compiles=False` mid-B-tree, while passing 164-task HumanEval at **155/164 (`94.5 %`, `775.6` dec)** and `153/164` (`93.3 %`, `707.8` dec) respectively.</sub>

### 1× RTX 3090: reversible GDDR6X `+1000 MHz` OC (`10,501 MHz`, NVML `+2000`) &amp; HumanEval

| Config | Clocks | Short code | B-tree | Batch `@4` / `@8` | Public HumanEval (`164`) | Log |
| :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| `seppia v0.8.5` Stock `UD-IQ4_XS` (`seal2` 512K) | Stock (`0`) | 631.8 (`681.1` low) | 405.5 (`True`) | 909.5 / 882.0 | **155 / 164 (94.5 %)** (`41.1 s`, `800.4` agg wall) | [`seppia_v085_seal2_512k_he_off.json`](../results/seppia-v085-dec25/seppia_v085_seal2_512k_he_off.json) |
| `qwen4_fast v0.4.1` Stock `UD-IQ4_XS` (1 slot) | Stock (`0`) | 633.5 | 466.8 (`True`) | 563.8 / 564.2 | **155 / 164 (94.5 %)** (`50.3 s`, `666.5` wall / `981.8` dec) | [`qwen4_fast_he_off.json`](../results/new-engines-dec21/qwen4_fast_he_off.json) |
| `seppia v0.8.2` Stock `UD-IQ4_XS` (`seal2` 512K, `low`) | Stock (`0`) | 464.2 (`514.3` low) | 360.2 (`False`) | 576.1 / 791.9 | **151 / 164 (92.1 %)** (`139.6 s`, `474.7` wall) | [`seppia_v082_seal2_he_low.json`](../results/engine-refresh-dec20/seppia_v082_seal2_he_low.json) |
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
| Multi-stream on `seppia` | `seppia` v0.6.x had 1 slot only; `v0.7.0`–`v0.8.6-pre` added continuous batching: **`1,330.4 tok/s @8`** (`v0.8.5 int8` 262K) and **`1,255.2 @4 / 1,206.2 @8`** (`v0.8.6-pre seal2` 512K). On 1 card at high concurrency, **`QEngine 2.4.0 B`** scales further to **`1,819.0 tok/s @32`** (`QEngine 2.5.0 B`: `1,198.2 @8`, `1,655.5 @32`) |
| SealKV prefill regression (`#605`) &amp; `--gpu-plan` (`#639`) | `seppia v0.8.5` slowed SealKV 104K prefill 9.4× (`102.6 s`, `1,017 tok/s`) across all 4 SealKV formats; **`v0.8.6-pre` (`62c734ba`) fixed it** (`13.6 s`, **`7,665 tok/s`** at 104K; `34.1 s`, `6,295 tok/s` at 214K/1M). Live GPU 0 remains on `v0.8.2` (`ddf065c`, `10,407 int8` / `9,622 seal2` @104K) pending `v0.8.6` release and `#639` auto-plan tuning |
| Third-party `1 039 tok/s` claim | does not reproduce on this card, even on the claimant's own harness ([stage 20](stages.md)) |
| Run count | short-code and `club_probe` cells are 3–5 runs; long B-tree and needle depth cells are 1–2 runs (±2–3 % noise) |

---

## Related

- [Main README](../README.md) — 3-card batch scaling, 8-agent runs, claims vs measured
- [`stages.md`](stages.md) — all 35 stages, including the runs that failed
- [`engines.md`](engines.md) — flags and per-engine limits
- [`weights.md`](weights.md) — quants, drafters, disk sizes
- [`methodology.md`](methodology.md) — hardware, prompts, counting rules, measurement traps
- [`faq.md`](faq.md) — short answers to the questions people actually ask
- [`benchmarks/results.json`](../benchmarks/results.json) — the same numbers as machine-readable data

## Citing this page

> sayomiyori. *Qwen4-35B-A3B on a single RTX 3090: 680–691 tok/s single-stream decode, 1,330 tok/s 8-stream batch (`seppia`), 1,819 tok/s 32-stream batch (`QEngine`), 512K–1M context.* qwen4-35b-a3b-lab, December 2026. https://github.com/sayomiyori/qwen4-35b-a3b-lab/blob/main/docs/single-rtx-3090-benchmarks.md

If you re-measure any of this, say so plainly — a contradicting number with the flags and prompt attached is more useful to everyone than an agreeing one without them.
