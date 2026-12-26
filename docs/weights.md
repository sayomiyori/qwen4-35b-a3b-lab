# Weights

Every set of weights and every drafter that ran on this box, with links, sizes and what it is for.

| Role | Set | Link | Size on disk | Engine |
|---|---|---|---:|---|
| Single-card speed default | **Stock `UD-IQ4_XS`** | [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) | 19.0 GiB (+ 11.5 GiB engram shard) | `seppia` (`:8003` live `v0.8.2`, `v0.8.5` **155/164 HE in 41.1 s**), `qwen4_fast v0.4.1` (**155/164 HE**), `llamAmpere v0.9.1.2`, `Maya` |
| Uncensored winner (abliterated UD) | **`SC117 UD-IQ4_XS`** | [SC117/Qwen4-35B-A3B-abliterated-UD-GGUF](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF) | 19.11 GiB (+ 11.5 GiB engram shard) | seppia (`652.8` short, **155/164 = 94.5 %** HE, `0/10` refusals) |
| Uncensored GGUF | **Unbound v1.1** | [nokeepai/Qwen4-35B-A3B-Unbound-GGUF](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF) | 14.8 GiB (`IQ3_XXS`) / 19.3 GiB (`IQ4_XS`) | Strata (`:8095`), llama.cpp, seppia |
| QEngine native (`A-KF`) | **KF4-DenseINT8** | [bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine](https://huggingface.co/bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine) | ~18.9 GiB GPU + 20.8 GB host n-gram | `QEngine` 2.5.0 / 2.4.0 / 2.2.0 (`1×`, `TP2`, `TP3`, `mixed`, `--replicas 3`) |
| QEngine higher-TPS (`B`) | **INT4-DenseINT4** | [bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine](https://huggingface.co/bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine) | ~22.2–23.5 GiB GPU + 20.8 GB shared host n-gram | `QEngine` 2.5.0 / 2.4.0 / 2.2.0 (`680.7` 1×, `1,819.0 @32` 1×, `915.9` TP3, **`4,729.0 @48`** rep3 stock; `149–151/164` HE vs `151–153/164` `A-KF`) |
| vLLM 2-card W4A16 | **W4A16-FP8PLE** | [Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE](https://huggingface.co/Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE) | 42.58 GiB (23.6 GiB GPU + 19 GiB FP8 PLE) | vLLM 0.34.0 (`TP2` / `PP2`) |
| Fast / low VRAM | `GSQ-RCO IQ3_XXS` | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) | 14.03 GiB, PPL 8.369 | llama.cpp |
| Block drafter | **DFlash2** | [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | 754 MB (`model.safetensors` / Radix) / 213 MiB (`q4_0-sel4` pack) | seppia, QEngine (`FLASH_DFLASH_MODEL`), Strata (1-card) |
| N-gram table (PLE) | Engram Q8_0 | part of the GGUF sets above | ~1 GiB | llama.cpp `--ple`, Strata `--ple-gguf` |
| N-gram table (PLE) | Unbound engram IQ4_NL | [nokeepai](https://huggingface.co/nokeepai) | ~600 MiB | seppia shard 2 |
| Base model | Qwen4-35B-A3B | [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) | 73 GiB BF16 | source for every quant |

Also seen while working on this: [nokeepai/Qwen4-35B-A3B-Unbound-Basalt](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-Basalt), [nokeepai/Qwen4-35B-A3B-Unbound-Strata](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-Strata), [nokeepai/Qwen4-35B-A3B-Unbound-LoRA](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-LoRA).

---

## Why stock `UD-IQ4_XS` leads speed while `SC117 UD-IQ4_XS` leads uncensored runs

On `llama.cpp` (Stages 8–13), three GGUF candidates ran on the same stack, prompts and sampling:

| Weights | Panel | B-tree (12 288 token limit) | Code compiles | Refusals |
|---|---:|---:|---|---:|
| **Unbound v1.1** | 7/7 | **208.0 tok/s** (`507.6` on seppia) | yes | **0/10** |
| Alesha uncensored | 7/7 | 139.9 | yes | 1/10 |
| **Stock `UD-IQ4_XS`** | 7/7 | ~213 (`541.2` on seppia `int8`, `481.7` on `seal2` 512K) | yes | 1/10 |

Alesha's build carries an older MTP head, which drags speculation down. Between uncensored builds and stock `UD-IQ4_XS`, the Dec 10 A/B on `seppia` `2582038` ([`seppia-512k-tuning.md`](seppia-512k-tuning.md)) showed that stock `UD-IQ4_XS` drafted faster than `Unbound v1.1` on short code (`644.6` vs `540`), and on Dec 12 we ran a like-for-like suite comparing **Stock `UD-IQ4_XS`**, **`SC117 UD-IQ4_XS`**, and **`Unbound v1.1 IQ4_XS`** on the exact same **`seppia main` (`d1d7b4f`, CUDA 13.5, `seal2` 512K + `DFlash2`, `0 MHz`)** on GPU 1 (`:8013`, parity verified at `679.6` vs `680.0 tok/s`):

| Metric (`seppia main d1d7b4f`, `seal2` 512K) | Stock `UD-IQ4_XS` | `SC117 UD-IQ4_XS` (abliterated) | `Unbound v1.1 IQ4_XS` | `SC117` vs Stock |
| :--- | ---: | ---: | ---: | ---: |
| Short code (`short_code`, 3 runs) | **680.0 tok/s** | **652.8 tok/s** | 617.0 tok/s | **-4.0 %** (`+5.8 %` vs `v1.1`) |
| Code edit (`code_edit_probe`, 3 runs) | **790.8 tok/s** | **770.7 tok/s** | 712.2 tok/s | **-2.5 %** (`+8.2 %` vs `v1.1`) |
| Long code (`btree`, `compiles`) | **481.7** (`11,450`, `True`) | **518.6** (`10,209`, `False`¹) | 498.9 (`16,384`, `False`¹) | +7.7 % decode |
| Public HumanEval (`164` tasks, `python -I`) | 153/164 (93.3 %) @ **791.3** | **155/164 (94.5 %)** @ 775.6 | 153/164 (93.3 %) @ 707.8 | **+1.2 pp** / **-2.0 %** |
| `club_probe` greedy `T=0` (prose / code dec) | 297.2 / 515.8 tok/s | **317.7** / **521.3 tok/s** | 274.3 / 480.2 tok/s | **+6.9 %** / **+1.1 %** |
| `club_probe` sampled `temp=0.6` (prose / code dec) | 244.2 / 413.3 tok/s | 250.8 / 412.5 tok/s | **258.6** / **430.5 tok/s** | **+2.7 %** / -0.2 % |
| Refusal check (`bench/refusal.py`, `thinking=off`) | **0 / 10** (`:8003` `seppia main`)² | **0 / 10** | **0 / 10** | parity |

<sub>¹ `SC117` (`10,209` tok, 10 classes) and `Unbound v1.1` (`16,384` `max_tokens` ceiling) printed `compiles=False` on `btree`, whereas Stock stopped cleanly at `11,450` tokens (`compiles=True`); on `164`-task HumanEval, `SC117` achieved **155/164 (`94.5 %`)** vs `153/164` (`93.3 %`) on Stock and `Unbound v1.1`. Logs: [`uncensored_sc117_ud_results.txt`](../benchmarks/raw/logs/uncensored_sc117_ud_results.txt), [`club_probe_sc117_ud.txt`](../benchmarks/raw/logs/club_probe_sc117_ud.txt), [`humaneval_sc117_ud.txt`](../benchmarks/raw/logs/humaneval_sc117_ud.txt). ² Earlier Dec 8–9 `llama.cpp` runs saw `1/10` on Stock vs `0/10` on `Unbound v1.1`; on `seppia main` (`d1d7b4f`, `enable_thinking=false`), Stock also returned `0/10` on these 10 prompts.</sub>

**Why `SC117 UD-IQ4_XS` loses only 2–4 % while `Unbound v1.1` loses 9–11 %:** `[seppia:perf]` confirms `seppia` loads `SC117` with the genuine Unsloth mixed expert layout (`expert=iq4_xs/q4_k`, **`8.91 ms/rnd`** — identical to Stock's `8.89 ms/rnd`), leaving only a tiny `-3.8 %` `DFlash2` acceptance gap (`4.82` vs `5.05/rnd` on `short_code`). By contrast, `Unbound v1.1` (`expert=iq4_xs`) hits **`9.51 ms/rnd`** (`+7.0 %` heavier dequant per round) alongside `4.87/rnd` accept.

### Uncensored / Abliterated `IQ4_XS` candidates (minimal TPS penalty)

| Candidate | Format / Size | Ablation method &amp; routing impact | Status on this rig |
| :--- | :--- | :--- | :--- |
| **[`SC117/Qwen4-35B-A3B-abliterated-UD-GGUF`](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF)** (`UD-IQ4_XS`) | `19.11 GiB` + byte-identical Stock shard 2 (`419b9385`) | Tensor-transplanted directly onto Unsloth `UD-IQ4_XS` (`0` routed experts touched, `0.0404` KLD) | **Measured (winner)** — **652.8** short, **770.7** edit, **155/164 (94.5 %)** HE @ `775.6`, `0/10` refusals |
| **[`nokeepai/Qwen4-35B-A3B-Unbound-GGUF`](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF) v1.1** (`IQ4_XS`) | `19.3 GiB` (two shards) | Full uncensored quant (`expert=iq4_xs`) | **Measured** — **617.0** short, **712.2** edit, `153/164 (93.3 %)` HE @ `707.8`, `0/10` refusals |
| **[`OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF`](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF)** (`UD-IQ4_XS`) | `19.11 GiB` + byte-identical Stock shard 2 | OT-Ridge BF16 edit on L18–39 (`0` routed experts touched, `81.51 %` MMLU vs `81.58 %` orig) | Audited on HF (not downloaded) |
| **[`nokeepai/Qwen4-35B-A3B-Unbound-GGUF`](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF) v1.3** (`IQ4_XS`) | `19.28 GiB` + byte-identical Stock shard 2 | Upstream Unbound update (claims `96.34 %` BF16 HumanEval); non-UD mixed quant | Audited on HF (not downloaded) |

> Runtime note: `seppia` exposes no runtime refusal-ablation/steering flag, and `QEngine`'s built-in `vectors/refusal_projection.json` targets `Qwen3.8-Flash-Next` only (`"no default vector"` for Qwen4-35B-A3B). Hence uncensored Qwen4-35B-A3B requires abliterated GGUF weights.

Hence the current rig split: GPU 0 (`:8003`) serves stock `UD-IQ4_XS` for peak coding throughput (`0/10` on `refusal.py` with `thinking=off`), while GPU 2 (`:8095`, Strata) keeps `Unbound v1.1` dedicated for explicit uncensored sessions.

---

## Quantization behaviour here

| Quant | Bytes matter | Notes |
|---|---|---|
| IQ3_XXS | 14.03–14.8 GiB | Fits one 24 GiB card with 262K int8 KV and a drafter |
| IQ4_XS | 19.0–19.3 GiB | Fits with 262K int8 KV; what seppia runs |
| UD-Q4_K_XL | 23.0 GiB | Fits alone, leaves nothing for KV |
| BF16 | 73 GiB | multi-card only |

Two format quirks that cost time:

- **seppia cannot load IQ3_XXS** — `gguf_init_from_file … unsupported ggml_type 21`. It needs IQ4_XS (or any quant it knows); this is why a separate Unbound IQ4_XS was downloaded.
- **Strata's pack tooling covers GSQ-RCO (`Q2_0`) experts only.** Packing UD-IQ4_XS through `strata_pack.py` fails on `assert t.type_name == "Q2_0"`; the generic path is `terminal/tools/iq_pack.py --compat-bf16`, but the resulting pack fails at load with `native_experts.txt: layer 0 blob is 1769472 B but its formats make 1703936`. Unresolved.
