# PROJECT-MAP.md

Unified map for `sayomiyori/qwen4-35b-a3b-lab` — repository boundaries, 34-stage benchmark chronology, verified live `GPU 0` / host snapshot (`hardpro-llm-remote`), and full repository tree.

---

## 1. Source-of-Truth & Sibling Repo Boundaries

| Repository / Host | Owns | Relationship |
|---|---|---|
| [`sayomiyori/qwen4-35b-a3b-lab`](https://github.com/sayomiyori/qwen4-35b-a3b-lab) | **Canonical `Qwen4-35B-A3B` benchmark log** (31 stages), `benchmarks/results.json`, stdlib Python probes (`bench/`), launchers (`scripts/`), and sanitized raw logs (`benchmarks/raw/`) | **Single truth** for Qwen4-35B-A3B hardware numbers on 1×/2×/3× RTX 3090 |
| `hardpro-llm-remote` (`hard-pro-llm`) | Live runtime state: running binaries, systemd units, weights on disk, `nvidia-smi` / `topo -p2p` / `/v1/stats` | Live verification source for GPU 0 / 1 / 2 |
| [`sayomiyori/rtx3090-videogen-lab`](https://github.com/sayomiyori/rtx3090-videogen-lab) | `GPU 2` ComfyUI video/image generation & upscaler benchmarks (`runs.csv`) | Sibling GPU lab |
| [`sayomiyori/Miyori`](https://github.com/sayomiyori/Miyori) | Self-hosted agent workspace & PWA consuming `GPU 0` (`:8003` `seppia` 512K) and `GPU 2` (`:8188` ComfyUI) | Downstream product workspace |
| [`sayomiyori/3x3090-ai-lab`](https://github.com/sayomiyori/3x3090-ai-lab) | Predecessor rig documentation and Stages 16–22 archive | Historical parent archive |

---

## 2. Complete 34-Stage History Map (Dec 8–25, 2026)

| Stages | Focus | Headline Result | Primary Doc & Artifacts |
|---:|---|---|---|
| **1–7** | `llama.cpp` stock → `MTP n=4` → engram `Q8_0` → `GSQ-RCO` → `DFlash2` | `122 → 213 tok/s` (`304` on `DFlash2`), 262K window | [`docs/stages.md`](docs/stages.md) |
| **8** | `Strata` fork (`alesha-pro`) on `GSQ-RCO IQ3_XXS` | `409.1 tok/s` panel code, `19.2 GiB` VRAM | [`docs/stages.md`](docs/stages.md), [`docs/engines.md`](docs/engines.md) |
| **9–12** | `seppia` v0.6.3 + `SealKV`, long-gen calibration, suffix corpus, first depth sweep | `391–415 tok/s` long code; pre-`#94` 512K/1M QSA crash isolated | [`docs/stages.md`](docs/stages.md) |
| **13–15** | Uncensored A/B (`Unbound v1.1` vs `alesha`) & 3-engine 10.8K B-tree | `seppia` `507.6` (`541.2` stock `int8`) / `Strata` `403.1` / `llama.cpp` `208.0`; `Unbound` `0/10` refusals | [`docs/stages.md`](docs/stages.md), [`docs/weights.md`](docs/weights.md) |
| **16–20** | 512K depth, 12-repo audit, `Maya` v1.2.8, prefix cache, 3-GPU `Strata` split, 4×262K batch, `c1json` check | `Strata` `829.5 tok/s` @8 (`MTP` fallback); `557.6` @4×262K; prefix TTFT `0.00 s`; `1,039` claim did not reproduce (`553.9` max) | [`docs/stages.md`](docs/stages.md), [`docs/repos.md`](docs/repos.md) |
| **21** | `vLLM` 0.34.0 W4A16 `TP2` & `PP2` (TP1 OOM) | `226.5` solo, `1,697.4 tok/s` @24 (8K ctx; max KV `487K`) | [`docs/stages.md`](docs/stages.md), [`docs/setup.md`](docs/setup.md) |
| **22** | `seppia` 512K/1M tuning & Dec 12 `main` (`d1d7b4f`, CUDA 13.5) | Stock `UD-IQ4_XS` +18.7 %; **1M `seal2` verified** (`974K` `2/2`, `136 tok/s`); **`680.0`** (`seal2` 512K) / **`691.2`** (`int8` 262K); real-text `484K` `231 tok/s` | [`docs/seppia-512k-tuning.md`](docs/seppia-512k-tuning.md) |
| **23** | 9-task tool-calling agent loop | 1-card `seppia` passes `9/9` in `19.1 s` serial (`17.4 s` @4), beating `vLLM PP2` & `Strata` | [`bench/agent_loop.md`](bench/agent_loop.md) |
| **24–25** | `QEngine` 2.2.0 (`A-KF`) + `DFlash2` (`1×`, `TP2`, `TP3`, `--replicas 3`) + bare-metal PCIe BAR1 P2P | Issue #1 closed; BAR1 P2P `OK` 6/6 (`26.37 GB/s`); `TP3` `734.6` solo / `2,610.3` @16; `--replicas 3` `3,425.6` @32 | [`docs/multi-card-3x3090.md`](docs/multi-card-3x3090.md) |
| **26** | `--drafter hybrid` (`37M` suffix corpus) & public OpenAI HumanEval (`164` tasks) | `code_edit_probe` `807.2 tok/s` (+2.1 %); `seppia seal2` **`153/164` (`93.3 %`)** @ `791.3 tok/s` | [`docs/seppia-512k-tuning.md`](docs/seppia-512k-tuning.md), [`bench/humaneval_probe.py`](bench/humaneval_probe.py) |
| **27** | `QEngine` Checkpoint `B` (`INT4-DenseINT4`) + HumanEval A/B | `1×` `1,134.5` @8; `TP2` `689.5` B-tree; `TP3` `2,704.3` @16; `--replicas 3` **`4,037.5` @48**; HE `B` `151/164` (`92.1 %`) vs `A-KF` `153/164` | [`docs/multi-card-3x3090.md`](docs/multi-card-3x3090.md), [`docs/weights.md`](docs/weights.md) |
| **28–29** | Reversible GDDR6X `+1000 MHz` OC (`10,501 MHz`) + DKMS rebuild script | `seppia` `716.2` (`int8`) / `702.1` (`seal2`); `QEngine B` `737.5` (`TP3`) / **`4,441.0` @48** (`--replicas 3`); `scripts/nvidia-p2p-rebuild.sh` | [`docs/single-rtx-3090-benchmarks.md`](docs/single-rtx-3090-benchmarks.md), [`scripts/nvidia-p2p-rebuild.sh`](scripts/nvidia-p2p-rebuild.sh) |
| **30** | Uncensored A/B on `seppia main` (`SC117` vs `Unbound v1.1` vs Stock) + 24/7 GDDR6X OC audit | **`SC117 UD-IQ4_XS` wins** (`652.8` short, `770.7` edit, **`155/164 = 94.5 %`** HE, `0/10` refusals); Stock `0/10` (`thinking=off`); 24/7 OC rejected (`0 MHz` baseline) | [`docs/weights.md`](docs/weights.md), [`docs/stages.md`](docs/stages.md) |
| **31** | Live Vision (`mmproj-BF16.gguf`) on GPU 0 (`seppia main`, `seal2` 512K) | **`6/7`** visual panel (`ocr_serial` `LAB-3890-U42`); cold sweep **`374.6 → 334.2 tok/s`** (`400×400`..`2560×1440`), `4×800×600` **`380.7`**; image prefix reuse `none` (`0.97×`); post-vision text `678.2 tok/s` (`20.0 GiB` peak) | [`bench/vision_probe.py`](bench/vision_probe.py), [`docs/stages.md`](docs/stages.md) |
| **32** | `QEngine 2.4.0` (`b6e103c`, 1×/TP2/2+1/TP3/Rep3 + HE), `seppia main` (`9f594ce`, v0.7.0), `llamAmpere v0.9.0.5`, `llama.cpp b13413` | `QEngine 2.4.0 B` **674.3** (1×), **1,819.0 @32** (1×), **833.2** (TP2), **2,014 @8 / 2,781 @16** (`2+1`), **915.9** (TP3, `726.2` B-tree `True`, `149/164` HE @ `1,108`), **4,729.0 @48** (`--replicas 3`); `A-KF` `151/164` HE @ `1,042`; `seppia 9f594ce` `957.6 @8` (`int8`); `llamAmpere v0.9.0.5` **369.0 / 351.5**; `llama.cpp b13413` `203.0 / 172.2` | [`docs/stages.md`](docs/stages.md), [`docs/multi-card-3x3090.md`](docs/multi-card-3x3090.md) |
| **33** | `ReBAR 3× 32 GiB`, ACS `0000:c0:03.1` fix & `seppia v0.8.2` (`ddf065c`, CUDA 13.4) A/B on GPU 0 | **`51.96–52.14 GB/s`** bi / **`26.30–26.40 GB/s`** uni / **`1.03–1.06 us`** P2P (`6/6` pass, clean `dmesg`); `seppia-src ddf065c` `Tree-DFlash2 int8 + Suffix` **`514.8 / 469.8`** code (+17.3 % vs `v0.6.4`), **`242.0 / 246.1`** @40K think (`22.02 GiB`, `l2_hints=ON`, `moe_mma=ON`, `mega_graph=ON`, PR #507) | [`docs/stages.md`](docs/stages.md), [`benchmarks/raw/logs/stage33_seppia_v082_rebar_p2p.txt`](benchmarks/raw/logs/stage33_seppia_v082_rebar_p2p.txt) |
| **34** | `seppia v0.8.5` (`cu134`) & SealKV matrix (`seal2`/`seal3`/`seal4`/`seal42` vs `v0.8.2`) on GPU 1 | Short decode **`631.8 / 681.1`** (`seal2`), `int8` **`1,330.4 @8`** (+176 %), `seal2` HE **`155/164` (`41.1 s`, `800.4` wall)**; **9.1–9.4× SealKV prefill regression** across all 4 formats (`102.6–103.8 s` vs `10.9–11.4 s` @104K; `int8` unaffected at `10.65 s`); reported in [sfumato-ai/seppia#605](https://github.com/sfumato-ai/seppia/issues/605); GPU 0 kept on `v0.8.2` | [`docs/stages.md`](docs/stages.md), [`benchmarks/raw/logs/stage34_seppia_v085_sealkv.txt`](benchmarks/raw/logs/stage34_seppia_v085_sealkv.txt), [`results/seppia-v085-dec25/`](results/seppia-v085-dec25/) |

---

## 3. Verified Live `GPU 0` & Host Snapshot (`hardpro-llm-remote`, 2026-12-25)

- **Host:** `hard-pro-llm` (`Ubuntu 24.04.5 LTS`, AMD EPYC 7543, 503 GiB RAM, driver `580.196.07` `nvidia-open-p2p`, **permanent `32 768 MiB` BAR1 on all 3 GPUs** via `geforce-bar1-resize`, ACS root ports `80:01.1`/`80:03.1`/`c0:03.1` disabled, `BAR1 P2P` `OK` 6/6, `26.30–26.40 GB/s` uni / `51.96–52.14 GB/s` bi / `1.03–1.06 us`, `memlock unlimited`).
- **GPU 0 (`22,731 / 24,576 MiB`, `320 W` runtime PL):** managed by user systemd unit `hardpro-seppia-brain.service` (`~/hardpro/bin/seppia-brain.sh`), **kept on `v0.8.2` pending fix for [sfumato-ai/seppia#605](https://github.com/sfumato-ai/seppia/issues/605)**:
  - **Binary:** `/srv/models/seppia-src/build/seppia` (`v0.8.2`, git `ddf065c`) with `LD_LIBRARY_PATH=/srv/models/seppia-v0.8.2/lib` (CUDA 13.4, `l2_hints=ON`, `moe_mma=ON`, `mega_graph=ON`, PR #507 SealKV fix).
  - **Weights & flags:** Stock `UD-IQ4_XS` (`Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf`) + `--drafter hybrid --drafter-path /srv/models/weights/coding/dflash2-radix --quant kv=seal2,drafter=int8 --embed-host --ctx 524288 --model-id qwen4-35b-a3b --device 0 --host 0.0.0.0 --port 8003`.
  - **Stage 33 A/B verification (`2026-12-22`, [`stage33_seppia_v082_rebar_p2p.txt`](benchmarks/raw/logs/stage33_seppia_v082_rebar_p2p.txt)):** `code` **`514.8 / 469.8 tok/s`** (`accept=3.72/3.31`, +17.3 % vs `v0.6.4`), `40K think` (`42,012` tok) **`242.0` cold / `246.1` warm `parked`** (`ttft 4.21 s / 0.27 s`), short RU `think` `228.2 / 225.6 tok/s`, `22.02 / 23.56 GiB`.
- **GPU 1 (`4 / 24,576 MiB`):** idle (used on demand for isolated A/B runs, including Stage 34 `seppia v0.8.5` matrix).
- **GPU 2 (`17,459 / 24,576 MiB`):** `hardpro-media-edserver`, `hardpro-media-tela`, `hardpro-media-upscaler`, `miyori-studioflow-worker`.

---

## 4. Repository Tree

```
qwen4-35b-a3b-lab/
├── README.md / README.ru.md      curated summary, TL;DR tables, SVG dashboard, caveats
├── PROJECT-MAP.md                this file (boundaries, 31-stage map, live GPU 0 snapshot, tree)
├── llms.txt                      compact plain-text index for LLM/agent retrieval
├── LICENSE                       MIT
├── assets/
│   ├── hero-banner.svg
│   └── dashboard/                6 metric badges + 4 benchmark charts (generated by make-charts.py)
├── docs/
│   ├── single-rtx-3090-benchmarks.md
│   ├── multi-card-3x3090.md
│   ├── seppia-512k-tuning.md
│   ├── stages.md                 full chronological log (Stages 1–31)
│   ├── engines.md                6 tested engines + exact versions, flags, limits
│   ├── weights.md                weight sets, DFlash2 packs, SC117 vs Unbound v1.1 vs Stock
│   ├── repos.md                  audit of 13 third-party repos
│   ├── methodology.md            hardware, prompts, counting rules, measurement traps
│   ├── setup.md                  exact launch commands, systemd note, BAR1 P2P DKMS, vLLM
│   └── faq.md
├── bench/                        stdlib Python harnesses (short_code, btree, club_probe, humaneval_probe,
│                                 long_gen, needle, realdepth_probe, concurrency, batch, panel, refusal,
│                                 vision_probe, agent_loop)
├── benchmarks/
│   ├── results.json              machine-readable curated records + dashboard config
│   └── raw/                      panel JSONs, c1json runs, raw engine logs, runs.csv, third_party/
├── logs/
│   ├── engines/                  startup logs (seppia, Strata, vLLM)
│   └── rig/                      bare-metal rig snapshots (CNS & BAR1 P2P OK)
└── scripts/                      launchers, DKMS P2P helper (nvidia-p2p-rebuild.sh), make-charts.py
```
