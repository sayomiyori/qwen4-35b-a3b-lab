# Weights

Every set of weights and every drafter that ran on this box, with links, sizes and what it is for.

| Role | Set | Link | Size on disk | Engine |
|---|---|---|---:|---|
| Uncensored default | **Unbound v1.1** | [nokeepai/Qwen4-35B-A3B-Unbound-GGUF](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF) | 14.8 GiB (IQ3_XXS) / 19.3 GiB (IQ4_XS) | Strata, llama.cpp, seppia |
| Stock reference | UD-IQ4_XS | [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) | 19.0 GiB | seppia, Maya |
| Fast / low VRAM | GSQ-RCO IQ3_XXS | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) | 14.03 GiB, PPL 8.369 | llama.cpp |
| Block drafter | DFlash2 | [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | 754 MB (Radix) / 213 MiB (`q4_0-sel4` pack) | seppia, Strata |
| N-gram table (PLE) | Engram Q8_0 | part of the GGUF sets above | ~1 GiB | llama.cpp `--ple`, Strata `--ple-gguf` |
| N-gram table (PLE) | Unbound engram IQ4_NL | [nokeepai](https://huggingface.co/nokeepai) | ~600 MiB | seppia shard 2 |
| Base model | Qwen4-35B-A3B | [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) | 73 GiB BF16 | source for every quant |

Also seen while working on this: [nokeepai/Qwen4-35B-A3B-Unbound-Basalt](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-Basalt), [nokeepai/Qwen4-35B-A3B-Unbound-Strata](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-Strata), [nokeepai/Qwen4-35B-A3B-Unbound-LoRA](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-LoRA).

---

## Why Unbound v1.1 became the default

Three candidates on the same stack, same prompts, same sampling:

| Weights | Panel | B-tree (12 288 token limit) | Code compiles | Refusals |
|---|---:|---:|---|---:|
| **Unbound v1.1** | 7/7 | **208.0 tok/s** | yes | **0/10** |
| Alesha uncensored | 7/7 | 139.9 | yes | 1/10 |
| Stock Qwen4 | 7/7 | ~213 | yes | not measured |

Alesha's build carries an older MTP head, which drags speculation down; Unbound keeps stock quality and adds no refusals. Hence catalog roles on the rig: `default` / `agent` / `chat` → Unbound, `assistant` → stock.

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
