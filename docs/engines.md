# Engines

Every engine I actually ran on this box, in the order it earned its place. Links point at the exact upstream I used or the closest matching release.

| Engine | Upstream | Version used | License | Role here |
|---|---|---|---|---|
| seppia | [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) | current `main`, sm_86 build | see repo | single-stream leader |
| Strata (fork) | [alesha-pro/Strata](https://github.com/alesha-pro/Strata) | `ead3842`, sm_86 build | MIT (fork of MIT) | batch / multi-card leader |
| Strata (upstream) | [Niko1221/Strata](https://github.com/Niko1221/Strata) | 0.2.28 / Control 0.1.75.1 | MIT | base of the fork above |
| llama.cpp | [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | b13004 | MIT | fallback and reference |
| Maya | [mw00/project-maya](https://github.com/mw00/project-maya) | v1.2.8 (`maya-qwen4moe`) | repo licenses, see `LICENSES.md` | tested, not adopted |
| vLLM | [vllm-project/vllm](https://github.com/vllm-project/vllm) | 0.34.0 | Apache-2.0 | TP2 path, in progress |

---

## seppia

**Link:** https://github.com/sfumato-ai/seppia

Bare-metal C++20/CUDA engine, single binary, sm_86 build. Its edge is the block drafter and the KV format:

| Feature | Flag | What it did here |
|---|---|---|
| DFlash2 block drafter | `--drafter dflash2 --drafter-path ./dflash2-radix` | the reason long code runs at 507.6 |
| Int8 KV | `--quant kv=int8` | 512K context inside 20.6 GiB |
| Host-side table | `--embed-host` | keeps the n-gram table out of VRAM |
| SealKV (2-bit) | `--quant kv=seal2` | needed for 1M; on sm_86 it crashes in generation |
| Native MTP | `--drafter mtp` | zero extra download, slightly slower than DFlash2 here |

Measured: **565** short code, **507.6** long code, **541.2** on stock UD-IQ4_XS, prefill **7 688** at 100K, decode **185** at 100K, **177** at 487K, prefix-cache TTFT **0.00 s** on a repeated 5 098-token prompt.

Known limits on this box: 1M context crashes the GPU (`cudaErrorIllegalAddress`, recovered by `nvidia-smi -r -i 2`), no batch slots — it serialises concurrent requests (4 streams gave the same aggregate as 1).

---

## Strata (alesha-pro fork)

**Link:** https://github.com/alesha-pro/Strata · **upstream:** https://github.com/Niko1221/Strata

The only engine here that both batches and splits across cards, which is why it owns the concurrency numbers.

| Feature | Flag | What it did here |
|---|---|---|
| Batch slots | `--batch 8 --batch-groups auto` | 829.5 aggregate over 8 streams |
| Layer split | `--layer-split auto` | fits the model over 3 cards, ~7–13 GiB each |
| DFlash2 | `--draft dflash2 --draft-model …-q4_0-sel4.pack` | 403–404 on one card |
| MTP (built in) | fallback when DFlash2 refuses | what batch mode actually runs |
| Prefix cache | on by default | TTFT 1.22 → 0.06 s |

Measured: **397.9** single-slot, **404.5** code, **403.1** B-tree, **829.5** over 8 streams on 3 cards, 512K loads at 22.3 GiB.

Two hard-won facts:

```text
1. `serve` has NO --gpus flag.  `--gpus` exists on `generate` only.
   Cards are chosen exclusively through CUDA_VISIBLE_DEVICES.
   Passing --gpus makes the engine exit with usage text and no explanation.

2. DFlash2 does NOT start under a layer split
   ("Drafting: MTP (DFlash2 didn't start)"), so batch mode runs MTP instead
   and single-stream falls to 173.5 tok/s.
```

Their published 1 039 tok/s did not reproduce here even on their own benchmark harness — see [stages.md](stages.md) stage 20.

---

## llama.cpp

**Link:** https://github.com/ggml-org/llama.cpp · **build:** b13004

Reference implementation, no surprises, no speed. On this box stock settings give 110–134 tok/s; my build with MTP `n=4` and engram offload reaches **213** short / **208** B-tree.

| Tuning | Effect |
|---|---|
| MTP `n=4` | 134 → 213 |
| `--ple` with engram Q8_0 | frees VRAM, keeps the n-gram table |
| GSQ-RCO IQ3_XXS | ~3.7 GiB saved versus UD-IQ4_XS |

Cannot run 512K on a 24 GiB card: KV does not fit beside 20.5 GB of weights.

---

## Maya

**Link:** https://github.com/mw00/project-maya · **engine:** `maya-qwen4moe` v1.2.8

Studied and benchmarked, not adopted. A/B of its drafting modes on one card (three runs each, ±0.3 tok/s):

| `--drafting` | tok/s |
|---|---:|
| `off` | 127.0 |
| `lookup` | 127.4 |
| `mtp` | 141.1 |
| `auto` | **155.0** |

Same prompt on the same card: seppia **564.9**, Strata **392.1**. Quality was fine (B-tree compiled, all 10 classes present, refusals 0/10), the engine is simply 2.5–3.6× behind.

Launch facts worth keeping:

```bash
# --gpus 1 with CUDA_VISIBLE_DEVICES=1 fails:
#   "q4g_ctx: device 1 is not available (the runtime has 1)"
# choose the card with the environment variable only
CUDA_VISIBLE_DEVICES=1 MAYA_Q4_GPU_SCALE=auto \
  ./.venv/bin/python maya.py --config maya-qwen4-gpu1.json --port 8090
# the engine binary speaks a stdin/stdout protocol; HTTP comes from maya.py
```

Its `--ablate` refusal-direction vector (a control vector, no weight edit) is the one idea worth stealing for other engines.

---

## vLLM

**Link:** https://github.com/vllm-project/vllm · **recipes:** [lulakien/qwen4-35b-a3b-2x3090](https://github.com/lulakien/qwen4-35b-a3b-2x3090), [tonyd2wild/Qwen4-35B-A3B-RTX3090](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090)

Staged for TP2 but not benchmarked yet. What is confirmed on this box:

| Check | Result |
|---|---|
| vLLM version | 0.34.0 in `~/.local/share/ailab/vllm` (torch 2.14.0+cu130) |
| Marlin kernels | `marlin_gemm`, `gptq_marlin_moe_repack`, `compressed_tensors_wNa16 → marlin` present |
| sm_86 | `MarlinLinearKernel.get_min_capability() = 75` — passes |
| Blocker | `model_type=qwen4_moe` unknown to both transformers 5.22.2 and vLLM 0.34.0; patched to `qwen4_exp` in a copy of `config.json` |
| PLE table | 19.1 GiB offloaded to NVMe via `--engram-config.disk_offload true`, so TP2 fits 2×24 GiB |

Target numbers to beat, from their published recipes: 546 code single-stream, 1 026 over 4 streams, 1M context with FP8 KV.

---

## Reviewed, not run

| Project | Link | Why it is in this list |
|---|---|---|
| kaiLLM | [the-kaitchup/kaiLLM](https://github.com/the-kaitchup/kaiLLM) | W8A8 prefill kernels, `--dspark`, prefix caching claims (5.5–27× TTFT) |
| NInfer-3090 | [ashalliants/ninfer-3090](https://github.com/ashalliants/ninfer-3090) | INT8 mixers, register gate/up kernels, MTP + DFlash2 |
| NInfer (16 GB) | [Ryan-gsq/ninfer-…](https://github.com/Ryan-gsq/ninfer-16g-5070ti-5080-5090-qwen3.8-27b-gsq-rco) | upstream is 5070 Ti / 5080 / 5090 only |
| llamAmpere | [JakeATX/llamAmpere](https://github.com/JakeATX/llamAmpere) | llama.cpp fork tuned for Ampere, DFlash2 auto-detect |
| HyperQwen | [syv-ai/HyperQwen](https://github.com/syv-ai/HyperQwen) | the only one claiming 96-way concurrency |
| Mooncake | [kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake) | KV pool / disaggregated serving, conceptual only |
| QEngine | [bpx03/QEngine](https://github.com/bpx03/QEngine) | 3-card tuning, D3 two-card prefill |
