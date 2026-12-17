# Engines

Every engine I actually ran on this box, in the order it earned its place. Links point at the exact upstream I used or the closest matching release.

| Engine | Upstream | Version used | Verified | License | Role here |
|---|---|---|---|---|---|
| seppia | [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) | **`main` `d1d7b4f`** (live GPU 0) &amp; **`main` `9f594ce` (`v0.7.0`)** | 2026-12-17 | BUSL-1.1 | 1-GPU single-stream &amp; 512K–1M leader (**691.2 / 680.0 tok/s** on `d1d7b4f`; `957.6 @8` `int8` on `9f594ce`) |
| QEngine | [bpx03/QEngine](https://github.com/bpx03/QEngine) | **2.4.0** (`b6e103c`, CUDA 13.5) &amp; 2.2.0 (`ad5e020`) | 2026-12-17 | see repo | 1–3 GPU &amp; multi-stream leader (**674.3** 1× `B`, **1,819 @32** 1×, **915.9** TP3 `B`, **4,729.0** @48 `--replicas 3` stock) |
| Strata (fork) | [alesha-pro/Strata](https://github.com/alesha-pro/Strata) | commit **`ead3842d1a8f8020e54ddaa24da26d77bce071ca`** (2026-12-07), `sm_86` build | 2026-12-09 | MIT (fork of MIT) | uncensored GGUF 512K &amp; 3-card layer split (`829.5` @8) |
| Strata (upstream) | [Niko1221/Strata](https://github.com/Niko1221/Strata) | 0.2.28 / Control 0.1.75.1 | 2026-12-08 | MIT | base of the fork above |
| llama.cpp | [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | **b13413** (`DFlash2` 131K) &amp; **b13004** (`MTP n=4` 262K) | 2026-12-17 | MIT | fallback and reference (`203.0` `DFlash2` / `213.0` `MTP n=4`) |
| llamAmpere | [JakeATX/llamAmpere](https://github.com/JakeATX/llamAmpere) | **v0.9.0.5** (`cuda12`, `sm_86`) | 2026-12-17 | MIT | Ampere-tuned `llama.cpp` fork (`369.0` short / `351.5` B-tree with `DFlash2` + `SJ-KVaRN 4/4`) |
| Maya | [mw00/project-maya](https://github.com/mw00/project-maya) | **v1.2.8** (`maya-qwen4moe`), HEAD `78a5659` | 2026-12-09 | repo licenses, see `LICENSES.md` | tested, not adopted (`155 tok/s`) |
| vLLM | [vllm-project/vllm](https://github.com/vllm-project/vllm) | **0.34.0**, torch 2.14.0+cu130 | 2026-12-09 | Apache-2.0 | 2-card W4A16 PP2 reference (`1,697.4` @24, 8K ctx) |

"Verified" is the date the version was read off the running binary or checkout on the benchmarking host, not the release date. Where an engine was not built from a git checkout (seppia ships a binary), the version string is all there is — pin the release tarball, not `main`, or you will not reproduce these numbers later.

---

## seppia

**Link:** https://github.com/sfumato-ai/seppia

Bare-metal C++20/CUDA engine, single binary, sm_86 build. Its edge is the block drafter and the KV format:

| Feature | Flag | What it did here |
|---|---|---|
| DFlash2 block drafter | `--drafter dflash2 --drafter-path ./dflash2-radix` | **691.2** short (`int8` 262K), **680.0** short / **481.7** B-tree (`seal2` 512K) |
| Int8 KV | `--quant kv=int8` | fastest 262K short-code profile; 512K fits in `20.6 GiB`, **crashes at 1M** (`qsa_indexer.cu:1409`) |
| Host-side table | `--embed-host` | keeps the 20B n-gram table out of VRAM |
| SealKV (2-bit) | `--quant kv=seal2` | **stable at 512K (`19.6–21.2 GiB`) and 1M** (`974K` stock `136 tok/s`, `22.8 GiB`, 2/2 needles) |
| Native MTP | `--drafter mtp` | zero extra download, slower on short code and collapses (`0.01` accept) at 100K depth |

Measured on `main` `d1d7b4f` (CUDA 13.5, `l2_hints: true`): **691.2** short code (`int8` 262K, stock `UD-IQ4_XS`), **680.0** short code and **481.7** B-tree (`seal2` 512K, stock `UD-IQ4_XS`), **297.2** greedy narrative (`244.0` @`temp=0.6`). Earlier `v0.6.3` / `v0.6.4` runs: **565 / 507.6** on `Unbound IQ4_XS`, **541.2** B-tree on stock `int8` 262K, prefill **7 688** at 100K (`int8`), real-text decode **246** at 132K and **231** at 484K (`seal2`), **136** at 974K (1M `seal2`, 2/2 needles), prefix-cache TTFT **0.00 s** on a repeated 5 098-token prompt.

Known limits on this box: on `d1d7b4f`, **1M on `int8` KV** crashes during generation (`qsa_indexer.cu:1409`, recovered via `nvidia-smi -r`; use `seal2` for 1M) and `seppia` has **no batch slots**. Testing `main` `9f594ce` (`v0.7.0`, Dec 17) adds `--max-batch` (`957.6 tok/s @8` on `int8` 262K with `slots=2`, and cleanly rejects `int8` 1M at startup), but drops 1-stream short code (`534.6` `int8`, `474.1` avg `seal2`) and hits `cudaErrorIllegalAddress` on `seal2` 512K at `@4` (`slots=12`, `verify_rows=48`). Live GPU 0 remains on `d1d7b4f`.

---

## Strata (alesha-pro fork)

**Link:** https://github.com/alesha-pro/Strata · **upstream:** https://github.com/Niko1221/Strata

The only GGUF engine here that both batches (`--batch`) and layer-splits across cards (`--layer-split`), while `QEngine 2.2.0` owns the multi-card throughput records.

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

Measured on 2026-12-09 with the 42.58 GiB W4A16 checkpoint, vLLM 0.34.0, torch 2.14.0+cu130, Marlin WNA16 MoE kernels, PLE (19 GiB) offloaded to disk. Two cards are mandatory, and the two parallel layouts trade single-stream speed for aggregate throughput in opposite directions:

| Layout | ctx / slots | 1 stream | 4 streams | 8 streams | 24 streams |
| :--- | :--- | ---: | ---: | ---: | ---: |
| TP2 | 262,144 / 8 | **226.5** | 337.8 | 745.2 | — |
| PP2 | 32,768 / 8 | 182.2 | — | 853.4 | — |
| PP2 | 8,192 / 24 | 170.2 | 539.7 | 854.9 (16 → 1,423.7) | **1,697.4** |

What this means in practice:

- **vLLM is 2.5× slower than seppia per stream** (226.5 vs 565) and **2× faster in aggregate** (1,697 vs 829.5) — but the aggregate comparison is not fair either: seppia has no batch slots at all, and vLLM's 1,697 comes from 24 slots at an 8K window, not a 256K working history.
- **TP1 cannot run here**: 23.08 GiB of weights on a 23.56 GiB card leaves no room for KV ([log](../logs/engines/vllm-tp1-oom.log)).
- **1M does not fit**: KV capacity at 262,144 is 487,709 tokens, four times short. The published 1M recipe from the upstream table cannot be reproduced on 24 GiB cards without FP8 KV and a shorter window than advertised.
- **`--chat-template` is mandatory**: the checkpoint ships no template, and transformers ≥4.44 refuses to guess (`400: default chat template is no longer allowed`). A copy with `{% generation %}` stripped lives in [`scripts/`](../scripts) notes and in `docs/setup.md`.
- **MTP is accepted well**: 2.64 tokens per step, 81.8 % average acceptance.
- **PLE disk offload costs nothing during decode**: 0 MiB read from NVMe over a 5 s decode window, the 19 GiB table sits in page cache.

Aggregate ceiling is around **1,700 tok/s**; at 48 slots it does not grow (1,687.9) and extra requests run at ~35 tok/s each. That ceiling matches the PCIe-only topology: two cards, no P2P (`nvidia-smi topo -p2p` reports `CNS` for every pair), so every pipeline stage boundary crosses the host.

---

## QEngine 2.4.0 / 2.2.0 (single-GPU, tensor parallel, mixed 2+1, and 3-replica fleet)

**Link:** https://github.com/bpx03/QEngine · **builds:** **2.4.0** (`b6e103c`, CUDA 13.5, adaptive DFlash2 `0..7`, FP16 DeltaNet state, 32 slots on 1–2 GPUs) and 2.2.0 (`ad5e020`), checkpoints `A-KF` &amp; `B` + `RadixArk/Qwen4-35B-A3B-Dflash2`.

**QEngine 2.4.0 (`b6e103c`, stock clocks, BAR1 P2P OK):**

| Layout (262K ctx) | Checkpoint | Short code | B-tree / `club` code (`0.6`) | `@8` | `@16` | `@32` | `@48` / `@64` |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1× 3090 (`--devices 0`) | `A-KF` | 571.1 | `479.3 / 487.7` (`club`) | 1,029.5 | 1,390.2 | **1,685.1** | — |
| **1× 3090 (`--devices 0`)** | **`B`** | **674.3** (691.5 peak) | — | **1,186.5** | **1,550.5** | **1,819.0** | — |
| TP2 (`0,1`, BAR1 P2P) | `A-KF` | **830.8** | `654.1 / 669.8` (`club`) | 1,770.1 | 2,486.9 | 2,775.4 | — |
| **TP2 (`0,1`, BAR1 P2P)** | **`B`** | **833.2** (861.0 peak) | **758.1** (`compiles=False`) | **1,840.1** | **2,496.4** | **2,829.8** | — |
| `--replicas mixed` (`2+1`) | `B` | **845.1** | — | **2,014.1** | **2,781.4** | 2,953.4 | 3,183.1 (@48) |
| TP3 (`0,1,2`, `--replicas 0`) | `A-KF` | 769.6 | `698.0 / 715.0` (`club`) | 1,908.8 | **2,738.4** | 2,694.5 | — |
| **TP3 (`0,1,2`, `--replicas 0`)** | **`B`** | **915.9** (953.2 peak) | — | 1,743.2 | **2,731.7** | **2,818.0** | — |
| **`--replicas 3` (`0,1,2`)** | **`B`** | **677.2** | — | 1,791.6 | 2,666.0 | **3,859.1** | **4,729.0** (@48) · **4,040.6** (@64) |

Earlier **QEngine 2.2.0 (`ad5e020`)** baseline:

Unlike our initial Dec 10 run (which omitted `<model_dir>/dflash2` and fell back to `MTP` without PCIe P2P; see [Issue #1](https://github.com/sayomiyori/qwen4-35b-a3b-lab/issues/1)), Qwen4-35B-A3B has its own native `DFlash2` drafter in `src/flash/flash_dfl.cuh` (`[flash] DFlash2 drafter: 0.27 GB per card`) across **1 card, TP2, TP3, and `--replicas 3`**:

| Layout (`A-KF` + `DFlash2`, 262K ctx) | P2P | Short code | B-tree (9–11K) | `club` code (`temp=0.6`) | Aggregate `@8` | Aggregate `@16` | Aggregate `@32` |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1× 3090 (`--devices 0`) | — | 508.6 | 470.7 | 436.5 | **1 004.1** | — | — |
| TP2 (`0,1`, host `D3`) | `CNS` | 557.6 | 504.4 | 472.7 | 1 206.8 | 1 514.6 | — |
| **TP2 (`0,1`, BAR1 P2P)** | **`OK`** | **686.0** | **591.6** | **601.6** (`613.8` dec) | **1 629.0** | **2 308.1** | — |
| TP3 (`0,1,2`, `FLASH_PAR=tp`) | `CNS` | 588.8 | 497.3 | 522.1 | 1 301.4 | 1 626.3 | — |
| **TP3 (`0,1,2`, BAR1 P2P)** | **`OK`** | **734.6** | **571.8** | **625.7** (`636.9` dec) | **1 889.7** | **2 610.3** | — |
| **`--replicas 3` (48 dynamic slots)** | — | 439.4¹ | — | — | **1 666.9** | **2 320.8** | **3 425.6** (`3 026.8` @24) |

<sub>¹ 400-token batch wave at 1 stream.</sub>

- **Upstream `607.7 code / 396.3 narrative` TP2 claim reproduces cleanly** once `DFlash2` and BAR1 P2P (`26.37 GB/s`) are active: **601.6 tok/s wall (613.8 decode)** on `club-3090` `temp=0.6` code and **398.7 wall (402.8 decode)** on narrative.
- **Fastest single-stream AND fastest fleet engine on 2–3 cards**: `A-KF` TP3 + BAR1 P2P reaches **734.6 tok/s** solo (`93.3 %` HumanEval, `2,610.3` @16), while `Checkpoint B` (`INT4-DenseINT4`) reaches **689.5 tok/s** B-tree on TP2, **2,704.3 tok/s** @16 on TP3 (`714.4` solo stock / **737.5** w/ `+1000 MHz` mem OC; `92.1 %` HumanEval), and **4,037.5 tok/s** @48 on `--replicas 3` stock (**4,441.0 tok/s** OC). Note that 1× `B` B-tree printed `compiles=False` (`576.7`), whereas `TP2` and `TP3` `B` compiled cleanly (`compiles=True`).
- **Even on 1× 3090**, QEngine reaches **1,004.1` (`A-KF`) / `1,134.5 tok/s` (`B`, `1,165.6` OC)** over 8 concurrent 262K streams (`508.6` / `522.7` solo), beating 3-card `Strata` layer split (`829.5`).
- Full breakdown: [`multi-card-3x3090.md`](multi-card-3x3090.md).

---

## Reviewed, not run
| Project | Link | Why it is in this list |
|---|---|---|
| kaiLLM | [the-kaitchup/kaiLLM](https://github.com/the-kaitchup/kaiLLM) | W8A8 prefill kernels, `--dspark`, prefix caching claims (5.5–27× TTFT) |
| NInfer-3090 | [ashalliants/ninfer-3090](https://github.com/ashalliants/ninfer-3090) | INT8 mixers, register gate/up kernels, MTP + DFlash2 |
| NInfer (16 GB) | [Ryan-gsq/ninfer-…](https://github.com/Ryan-gsq/ninfer-16g-5070ti-5080-5090-qwen3.8-27b-gsq-rco) | upstream is 5070 Ti / 5080 / 5090 only |
| HyperQwen | [syv-ai/HyperQwen](https://github.com/syv-ai/HyperQwen) | skipped separate 43 GB NVFP4 Docker image (~11 min kernel compile for `≤8K` slots); superseded at 262K by `QEngine B --replicas 3` (**4,037.5–4,441.0 tok/s** @48) |
| Mooncake | [kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake) | KV pool / disaggregated serving, conceptual only |
