# Weights

Every set of weights and every drafter that ran on this box, with links, sizes and what it is for.

| Role | Set | Link | Size on disk | Engine |
|---|---|---|---:|---|
| Single-card speed default | **Stock `UD-IQ4_XS`** | [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) | 19.0 GiB (+ 11.5 GiB engram shard) | seppia (`:8003` default), Maya |
| Uncensored GGUF | **Unbound v1.1** | [nokeepai/Qwen4-35B-A3B-Unbound-GGUF](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF) | 14.8 GiB (`IQ3_XXS`) / 19.3 GiB (`IQ4_XS`) | Strata (`:8095`), llama.cpp, seppia |
| QEngine native (`A-KF`) | **KF4-DenseINT8** | [bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine](https://huggingface.co/bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine) | ~18.9 GiB GPU + 20.8 GB host n-gram | QEngine 2.2.0 (`1×`, `TP2`, `TP3`, `--replicas 3`) |
| QEngine higher-TPS (`B`) | **INT4-DenseINT4** | [bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine](https://huggingface.co/bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine) | ~22.2–23.5 GiB GPU + 20.8 GB shared host n-gram | QEngine 2.2.0 (`1,134.5` @8 1×, `689.5` B-tree TP2, `2,704.3` @16 TP3, `4,037.5` @48 rep3; `151/164` = 92.1 % HumanEval vs `153/164` `A-KF`) |
| vLLM 2-card W4A16 | **W4A16-FP8PLE** | [Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE](https://huggingface.co/Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE) | 42.58 GiB (23.6 GiB GPU + 19 GiB FP8 PLE) | vLLM 0.34.0 (`TP2` / `PP2`) |
| Fast / low VRAM | `GSQ-RCO IQ3_XXS` | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) | 14.03 GiB, PPL 8.369 | llama.cpp |
| Block drafter | **DFlash2** | [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | 754 MB (`model.safetensors` / Radix) / 213 MiB (`q4_0-sel4` pack) | seppia, QEngine (`FLASH_DFLASH_MODEL`), Strata (1-card) |
| N-gram table (PLE) | Engram Q8_0 | part of the GGUF sets above | ~1 GiB | llama.cpp `--ple`, Strata `--ple-gguf` |
| N-gram table (PLE) | Unbound engram IQ4_NL | [nokeepai](https://huggingface.co/nokeepai) | ~600 MiB | seppia shard 2 |
| Base model | Qwen4-35B-A3B | [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) | 73 GiB BF16 | source for every quant |

Also seen while working on this: [nokeepai/Qwen4-35B-A3B-Unbound-Basalt](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-Basalt), [nokeepai/Qwen4-35B-A3B-Unbound-Strata](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-Strata), [nokeepai/Qwen4-35B-A3B-Unbound-LoRA](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-LoRA).

---

## Why stock `UD-IQ4_XS` leads speed while `Unbound v1.1` stays for zero-refusal runs

On `llama.cpp` (Stages 8–13), three GGUF candidates ran on the same stack, prompts and sampling:

| Weights | Panel | B-tree (12 288 token limit) | Code compiles | Refusals |
|---|---:|---:|---|---:|
| **Unbound v1.1** | 7/7 | **208.0 tok/s** (`507.6` on seppia) | yes | **0/10** |
| Alesha uncensored | 7/7 | 139.9 | yes | 1/10 |
| **Stock `UD-IQ4_XS`** | 7/7 | ~213 (`541.2` on seppia `int8`, `481.7` on `seal2` 512K) | yes | 1/10 |

Alesha's build carries an older MTP head, which drags speculation down. Between `Unbound v1.1` and stock `UD-IQ4_XS`, the Dec 10–12 A/B on `seppia` ([`seppia-512k-tuning.md`](seppia-512k-tuning.md)) showed that stock `UD-IQ4_XS` drafts **+18.7 % faster on short code** (`680.0` vs `540` at 512K `seal2`; **+12 %** geometric mean across a live 8-prompt session). Hence the current rig split: GPU 0 (`:8003`) serves stock `UD-IQ4_XS` for peak coding throughput, while GPU 2 (`:8095`, Strata) keeps `Unbound v1.1` when 0/10 refusals are required.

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
