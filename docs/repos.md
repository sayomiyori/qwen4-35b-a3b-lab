# Third-party repositories

Everything I read, cloned, downloaded or benchmarked from other repos, with what they claim and what I got. Verified through the GitHub API on **9–12 December 2026**.

> One entry in the original list does not exist: `quant-mind/Qwen4-35B-A3B-SM86-Fast` returns **404** from `GET /repos`. Its numbers are excluded from every comparison here.

---

## Inference engines

| Repository | ★ | Last push | What it claims | What I did |
|---|---:|---|---|---|
| [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) | 311 | 12 Dec | 1M context on one 24 GiB card, DFlash2, SealKV, 906 code on a 4090 | **benchmarked**: **691.2 / 680.0** short, **481.7–541.2** B-tree, 1M `seal2` verified |
| [mw00/project-maya](https://github.com/mw00/project-maya) | 3 830 | 9 Dec 11:27 | 1.6× decode, 2.2× with drafting on 3090 | **benchmarked**: 155 (auto), 4.4× behind seppia |
| [Niko1221/Strata](https://github.com/Niko1221/Strata) | 58 428 | 8 Dec 18:45 | big models on consumer hardware, one-click install | base of the fork below |
| [alesha-pro/Strata](https://github.com/alesha-pro/Strata) | 253 | 7 Dec 19:39 | **1 039 tok/s solo**, 5 057 prefill, 256K int8 KV on one 3090 | **benchmarked**: 403.1 B-tree / 553.9 `c1json`; 1 039 not reproduced |
| [bpx03/QEngine](https://github.com/bpx03/QEngine) | 175 | 12 Dec | 607.7 code / 396.3 prose on 2×3090, D3 prefill, DFlash2, replicas | **benchmarked &amp; reproduced**: **601.6 wall (613.8 dec)** club TP2 `A-KF`, **734.6** short TP3 `A-KF` (`93.3%` HE), **689.5** B-tree TP2 `B`, **4,037.5** @48 (`B --replicas 3`, **4,441.0** OC) |
| [ashalliants/ninfer-3090](https://github.com/ashalliants/ninfer-3090) | 130 | 8 Dec 14:44 | 140 tok/s Qwen3.8-27B on one 3090, INT8 mixers | reviewed |
| [the-kaitchup/kaiLLM](https://github.com/the-kaitchup/kaiLLM) | 27 | 8 Dec 21:53 | W8A8 prefill 5 746 tok/s, `--dspark`, prefix cache 5.5–27× | reviewed |
| [Ryan-gsq/ninfer-16g-…](https://github.com/Ryan-gsq/ninfer-16g-5070ti-5080-5090-qwen3.8-27b-gsq-rco) | 63 | 1 Oct | NInfer for 5070 Ti / 5080 / 5090 | rejected: no 3090 support upstream |
| [syv-ai/HyperQwen](https://github.com/syv-ai/HyperQwen) | 2 866 | 9 Dec 09:28 | prose 208–230, code 400–692, **2 820 tok/s over 96 requests** | skipped 43 GB Docker checkpoint; 3-card `QEngine` at 262K already exceeds 2,820 |
| [JakeATX/llamAmpere](https://github.com/JakeATX/llamAmpere) | 526 | 9 Dec 06:23 | 323–343 tok/s, DFlash2 auto-detect, 340 at `temp=1` | reviewed, not run |
| [kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake) | 7 233 | 9 Dec 10:25 | disaggregated prefill/decode, KV pool | reviewed, conceptual |

## Ready-made Qwen4 configurations on several 3090s

| Repository | Configuration | What is inside | What I did |
|---|---|---|---|
| [lulakien/qwen4-35b-a3b-2x3090](https://github.com/lulakien/qwen4-35b-a3b-2x3090) | 2×3090, vLLM TP2, W4A16 | INT4 experts, int8 dense, FP8 PLE in pinned RAM, DFlash2 k=7, 1M with FP8 KV | took the launch recipe, checkpoint staged |
| [tonyd2wild/Qwen4-35B-A3B-RTX3090](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090) | 2×3090 NVLink, W4A16 + FP8 KV | tiered recipes, custom all-reduce, 4 streams 855 | took the checkpoint reference `Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE` |
| ~~quant-mind/Qwen4-35B-A3B-SM86-Fast~~ | ~~2×3090~~ | — | **404, does not exist** |

## My rig notes

| Repository | What is inside |
|---|---|
| [sayomiyori/3x3090-ai-lab](https://github.com/sayomiyori/3x3090-ai-lab) | the rig itself: hardware notes, service layout, benchmark log this repo grew out of |

---

## Published claims vs my measurements

| Claim | Source | Measured here | Verdict |
|---|---|---:|---|
| 430.5 code, RTX 3090, int8 262K | [seppia](https://github.com/sfumato-ai/seppia) | **691.2** short / **541.2** B-tree (`680.0 / 481.7` @512K `seal2`) | higher here |
| 7 976 prefill | [seppia](https://github.com/sfumato-ai/seppia) | 7 688 at 100K (`int8`) | parity |
| 1 039 solo | [alesha Strata](https://github.com/alesha-pro/Strata) | 553.9 best on their own harness | **not reproducible** |
| 607.7 code / 396.3 prose, 2×3090 (`temp=0.6`) | [QEngine](https://github.com/bpx03/QEngine) | `A-KF` TP2: **601.6 wall (613.8 dec) / 398.7 prose**; `B` TP2: **639.9 / 433.2**; `A-KF` TP3 **734.6**; `B` `--replicas 3` **4,037.5 @48** | **reproduced** (`DFlash2` + BAR1 P2P, [Issue #1](https://github.com/sayomiyori/qwen4-35b-a3b-lab/issues/1)) |
| 546 code / 1 026 @4 streams / 1M ctx | [lulakien](https://github.com/lulakien/qwen4-35b-a3b-2x3090) | **226.5** code / **337.8** @4 (vLLM TP2); 1M KV does not fit (487K cap) | **2.4× lower; 1M rejected** |
| 2 820 tok/s over 96 requests (1× 3090 NVFP4) | [HyperQwen](https://github.com/syv-ai/HyperQwen) | **1 134.5** @8 (`1× B`); **2 704.3** @16 (`TP3 B`); **4 037.5** @48 (`B --replicas 3`, 262K; **4 441** OC) | 43 GB container skipped; 3-card 262K fleet exceeds 2,820 |
| 208–230 prose, 400–692 code | [HyperQwen](https://github.com/syv-ai/HyperQwen) | **297.2** prose / **691.2** short / **541.2** B-tree (1× 3090 `seppia`) | parity to higher |
| 323–343 tok/s | [llamAmpere](https://github.com/JakeATX/llamAmpere) | 507.6–691.2 | higher here |
| 1.6× decode on 3090 | [Maya](https://github.com/mw00/project-maya) | 155 vs 680–691 | 4.4× behind |
| 110–134 tok/s | stock llama.cpp | 213 (`MTP n=4`) | 1.6× |

---

## Why my numbers differ from theirs

Five reasons, all documented in [methodology.md](methodology.md):

1. **Greedy against sampled.** I run `temperature=0` almost everywhere; several of them publish `temp=1`, where drafting behaves differently.
2. **HTTP against the engine counter.** My HTTP numbers carry server overhead; the c1json section is the engine's own `decode_ms`.
3. **Prompt class.** Copy-heavy prompts (`count`, `table`) let the drafter hit nearly every time; free text does not. A single "tok/s" number hides a 2.7× spread on the same build.
4. **Quantization.** IQ3_XXS (14.8 GiB) against IQ4_XS (19.0) changes how much of the model is resident.
5. **Only one run.** Most cells are a single run, so ±5 % noise is possible; the A/B cells are three runs each.
