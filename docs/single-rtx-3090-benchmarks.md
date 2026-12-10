# Qwen4-35B-A3B on a single RTX 3090

Everything on this page ran on **one** RTX 3090 (24 GiB, `sm_86`, 350 W stock, no overclock). No second card, no NVLink, no host-side tensor parallel. If you are deciding whether a 35B MoE fits on the card you already own, this is the page to read.

The multi-card numbers live in the [main README](../README.md#benchmarks); the chronological log with every failed attempt is [`stages.md`](stages.md).

---

## Results at a glance

| Metric | Result | Conditions |
| :--- | ---: | :--- |
| **Peak decode, short code** | **644.6 tok/s** | `seppia` main `cu134`, stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K |
| **Decode, long code (B-tree, 8 946 tok out)** | **477.5 tok/s** | `seppia` main `cu134`, stock weights, TTFT 70 ms |
| Decode, long code, uncensored set | **507.6 tok/s** | `seppia`, `Unbound IQ4_XS` + `DFlash2`, `int8` 262K |
| Decode, free text | **251.3 tok/s** | 800-word essay, stock weights; drafter misses on non-copyable prose |
| Prefill at 100K prompt | **7 688 tok/s** | `int8` KV, 2 needles found |
| Decode at 100K depth | **185 tok/s** | TTFT excluded from the count |
| Prefill at 487K prompt | **5 129 tok/s** | 512 000-token window, `int8` KV |
| Decode at 487K depth | **177 tok/s** | 2/2 needles, 20.6 GiB VRAM |
| Deepest verified context | **512K** | 487 131 tokens prefilled, both needles recalled |
| Prefix-cache hit (5 098 tokens re-sent) | **TTFT 0.00 s** | 0.61 s → 0.00 s, 255× |
| VRAM at 512K | **20.6 / 24 GiB** | weights + `int8` KV + drafter |
| TTFT, short prompt | **50–66 ms** | greedy, thinking off |
| Refusals, 10 borderline prompts | **0 / 10** | Unbound v1.1 |
| Code compiles (B-tree + 6 unittest classes) | **pass** | seppia, Strata, llama.cpp, Maya |

Short version: **a single 3090 is not the bottleneck for a 35B MoE**. 644.6 tok/s on code generation is roughly 4–5× what a stock `llama.cpp` build gives on the same card, and the 512K window fits with 3.4 GiB to spare.

---

## Exact configuration behind each number

Nothing here is a tuned or overclocked result. One cell = one run unless the row says otherwise.

| Item | Value |
| :--- | :--- |
| Model | `Qwen/Qwen4-35B-A3B` — 35B MoE, ~3B active per token, 20B n-gram (engram) table on NVMe/RAM, 0 GiB VRAM for the table |
| Weights (default) | `nokeepai/Qwen4-35B-A3B-Unbound-GGUF` **v1.1**, `IQ4_XS`, 19.3 GiB, two shards (second shard = engram table) |
| Weights (stock reference) | `unsloth/Qwen4-35B-A3B-GGUF` **`UD-IQ4_XS`**, 19.0 GiB |
| Weights (low-VRAM) | `IQ3_XXS`, 14.8 GiB — used for Strata and llama.cpp rows |
| Drafter | `RadixArk/Qwen4-35B-A3B-Dflash2` (`DFlash2`), 754 MB Radix pack / 213 MiB `q4_0-sel4` |
| Engine | `seppia` **v0.6.3**, `sm_86` build ([sfumato-ai/seppia](https://github.com/sfumato-ai/seppia)) |
| Engine (comparison rows) | `Strata` fork **`ead3842`**, `llama.cpp` **`b13004`**, `Maya` **v1.2.8** |
| KV cache | `int8` (`--quant kv=int8`); `seal2` (2-bit) only for the 1M attempt |
| Context window | 262 144 for the throughput rows, 524 288 for the depth rows |
| GPU | 1× NVIDIA RTX 3090, 24 GiB, `sm_86`, 350 W stock limit, no overclock |
| Host | AMD EPYC 7543, 503 GiB RAM, NVMe 915 GiB (engram table served from page cache) |
| OS / CUDA | Linux, CUDA 12.8+ |
| GPU driver | **580.178.04** (identical on all three cards, `nvidia-smi` stock, no MIG, no persistence-mode tuning) |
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

| Engine | Weights | Short code | Long code | B-tree | TTFT |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **seppia** main `cu134` | stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K | **644.6** | **477.5** | - | **70 ms** |
| **seppia** v0.6.4 | `Unbound v1.1 IQ4_XS` + `DFlash2`, `int8` 262K | 565 | 507.6 | - | 50-66 ms |
| **seppia** v0.6.4 | stock `UD-IQ4_XS` + `DFlash2`, `seal2` 512K | 640.9 | 475.4 | - | 60 ms |
| **Strata** (`alesha-pro` fork) | `Unbound v1.1 IQ3_XXS` + `DFlash2` | 398 | 404.5 | 403.1 | 60 ms |
| **llama.cpp** `b13004`, `MTP n=4` | `Unbound v1.1 IQ3_XXS` | 213 | 222 | 208 | ~270 ms |
| **llama.cpp**, stock (no MTP) | `UD-IQ4_XS` | 110–125 | — | — | 185–315 ms |
| **Maya** `v1.2.8`, `auto` drafting | stock `UD-IQ4_XS` | 155 | — | 128 | — |
| **llama.cpp**, `alesha` uncensored | `IQ3_XXS`, older MTP head | — | — | 139.9 | — |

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
- **`seal2` KV is a 1M feature, not a 512K feature.** On `sm_86` the 1M attempt loads and then dies in generation with `cudaErrorIllegalAddress`; recovery is `nvidia-smi -r -i <gpu>`. 512K on `int8` is stable.

---

## Where it stops

| Limit | Detail |
| :--- | :--- |
| 1M context | available with `seal2`: 1 021 463 tokens prefilled, prefill 3 834 tok/s, decode 166, needles 2/2, VRAM 20.2 GiB. On `int8` the same load crashes during generation (`qsa_indexer.cu:1409`, `qwen4.cpp:871`) - that is an `int8`-KV defect, not the model's |
| HumanEval and other public suites | never run here — no number is implied |
| Vision | the model accepts images; that path was not tested |
| 256K+ throughput | seppia has no batch slots, so concurrent requests serialise; one card = one stream |
| Third-party `1 039 tok/s` claim | does not reproduce on this card, even on the claimant's own harness ([stage 20](stages.md)) |
| Run count | most cells are 1 run; treat ±3 % as noise, not as a projection |

---

## Related

- [Main README](../README.md) — 3-card batch scaling, 8-agent runs, claims vs measured
- [`stages.md`](stages.md) — all 21 stages, including the runs that failed
- [`engines.md`](engines.md) — flags and per-engine limits
- [`weights.md`](weights.md) — quants, drafters, disk sizes
- [`methodology.md`](methodology.md) — hardware, prompts, counting rules, measurement traps
- [`faq.md`](faq.md) — short answers to the questions people actually ask
- [`benchmarks/results.json`](../benchmarks/results.json) — the same numbers as machine-readable data

## Citing this page

> sayomiyori. *Qwen4-35B-A3B on a single RTX 3090: 644.6 tok/s decode, 512K context.* qwen4-35b-a3b-lab, December 2026. https://github.com/sayomiyori/qwen4-35b-a3b-lab/blob/main/docs/single-rtx-3090-benchmarks.md

If you re-measure any of this, say so plainly — a contradicting number with the flags and prompt attached is more useful to everyone than an agreeing one without them.


---

**Update (10 Dec 2026):** the numbers above are now the stock-weight, `cu134`-build configuration. What moved them, and what did not, is in [`seppia-512k-tuning.md`](seppia-512k-tuning.md): the weight set was worth +18.7 %, the build +1.6 %, and the flags nothing. 1M context is verified on stock weights too (974 063-token prompt, needles 2/2, 136 tok/s decode, 23.4 GiB VRAM).
