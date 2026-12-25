<div align="center">

<img src="assets/hero-banner.svg" alt="qwen4-35b-a3b-lab — Qwen4-35B-A3B benchmarks on 1x, 2x and 3x RTX 3090" width="100%" />

<p>
  <img src="https://img.shields.io/badge/LANG-English-DC2626?style=flat-square&labelColor=140F11" alt="English" />
  <a href="README.ru.md"><img src="https://img.shields.io/badge/LANG-%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-3A262B?style=flat-square&labelColor=140F11" alt="Русский" /></a>
  <a href="https://github.com/sayomiyori/qwen4-35b-a3b-lab/stargazers"><img src="https://img.shields.io/github/stars/sayomiyori/qwen4-35b-a3b-lab?style=flat-square&logo=github&logoColor=F4EEEC&color=DC2626&labelColor=140F11" alt="GitHub Stars" /></a>
  <a href="https://github.com/sayomiyori/qwen4-35b-a3b-lab/commits/main"><img src="https://img.shields.io/github/last-commit/sayomiyori/qwen4-35b-a3b-lab?style=flat-square&logo=git&logoColor=F4EEEC&color=8F292F&labelColor=140F11" alt="Last Commit" /></a>
  <a href="docs/single-rtx-3090-benchmarks.md"><img src="https://img.shields.io/badge/1%C3%97%203090-Guide-8F292F?style=flat-square&logo=nvidia&logoColor=F4EEEC&labelColor=140F11" alt="1× 3090 Guide" /></a>
  <a href="docs/multi-card-3x3090.md"><img src="https://img.shields.io/badge/3%C3%97%203090-BAR1%20P2P-8F292F?style=flat-square&labelColor=140F11" alt="3× 3090 & BAR1 P2P" /></a>
  <a href="docs/stages.md"><img src="https://img.shields.io/badge/Log-34%20Stages-3A262B?style=flat-square&labelColor=140F11" alt="34-stage log" /></a>
  <a href="docs/setup.md"><img src="https://img.shields.io/badge/Docs-Setup-3A262B?style=flat-square&labelColor=140F11" alt="Setup" /></a>
  <a href="llms.txt"><img src="https://img.shields.io/badge/Index-llms.txt-3A262B?style=flat-square&labelColor=140F11" alt="llms.txt" /></a>
  <a href="https://github.com/sayomiyori/rtx3090-llm-benchmarks"><img src="https://img.shields.io/badge/Hub-rtx3090--llm--benchmarks-DC2626?style=flat-square&logo=github&logoColor=F4EEEC&labelColor=140F11" alt="rtx3090-llm-benchmarks" /></a>
  <a href="https://github.com/sayomiyori/3x3090-ai-lab"><img src="https://img.shields.io/badge/Host%20Rig-3x3090--ai--lab-3A262B?style=flat-square&logo=github&logoColor=F4EEEC&labelColor=140F11" alt="3x3090-ai-lab" /></a>
</p>

<p>
  <a href="assets/dashboard/badge-short-code.svg"><img src="assets/dashboard/badge-short-code.svg" alt="691 tok/s: 1x RTX 3090 short-code decode (681 low / 632 off on seppia v0.8.5; 681 on QEngine 2.5 B; 916 on TP3 P2P)" width="32%" /></a>
  <a href="assets/dashboard/badge-long-code.svg"><img src="assets/dashboard/badge-long-code.svg" alt="758 tok/s: B-tree long-code decode on QEngine 2.4 B TP2 BAR1 P2P (613 QE2.5 / 541 int8 / 467 qwen4_fast / 408 v0.8.5 on 1x 3090)" width="32%" /></a>
  <a href="assets/dashboard/badge-batch-8.svg"><img src="assets/dashboard/badge-batch-8.svg" alt="4,729 tok/s aggregate across 48 streams on QEngine 2.4 B --replicas 3 (1,330 @8 on seppia v0.8.5 int8 1x 3090; 1,819 @32 on QEngine B)" width="32%" /></a>
</p>

<p>
  <a href="assets/dashboard/badge-prefill.svg"><img src="assets/dashboard/badge-prefill.svg" alt="10,407 tok/s 104K prefill on seppia v0.8.2 int8 (9,800 v0.8.5 int8; 9,622 v0.8.2 seal2; v0.8.5 SealKV regresses to 1,017, #605)" width="32%" /></a>
  <a href="assets/dashboard/badge-context.svg"><img src="assets/dashboard/badge-context.svg" alt="1M context verified on seal2 KV (974K-1,021K, 2/2 needles, 22.8 GiB; v0.8.5 1M loads in 23.4 GiB)" width="32%" /></a>
  <a href="assets/dashboard/badge-prefix-cache.svg"><img src="assets/dashboard/badge-prefix-cache.svg" alt="0.00 s prefix-cache time to first token (255x speedup)" width="32%" /></a>
</p>

<p>
  <a href="#tldr"><img src="https://img.shields.io/badge/01-TL%3BDR-DC2626?style=flat-square&labelColor=140F11" alt="TL;DR" /></a>
  <a href="#benchmarks"><img src="https://img.shields.io/badge/02-Benchmarks-8F292F?style=flat-square&labelColor=140F11" alt="Benchmarks" /></a>
  <a href="#pushing-tps-further"><img src="https://img.shields.io/badge/03-Pushing%20TPS-8F292F?style=flat-square&labelColor=140F11" alt="Pushing TPS further" /></a>
  <a href="#claims-vs-measured"><img src="https://img.shields.io/badge/04-Claims%20vs%20Measured-3A262B?style=flat-square&labelColor=140F11" alt="Claims vs measured" /></a>
  <a href="#rig-topology"><img src="https://img.shields.io/badge/05-Topology%20%26%20P2P-3A262B?style=flat-square&labelColor=140F11" alt="Rig topology & P2P" /></a>
  <a href="#engines-and-weights"><img src="https://img.shields.io/badge/06-Engines%20%26%20Weights-3A262B?style=flat-square&labelColor=140F11" alt="Engines & weights" /></a>
  <a href="#how-to-reproduce"><img src="https://img.shields.io/badge/07-Reproduce-8F292F?style=flat-square&labelColor=140F11" alt="Reproduce" /></a>
  <a href="#caveats"><img src="https://img.shields.io/badge/08-Caveats-3A262B?style=flat-square&labelColor=140F11" alt="Caveats" /></a>
  <a href="#docs"><img src="https://img.shields.io/badge/09-Docs-3A262B?style=flat-square&labelColor=140F11" alt="Docs" /></a>
</p>

</div>

---

Hardware-verified benchmarking (Dec 8–25, 2026, 34 stages) of **Qwen4-35B-A3B** (35B MoE, ~3B active parameters per token, 20B n-gram / PLE table on NVMe + host RAM) on a **3× NVIDIA RTX 3090 (72 GiB VRAM, `sm_86`, 32 GiB Resizable BAR, no NVLink)** + **AMD EPYC 7543** + **503 GiB RAM** server across eight tested engines (`seppia`, `QEngine`, `qwen4_fast`, `Strata`, `llamAmpere`, `llama.cpp`, `Maya`, `vLLM`) and eight weight/drafter sets, with every launch flag, raw output log, and stdlib Python probe committed.

Only own one card? Start with [**Qwen4-35B-A3B on a single RTX 3090**](docs/single-rtx-3090-benchmarks.md) — **691.2 tok/s** decode at 262K (`seppia d1d7b4f int8`), **681.1 / 631.8 tok/s** (`seppia v0.8.5 seal2`, **155/164 = 94.5 % HumanEval in 41.1 s**), **1,330.4 tok/s @8** (`seppia v0.8.5 int8`), **1,819.0 tok/s @32** (`QEngine 2.4 B`), and **1M verified on `seal2` KV** (`22.8 GiB`, 2/2 needles).

Every figure below was measured on this server. Unverified or failing regimes — **1M context on `int8` KV** (crashes in `qsa_indexer.cu:1409`; `seal2` holds 1M cleanly), **`seppia v0.8.5` SealKV prefill regression** (all 4 formats `seal2`/`seal3`/`seal4`/`seal42` slow down 9.1–9.4× at 104K, [sfumato-ai/seppia#605](https://github.com/sfumato-ai/seppia/issues/605)), **1M on `vLLM`** (KV capacity is 487K tokens), **suites beyond 164-task HumanEval** (`SWE-bench`/`MMLU` not run), and third-party **1,039 tok/s** single-card claims that did not reproduce on their own harness — are marked explicitly as limits. Stock-clock baselines and reversible **GDDR6X `+1000 MHz` (`10,501 MHz`)** OC runs are kept strictly separate.

---

> **2026-12-22 (Stage 33):** Enabled permanent **32 GiB BAR1** on all 3 GPUs (`geforce-bar1-resize`) and fixed ACS root-port typo (`0000:c0:01.1` → `0000:c0:03.1` in `scripts/nvidia-p2p-rebuild.sh`) → **`26.30–26.40 GB/s`** uni / **`51.96–52.14 GB/s`** bi / **`1.03–1.06 us`** P2P (`6/6` pass, clean `dmesg`). Upgraded live GPU 0 `hardpro-seppia-brain.service` from `seppia v0.6.4` (`cu132`) to **`seppia v0.8.2` (`ddf065c`, CUDA 13.4, `l2_hints=ON`, `moe_mma=ON`, `mega_graph=ON`, `Tree-DFlash2 int8 + Suffix`)**: code **`514.8 / 469.8 tok/s`** (**+17.3 %** vs `v0.6.4` `438.8`), `40K` think **`242.0 / 246.1 tok/s`** (`22.02 GiB`, `320 W` runtime PL). Details: [`docs/stages.md`](docs/stages.md#этап-33--rebar-3-32-gib-фикс-acs-0000c0031-и-обновление-seppia-до-v082-ddf065c-cuda-134-22-декабря-2026).
>
> **2026-12-25 (Stage 34):** Tested **`seppia v0.8.5` (`cu134`)** on isolated GPU 1: big decode/batch gains (`seal2` `short_off` **`631.8`**, `low` **`681.1`**, HE **`155/164` in `41.1 s`**, `int8` **`1,330.4 @8`** +176 % vs `v0.8.2`), but **all four SealKV formats (`seal2`/`seal3`/`seal4`/`seal42`) regress 9.1–9.4× on 104K prefill** (`102.6–103.8 s` vs `10.9–11.4 s` on `v0.8.2`; `int8` unaffected at **`10.65 s`**). Reported in [sfumato-ai/seppia#605](https://github.com/sfumato-ai/seppia/issues/605); live GPU 0 stays on `v0.8.2`. Details: [`docs/stages.md`](docs/stages.md).

## TL;DR

On **one RTX 3090** (stock clocks), single-stream short-code decode reaches **691.2 tok/s** (`int8` 262K) and **680.0 tok/s** (`seal2` 512K, **481.7 tok/s** on an 11.4K B-tree, **153/164 = 93.3 %** on public HumanEval) on `seppia` `main` (`d1d7b4f`, CUDA 13.5); adding `--drafter hybrid --suffix-corpus` pushes code-edit probes to **807.2 tok/s** (+2.1 %) and B-tree to **500.4 tok/s** (+3.9 %). Across **two and three PCIe 4.0 ×16 cards without NVLink**, permanent bare-metal **BAR1 PCIe P2P** (`26.37 GB/s`) + `DFlash2` in `QEngine 2.2.0` (`ad5e020`) yields **686.0 / 734.6 tok/s** solo (`A-KF`, **153/164 HumanEval**), **689.5 tok/s** B-tree on `TP2` (`INT4-DenseINT4` checkpoint `B`), **2,704.3 tok/s** `@16` (`TP3` `B`), and **4,037.5 tok/s across 48 concurrent 262K streams** on `--replicas 3` `B` (**4,441.0 tok/s** with reversible `+1000 MHz` GDDR6X OC; **737.5 tok/s** solo on `TP3` `B` + OC). Full multi-card &amp; P2P breakdown: [`docs/multi-card-3x3090.md`](docs/multi-card-3x3090.md); 512K/1M tuning: [`docs/seppia-512k-tuning.md`](docs/seppia-512k-tuning.md).

| Workload | Best on this box (stock unless marked OC) | Engine, weights &amp; layout |
| :--- | ---: | :--- |
| **1× 3090**, short code (262K `int8` / 512K `seal2`) | **691.2** / **680.0** · **681.1** (`v0.8.5` `low`) | `seppia` `d1d7b4f` (`716.2` OC); `v0.8.5` `seal2` `631.8` `off` / `int8` `621.7`; `QEngine 2.5.0 B` `680.7` |
| **1× 3090**, code-edit probe (`--drafter hybrid`) | **807.2 tok/s** (vs `790.8`) | `seppia` `seal2` 512K + `DFlash2` + `37M` suffix corpus (`500.4` B-tree, `639.9` short) |
| **1× 3090**, short code, uncensored (`0/10` refusals) | **652.8 tok/s** `SC117` (`617.0` `v1.1`) | `seppia main` `d1d7b4f`, `SC117 UD-IQ4_XS` (`770.7` edit, **155/164 = 94.5 %** HE @ `775.6`, `-4.0 %` vs Stock) |
| **1× 3090**, long code (9–11.4K B-tree, compiles) | **541.2** (`int8`) / **500.4 tok/s** (`hybrid` 512K) | `seppia` stock `UD-IQ4_XS` (`507.6` on `Unbound`; `481.7` `dflash2` `seal2`; `470.7` on `QEngine A-KF`) |
| **1× 3090**, 8 / 32 concurrent streams (262K ctx) | **1,330.4** `@8` (`v0.8.5`) · **1,819.0** `@32` `B` | `seppia v0.8.5 int8` (`1,105.4 @4`, `1,330.4 @8`); `QEngine 2.5.0 B` `1,198.2 @8`; `2.4.0 B` `1,819.0 @32` |
| **2× 3090**, tensor parallel (`TP2` + BAR1 P2P) | **833.2** `B` (`830.8` `A-KF`) · **2,496.4** `@16` · **2,829.8** `@32` | `QEngine` 2.4.0 + `DFlash2`, 262K (`B`: `758.1` B-tree, `1,840.1` `@8`; `A-KF`: `2,775.4` `@32`) |
| **3× 3090**, mixed `2+1` (`--replicas mixed`) | **845.1** solo · **2,014.1** `@8` · **2,781.4** `@16` · **3,183.1** `@48` | `QEngine` 2.4.0 `B` (TP2 + 1-card behind one port; fastest aggregate at 8–16 streams) |
| **3× 3090**, tensor parallel (`TP3` + BAR1 P2P) | **915.9** `B` (`953.2` peak) · **2,738.4** `@16` `A-KF` · **2,818.0** `@32` `B` | `QEngine` 2.4.0 + `DFlash2`, 3.1M shared KV (`A-KF`: `769.6` solo, `698.0/715.0` `club` code) |
| **3× 3090**, 3-replica fleet (`--replicas 3`, 262K/card) | **4,729.0** `@48` · **3,859.1** `@32` · **4,040.6** `@64` | `QEngine` 2.4.0 `B` (`677.2` solo, `3,585.0` `@24`), stock `0 MHz`, `0` errors |
| **Public HumanEval** (164 tasks, `python -I` `pass@1`) | **155/164 (94.5 %)** `v0.8.5` / `SC117` / `qwen4_fast` | Stock `seppia v0.8.5 seal2` (**`41.1 s`**, `800.4` agg wall), `qwen4_fast` (`50.3 s`, `666.5` wall), `SC117` (`775.6`) |
| Single stream, free text (800-word essay, `T=0`) | **297.2** (1× 3090) · **431.0 tok/s** (3× 3090) | `seppia` `main` `cu135` (`244.0` @`temp=0.6`) · `QEngine` TP3 P2P (`422.2` @`temp=0.6`) |
| Prefill at 104K prompt (1× 3090) | **10,407 tok/s** (`v0.8.2 int8`) · **9,800** (`v0.8.5 int8`) | `v0.8.2 seal2` **`9,622`** (`10.88 s`); `v0.8.5 seal2/3/4/42` regresses to `1,017` (`#605`) |
| Real-text decode at 132K / 484K depth (1× 3090) | **246** / **231 tok/s** | `seppia` `seal2` 512K (`209 / 179 tok/s` on synthetic needle filler) |
| Deepest verified context (1× 3090) | **1M** (`974K–1,021K`, 2/2 needles) | `seppia` + `seal2` (**136 tok/s** stock in `22.8 GiB`; **166** Unbound in `20.2 GiB`); `int8` crashes at 1M |
| Prefix-cache hit (5,098 tok repeated) | **TTFT 0.00 s** (255×) | `seppia` (`0.61 s → 0.00 s`); `Strata` `1.22 s → 0.06 s` |
| 9-task tool-calling agent loop (serial / 4 in flight) | **9/9 in 19.1 s / 17.4 s** | 1-card `seppia` beats 2-card `vLLM PP2` (`39.5 / 28.5 s`) on short multi-turn tasks |

---

## Benchmarks

### 1. Single RTX 3090: decode throughput by engine

<sub>Full single-card guide with VRAM math, environment and reproduce steps: [**docs/single-rtx-3090-benchmarks.md**](docs/single-rtx-3090-benchmarks.md)</sub>

<p align="center">
  <a href="assets/dashboard/chart-engines-single-gpu.svg"><img src="assets/dashboard/chart-engines-single-gpu.svg" alt="Single RTX 3090 decode throughput by engine: seppia d1d7b4f 691.2/541.2 (int8) and 680.0/481.7 (seal2), seppia v0.8.5 631.8/405.5 (seal2, 681.1 low) and 621.7/407.9 (int8, 1,330 @8), seppia v0.8.2 475.1/386.5, QEngine 2.5.0 B 680.7/613.0, qwen4_fast 633.5/466.8, Strata 397.9/403.1, llamAmpere 369.0/351.5, llama.cpp 213/208, Maya 155/128" width="100%" /></a>
</p>

Same short-code (~600 tok LRU cache) and long-code (9–11.4K tok Python B-tree + 6 `unittest` suites, AST-verified) prompts, greedy `T=0`, thinking off (`enable_thinking=false`), stock clocks:

| Engine | Weights &amp; KV profile | Short code (~600 tok) | Long code (B-tree, 9–11K) | 1-card Batch `@8` | TTFT |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **seppia** `main` (`d1d7b4f`, cu135) | Stock `UD-IQ4_XS` + `DFlash2` · `int8` 262K | **691.2** | **541.2**¹ | — | **60–80 ms** |
| **seppia** `main` (`d1d7b4f`, cu135) | Stock `UD-IQ4_XS` + `DFlash2` · `seal2` 512K | **680.0** | **481.7** | — | **60–80 ms** |
| **seppia** `main` (`--drafter hybrid`) | Stock `UD-IQ4_XS` + `DFlash2+Suffix` · `seal2` 512K | 639.9 (**807.2** edit) | **500.4** | — | 60–80 ms |
| **seppia** `main` (`d1d7b4f`, cu135) | `SC117 UD-IQ4_XS` (uncensored) + `DFlash2` · `seal2` 512K | **652.8** (**770.7** edit) | 518.6 (`compiles=False`⁴) | — | 60–80 ms |
| **seppia** `main` (`d1d7b4f`, cu135) | `Unbound v1.1 IQ4_XS` + `DFlash2` · `seal2` 512K | 617.0 (`712.2` edit) | 498.9 (`compiles=False`⁴) | — | 60–80 ms |
| **seppia** v0.6.3 / v0.6.4 | `Unbound v1.1 IQ4_XS` + `DFlash2` · `int8` 262K | 565.0 | 507.6 | — | 50–66 ms |
| **QEngine** `2.4.0` (`B`, `b6e103c`) | `INT4-DenseINT4` (`B`) + adaptive `DFlash2` · `fp8` 262K | **674.3** | — | **1,186.5** (`1,819.0 @32`) | 60–100 ms |
| **QEngine** `2.4.0` (`A-KF`, `b6e103c`) | `KF4-DenseINT8` (`A-KF`) + adaptive `DFlash2` · `fp8` 262K | **571.1** | — | **1,029.5** (`1,685.1 @32`) | 80 ms |
| **seppia** `main` (`9f594ce`, v0.7.0) | Stock `UD-IQ4_XS` + `DFlash2+Suffix` · `int8` 262K | 534.6 | — | **957.6** (`865.5 @4`) | 30–60 ms |
| **QEngine** `2.2.0` (`B`, `ad5e020`) | `INT4-DenseINT4` (`B`) + `DFlash2` · `fp8` 262K | **522.7** | 576.7³ (fail) | **1,134.5** | 50–80 ms |
| **QEngine** `2.2.0` (`A-KF`, `ad5e020`) | `KF4-DenseINT8` (`A-KF`) + `DFlash2` · `fp8` 262K | **508.6** | **470.7** | **1,004.1** | 80 ms |
| **Strata** (`alesha-pro` fork) | `Unbound v1.1 IQ3_XXS` + `DFlash2` · `int8` 262K | 397.9 (404.5²) | 403.1 | 431.8 (`--batch 4`) | 60 ms |
| **llamAmpere** `v0.9.0.5` (`cuda12`) | Stock `UD-IQ4_XS` + `DFlash2` · `SJ-KVaRN` 262K | **369.0** | **351.5** (`True`) | — (`-np 1`) | ~370 ms |
| **llama.cpp** `b13004` (`MTP n=4`) | `Unbound v1.1 IQ3_XXS` · `q8_0` 262K | 213.0 (222.0²) | 208.0 | — | ~270 ms |
| **llama.cpp** `b13413` (`DFlash2`) | Stock `UD-IQ4_XS` + `BF16 DFlash2` · `q8_0` 131K | 203.0 | 172.2 (`True`) | — | ~200 ms |
| **Maya** `v1.2.8` (`auto` draft) | Stock `UD-IQ4_XS` · `q8_0` 262K | 155.0 | 128.0 | — | — |
| **llama.cpp** (`alesha` uncensored) | `IQ3_XXS` (older MTP head) | — | 139.9 | — | — |
| **llama.cpp** stock (no speculation) | Stock `UD-IQ4_XS` · `f16` 32K | 110–125 | — | — | 185–315 ms |

<sub>¹ `541.2 tok/s` measured on stock `UD-IQ4_XS` + `int8` 262K (`v0.6.3`); `d1d7b4f` ran `531.2 tok/s`. ² `404.5` / `222.0` are the 14–17 tok `code` check from the 7-check panel. ³ `QEngine B` 1-GPU B-tree (`8,776` tok) printed `compiles=False`; `TP2` (`689.5`) and `TP3` (`586.6`) `B` compiled cleanly (`compiles=True`). ⁴ `SC117` (`10,209` tok) and `Unbound v1.1` (`16,384` cap) printed `compiles=False` mid-B-tree, while passing 164-task HumanEval at **155/164 (`94.5 %`, `775.6` dec)** and `153/164` (`93.3 %`, `707.8` dec).</sub>

---

### 2. Multi-card scaling (1 → 48 streams), BAR1 P2P, and 1M context depth

<sub>Full 2-card / 3-card comparison and BAR1 P2P telemetry: [**docs/multi-card-3x3090.md**](docs/multi-card-3x3090.md)</sub>

<p align="center">
  <a href="assets/dashboard/chart-scaling-multi-gpu.svg"><img src="assets/dashboard/chart-scaling-multi-gpu.svg" alt="Multi-GPU aggregate throughput across 1 to 48 concurrent streams: QEngine B --replicas 3 reaches 4,037.5 tok/s at 48 streams stock (4,441.0 w/ mem OC) and 3,703.4 at 32 streams; QEngine B TP3 BAR1 P2P reaches 2,704.3 at 16 streams; A-KF TP3 reaches 734.6 solo" width="100%" /></a>
</p>

#### Layer split vs tensor parallel vs replicas (all at 262,144 context except `vLLM PP2` 8K)

| Configuration | Cards | P2P | Checkpoint / Drafter | 1 stream | 4 streams | 8 streams | 16 streams | 24 / 32 / 48 streams |
| :--- | :---: | :---: | :--- | ---: | ---: | ---: | ---: | ---: |
| `Strata` `--batch 4` (1-card HBM wall) | 1 | — | `IQ3_XXS` / `MTP` | 346.3 | 416.5 | 431.8 | — | — |
| `QEngine` 2.2.0 (`--devices 0`, `A-KF`) | 1 | — | `KF4-INT8` / `DFlash2` | 508.6 | 764.2 | 1,004.1 | — | — |
| **`QEngine` 2.2.0 (`--devices 0`, `B`)** | **1** | — | **`INT4-INT4` / `DFlash2`** | **522.7** | **816.8** | **1,134.5** | — | — |
| `Strata` `--layer-split auto --batch 8` | 3 | `CNS` | `IQ3_XXS` / `MTP` | 173.5 | 560.6 | 829.5 | — | — |
| `vLLM` 0.34.0 `PP2` W4A16 (8K, 24 slots) | 2 | `CNS` | `W4A16` / `MTP` | 170.2 | 539.7 | 854.9 | 1,423.7 | **1,697.4** (@24) |
| `QEngine` 2.1.0 `TP3` (pre-Issue #1 baseline) | 3 | `CNS` | `KF4-INT8` / `MTP` | 458.7 | 935.1 | 1,313.5 | 1,611.0 | — |
| `QEngine` 2.2.0 `TP2` (`0,1`, host `D3`, `A-KF`) | 2 | `CNS` | `KF4-INT8` / `DFlash2` | 557.6 | 846.1 | 1,206.8 | 1,514.6 | — |
| **`QEngine` 2.2.0 `TP2` (`0,1`, BAR1 P2P, `A-KF`)** | **2** | **`OK`** | **`KF4-INT8` / `DFlash2`** | **686.0** | **1,022.2** | **1,629.0** | **2,308.1** | — |
| **`QEngine` 2.2.0 `TP2` (`0,1`, BAR1 P2P, `B`)** | **2** | **`OK`** | **`INT4-INT4` / `DFlash2`** | **666.5** | **1,024.2** | **1,496.4** | **2,084.0** | — |
| `QEngine` 2.2.0 `TP3` (`0,1,2`, host `A-KF`) | 3 | `CNS` | `KF4-INT8` / `DFlash2` | 588.8 | 847.9 | 1,301.4 | 1,626.3 | — |
| **`QEngine` 2.2.0 `TP3` (`0,1,2`, BAR1 P2P, `A-KF`)** | **3** | **`OK`** | **`KF4-INT8` / `DFlash2`** | **734.6** | **1,063.8** | **1,889.7** | **2,610.3** | — |
| **`QEngine` 2.2.0 `TP3` (`0,1,2`, BAR1 P2P, `B`)** | **3** | **`OK`** | **`INT4-INT4` / `DFlash2`** | **714.4** | **1,144.7** | **1,933.5** | **2,704.3** | — |
| `QEngine` 2.2.0 `--replicas 3` (`A-KF`, 48 slots) | 3 | — | `KF4-INT8` / `DFlash2` | 439.4¹ | 1,053.2 | 1,666.9 | 2,320.8 | 3,026.8 / 3,425.6 / — |
| **`QEngine` 2.2.0 `--replicas 3` (`B`, 48 slots)** | **3** | — | **`INT4-INT4` / `DFlash2`** | 425.0¹ | **1,190.8** | **1,793.6** | **2,536.3** | **3,362.7** / **3,703.4** / **4,037.5** |

<sub>¹ `400`-token `batch.py` wave at 1 stream; 600-tok solo short-code on 1 card is `508.6` (`A-KF`) / `522.7 tok/s` (`B`). Stock clocks (`0 MHz` offset); reversible `+1000 MHz` GDDR6X pushes `TP3 B` to `737.5` solo and `--replicas 3 B` to **`4,441.0 tok/s` @48**.</sub>

Context window reservation alone costs VRAM, not throughput (`Strata`, 3 cards, `--batch 4`): `32K` (`559.5 tok/s`), `131K` (`558.2 tok/s`), and **`262K`** (**`557.6 tok/s`**, `10.2 / 10.6 / 13.0 GiB` VRAM, TTFT `0.03–0.25 s`) all run within 0.3 % of each other.

#### Long-context depth on one RTX 3090 (`32K → 1M` window, `seal2` KV)

<p align="center">
  <a href="assets/dashboard/chart-long-context.svg"><img src="assets/dashboard/chart-long-context.svg" alt="Dual-panel chart of prefill and decode speed from 32K to 974K (1M window) on one RTX 3090: 7,315 prefill / 203 decode at 32K, 6,767 / 246 on real text at 132K, 5,478 / 231 on real text at 484K, 3,828 / 136 at 974K (2/2 needles)" width="100%" /></a>
</p>

| Depth &amp; engine (`1× RTX 3090`, stock `UD-IQ4_XS` unless noted) | Prefill | Decode | Needles | Peak VRAM |
| :--- | ---: | ---: | :---: | ---: |
| 32K (`seppia` `v0.6.4`, `seal2` / 512K) | 7,315 tok/s | 203 tok/s | — | 21.2 GiB (`21,742 MiB`) |
| 100K, synthetic needle (`int8` / 262K · `seal2` / 512K) | **7,688** / 7,069 tok/s | 185 / 209 tok/s | 2/2 | 20.6 / 21.2 GiB |
| **132K, real technical text** (`seal2` / 512K) | 6,767 tok/s | **246 tok/s** | — | 21.2 GiB |
| **484K, real technical text** (`seal2` / 512K) | 5,478 tok/s | **231 tok/s** | — | 21.2 GiB |
| 487K, synthetic needle (`seal2` / 512K) | 5,270 tok/s | 179 tok/s | 2/2 | 21.2 GiB |
| **974K, 1M window (`seal2` / 1,048,576)** | **3,828 tok/s** | **136 tok/s** | **2/2** | **22.8 GiB** (`23,366 MiB`) |
| **1,021K, 1M window (`Unbound IQ4_XS`, `seal2`)** | **3,834 tok/s** | **166 tok/s** | **2/2** | **20.2 GiB** |
| 487K (`Strata`, `Unbound IQ3_XXS`, `int8` / 512K) | 3,265 tok/s | 133 tok/s | 2/2 | 21.8 GiB (`22,273 MiB`) |

On real technical prose, decode drops only **6 %** from 132K to 484K (**246 → 231 tok/s**). Synthetic needle filler reads lower (**209 → 179 tok/s**) because a 60-word random filler gives `DFlash2` nothing predictable to draft (`1.11` vs `1.82` accepted tokens/round). `llama.cpp` cannot boot 512K on 24 GiB, and `seppia` at 1M requires `--quant kv=seal2` (`int8` KV crashes in `qsa_indexer.cu:1409`).

---

### 3. vLLM W4A16 on two cards: reference baseline

<sub>Launchers: [`docs/setup.md`](docs/setup.md#vllm-w4a16-tp2-and-pp2) · notes: [`docs/engines.md`](docs/engines.md#vllm) · raw output: [`benchmarks/raw/logs/vllm_bench.out`](benchmarks/raw/logs/vllm_bench.out)</sub>

The 42.58 GiB `W4A16-FP8PLE` checkpoint leaves 23.08 GiB of weights on a 23.56 GiB device, so `TP1` fails at load with `CUDA out of memory`. On two cards (measured prior to the BAR1 P2P DKMS setup, `NCCL_P2P_DISABLE=1`):

| Layout | ctx / slots | 1 stream | 4 streams | 8 streams | 16 streams | 24 streams |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| TP2 (Marlin W4A16, BF16 KV) | 262,144 / 8 | **226.5** | 337.8 | 745.2 | — | — |
| PP2 | 32,768 / 8 | 182.2 | — | 853.4 | — | — |
| PP2 | 8,192 / 24 | 170.2 | 539.7 | 854.9 | 1,423.7 | **1,697.4** |

Single-stream B-tree on `TP2`: `prompt=184 out=9401`, TTFT `0.14 s`, **227.2 tok/s**, compiles (10 classes). `PP2` plateaus near `1,700 tok/s` (`1,687.9` at 48 slots) at an **8K** window, and 1M context cannot fit (`487,709`-token KV capacity at 262K). On the same two cards at a full **262K** window, `QEngine 2.2.0 TP2 + DFlash2 + BAR1 P2P` reaches **686.0 tok/s** solo and **2,308.1 tok/s** @16 streams.

---

### 4. Third-party harnesses (`club-3090` &amp; `c1json`), prefix cache, and sampling A/B

<p align="center">
  <a href="assets/dashboard/chart-prefix-cache.svg"><img src="assets/dashboard/chart-prefix-cache.svg" alt="Prefix-cache time to first token on a repeated 5,098-token prompt: seppia 0.61 s cold vs 0.00 s cached (255x), Strata 1.22 s vs 0.06 s (20x)" width="100%" /></a>
</p>

<details>
<summary>Expand: <code>club-3090</code> canonical cross-check (Issue #1), <code>c1json</code> breakdown (why 1,039 did not reproduce), prefix cache, and sampling A/B</summary>

#### Canonical `club-3090` probe (`bench/club_probe.py`, 3 warmups + 5 runs)

| Engine &amp; layout | Cards | P2P | Narrative (`temp=0.6` wall / dec) | Code (`temp=0.6` wall / dec) | Narrative (`T=0` wall / dec) | Code (`T=0` wall / dec) |
| :--- | :---: | :---: | ---: | ---: | ---: | ---: |
| `seppia` `main` `cu135` (`seal2` 512K) | 1 | — | 244.0 / 244.2 | 413.0 / 413.3 | 297.2 / 297.4 | 515.7 / 515.8 |
| `QEngine` 2.2.0 + `DFlash2` (262K) | 1 | — | 293.5 / 296.1 | 436.5 / 443.2 | 294.4 / 296.7 | 452.7 / 459.7 |
| `QEngine` 2.2.0 `TP2` + `DFlash2` | 2 | `CNS` | 332.0 / 335.6 | 472.7 / 483.0 | 337.7 / 341.4 | 488.2 / 497.9 |
| **`QEngine` 2.2.0 `TP2` + `DFlash2`** | **2** | **`OK`** | **398.7 / 402.8** | **601.6 / 613.8** | **402.0 / 406.1** | **598.8 / 610.3** |
| `QEngine` 2.2.0 `TP3` + `DFlash2` | 3 | `CNS` | 362.5 / 366.2 | 522.1 / 531.6 | 363.7 / 367.3 | 505.4 / 514.1 |
| **`QEngine` 2.2.0 `TP3` + `DFlash2`** | **3** | **`OK`** | **422.2 / 426.1** | **625.7 / 636.9** | **431.0 / 435.0** | **626.0 / 636.7** |

#### Structured output on `alesha-pro/Strata`'s own `c1json` harness (1× 3090, engine-side `decode_ms`)

| Prompt kind | 1K decode | 1K prefill | 8K decode | 8K prefill |
| :--- | ---: | ---: | ---: | ---: |
| `count` (1..600) | **553.9** | 3,499 | 534.3 | 4,187 |
| `table` (number copy) | 453.5 | 3,661 | **464.7** | 3,980 |
| `array` (200 records) | 402.3 | 3,404 | 409.9 | 4,366 |
| `extract` (doc → schema) | 403.2 | 3,341 | 341.3 | 3,842 |
| `csv` (computed cols) | 400.5 | 3,522 | 360.6 | 4,087 |
| `toolcall` (JSON schema) | 213.3 | 2,854 | 217.0 | 3,646 |
| `free` (free text) | 205.3 | 3,189 | 196.6 | 4,123 |

The claimed **1,039 tok/s does not reproduce** on this box — not with their prompts and not with their counter. Throughput splits cleanly into copy-heavy output (**400–554 tok/s**, drafter hits) and free-form output (**197–217 tok/s**, drafter misses).

#### Prefix cache (5,098-token prompt sent twice) &amp; Greedy vs sampling A/B (B-tree)

| Engine | Cold TTFT | Cached TTFT | `cached_tokens` | Greedy `T=0` B-tree | Sampled `T=1.0 p=.95 k=20` |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `seppia` | 0.61 s | **0.00 s** | 5,098 | **482.7 tok/s** | 474.1 tok/s |
| `Strata` | 1.22 s | **0.06 s** | 5,093 | **400.4 tok/s** | 369.9 tok/s |

</details>

---

### 5. Agent loop: does the server actually finish multi-step coding tasks?

<sub>Protocol &amp; metric definitions: [`bench/agent_loop.md`](bench/agent_loop.md) · tasks: [`bench/agent_tasks/`](bench/agent_tasks/README.md) · raw JSONL: [`bench/results/`](bench/results/README.md)</sub>

Nine multi-step tasks (three code generation, three debugging, three multi-file refactors) with four file/shell tools, a 14-step budget, and an isolated grader outside the workspace. Each server ran all nine tasks serially and then four in flight:

| Configuration | Passed (serial / 4 in flight) | Mean e2e (serial / 4) | Wall for 9 tasks (serial / 4) | Aggregate (serial / 4) |
| :--- | :--- | :--- | :--- | :--- |
| **seppia, 1× 3090** | 9/9 · 9/9 | **2.1 s** · 6.6 s | **19.1 s** · **17.4 s** | 276 · 284 tok/s |
| vLLM PP2, 2× 3090 | 9/9 · 9/9 | 4.4 s · 9.5 s | 39.5 s · 28.5 s | 139 · 262 tok/s |
| Strata, 3× 3090, batch 32 | 8/9 · 9/9 | 6.0 s · 22.1 s | 54.0 s · 58.0 s | 249 · 131 tok/s |

On short interactive turns (median ~550 generated tokens), **per-stream decode latency dominates**: single-card `seppia` held `427 tok/s` per turn against `184` (`vLLM`) and `312` (`Strata`), finishing all 9 tasks in **19.1 s**. Note that this run predates `QEngine 2.2.0 TP3 + BAR1 P2P`, which now combines `~237 tok/s` per stream at 8-way concurrency (`1,889.7 tok/s` aggregate) with `734.6 tok/s` single-stream bursts.

---

<a id="pushing-tps-further"></a>

## How to push TPS even further

All seven actionable `sm_86` levers have now been measured on this server (only `HyperQwen` NVFP4's separate 43 GB Docker image was skipped because 262K 3-card `QEngine` already exceeds its 8K multi-stream ceiling):

| Lever | Status | Measured result | Trade-off |
| :--- | :---: | :--- | :--- |
| **1. Stock `UD-IQ4_XS` + `seppia main` (`cu135` kernels `#141/#143/#145/#146`)** | **Applied** | `565 → 644.6 →` **`680.0`** (`seal2` 512K) / **`691.2 tok/s`** (`int8` 262K), `-1.6 GiB` VRAM | 1/10 borderline refusals vs 0/10 on `Unbound` |
| **2. `QEngine 2.2.0` + `RadixArk/Qwen4-35B-A3B-Dflash2` (`FLASH_DFLASH_MODEL`)** | **Applied** | **+28–35 %** solo (`414.2 → 557.6` TP2, `458.7 → 588.8` TP3); **`1,004.1` @8** on 1 card | +0.23–0.27 GB VRAM/card |
| **3. Permanent bare-metal PCIe BAR1 P2P (`nvidia-open-p2p` DKMS + ACS off)** | **Applied** | **+23–25 %** more solo (**`686.0` TP2, `734.6` TP3**) &amp; **+52–61 %** 16-stream TP (**`2,610.3`**) | Needs 32 GiB ReBAR; use [`scripts/nvidia-p2p-rebuild.sh`](scripts/nvidia-p2p-rebuild.sh) on driver upgrades |
| **4. `QEngine --replicas 3` (shared 20.8 GB pinned host n-gram table)** | **Applied** | **`3,425.6` @32** (`A-KF`) → **`3,703.4` @32 / `4,037.5 tok/s` @48** (`B` stock) at 262K/card | Per-request KV capped to 1 card (262K) instead of TP3's 3.1M pool |
| **5. `QEngine` Checkpoint `B` (`bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine`)** | **Measured** | **`522.7` solo / `1,134.5` @8** (1×), **`689.5`** B-tree (TP2), **`714.4` / `2,704.3` @16** (TP3), **`4,037.5` @48** (`--replicas 3`) | HumanEval drops `-1.2 pp` (**`151/164` = 92.1 %** vs `153/164` `A-KF`), 1× B-tree `compiles=False` |
| **6. Reversible GDDR6X `+1000 MHz` real OC (`NVML +2000` → `10,501 MHz`)** | **Measured (reversible)** | `seppia`: `691.2 →` **`716.2`** (`int8`, `720.1` peak) / `680.0 →` **`702.1`** (`seal2`, **+3.3 %**); `QEngine B`: **`737.5`** (TP3) &amp; **`4,441.0` @48** (+10.0 %) | Hits `350 W` TDP cap on `TP3 @16` (`2,637.9`), `Memory Current Temp` &amp; `ECC` hidden (`N/A` in `nvidia-smi`); **keep `0 MHz` 24/7** |
| **7. `seppia --drafter hybrid --suffix-corpus` (`37M` agent corpus, 512K)** | **Measured** | `code_edit_probe`: `790.8 →` **`807.2 tok/s`** (+2.1 %); B-tree `481.7 →` **`500.4 tok/s`** (+3.9 %) | Short non-corpus prompts slow down `-5.9 %` (`680.0 → 639.9`) |
| **8. `syv-ai/HyperQwen` NVFP4 + INT8 GDN recurrent state** | **Skipped** | Superseded at 262K by 3-card `QEngine B --replicas 3` (**`4,037.5–4,441.0 tok/s` @48**) | Would have required a separate 43 GB checkpoint + 11 min container compile for `≤8K` slots |

#### Public HumanEval (`164` tasks, isolated `python -I` `pass@1`) &amp; GDDR6X `+1000 MHz` summary

| Configuration | Clock mode | HumanEval `pass@1` | Mean decode (HE) | Short code (`T=0`) | Aggregate batch | Log |
| :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| `seppia` `main` `UD-IQ4_XS` + `DFlash2` (`seal2` 512K) | Stock (`0 MHz`) | **153 / 164 (93.3 %)** | 791.3 tok/s | 680.0 (`691.2` `int8`) | — | [`humaneval_seppia_seal2.txt`](benchmarks/raw/logs/humaneval_seppia_seal2.txt) |
| `seppia` `main` `SC117 UD-IQ4_XS` (`seal2` 512K) | Stock (`0 MHz`) | **155 / 164 (94.5 %)** | 775.6 tok/s | 652.8 (`770.7` edit) | — | [`humaneval_sc117_ud.txt`](benchmarks/raw/logs/humaneval_sc117_ud.txt) |
| `seppia` `main` `Unbound v1.1 IQ4_XS` (`seal2` 512K) | Stock (`0 MHz`) | **153 / 164 (93.3 %)** | 707.8 tok/s | 617.0 (`712.2` edit) | — | [`humaneval_unbound_v11.txt`](benchmarks/raw/logs/humaneval_unbound_v11.txt) |
| `QEngine` 2.2.0 `A-KF` `TP3` + BAR1 P2P | Stock (`0 MHz`) | **153 / 164 (93.3 %)** | 813.0 tok/s | **734.6** | **2,610.3** (`@16`) | [`humaneval_qe_akf_tp3.txt`](benchmarks/raw/logs/humaneval_qe_akf_tp3.txt) |
| `QEngine` 2.2.0 `B` (`INT4`) `TP3` + BAR1 P2P | Stock (`0 MHz`) | **151 / 164 (92.1 %)** | **848.2 tok/s** | 714.4 (`689.5` B-tree TP2) | **2,704.3** (`@16`) · **4,037.5** (`@48` rep3) | [`humaneval_qe_b_tp3.txt`](benchmarks/raw/logs/humaneval_qe_b_tp3.txt) |
| `seppia` `int8` 262K / `seal2` 512K | **GDDR6X +1000 MHz** | — | — | **716.2** / **702.1 tok/s** | — | [`gddr6x_oc_seppia_results.txt`](benchmarks/raw/logs/gddr6x_oc_seppia_results.txt) |
| `QEngine` `B` (`1×` / `TP3` / `--replicas 3`) | **GDDR6X +1000 MHz** | — | — | **543.5** / **737.5 tok/s** | **1,165.6** (`1×@8`) · **4,441.0** (`rep3@48`) | [`gddr6x_oc_qe_b_rep3_results.txt`](benchmarks/raw/logs/gddr6x_oc_qe_b_rep3_results.txt) |

---

## Claims vs measured

External repositories audited via GitHub API on **9–12 December 2026** (`quant-mind/Qwen4-35B-A3B-SM86-Fast` returns **404** and is excluded). Full notes: [`docs/repos.md`](docs/repos.md).

| Repository / engine | Published claim (1× 3090 unless noted) | Measured here | Verdict |
| :--- | ---: | ---: | :--- |
| [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | code `430.5`, prefill `7,976` | **691.2 / 680.0** short, **541.2** B-tree, `7,688` prefill | Higher on decode, parity on prefill |
| [`bpx03/QEngine`](https://github.com/bpx03/QEngine) | **607.7** code / **396.3** prose (2× 3090, `temp=0.6`) | `A-KF` TP2: **601.6 wall (`613.8` dec) / 398.7 prose**; `B` TP2: **639.9 (`654.0` dec) / 433.2**; `B` TP3 **687.7 (`703.6` dec)**; **734.6** solo (`A-KF`) | **Reproduced** (`DFlash2` + BAR1 P2P, [Issue #1](https://github.com/sayomiyori/qwen4-35b-a3b-lab/issues/1)) |
| [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata) | **1,039** solo | 403.1 B-tree / 553.9 (`c1json`) | **Not reproducible** |
| [`syv-ai/HyperQwen`](https://github.com/syv-ai/HyperQwen) `dflash` | prose 208, code 435–452, HumanEval 692 | prose **297.2**, code **541.2–691.2**, **HumanEval 791.3 dec** (`93.3 %` on `seppia`) | Higher here on all three |
| [`syv-ai/HyperQwen`](https://github.com/syv-ai/HyperQwen) `conc` | **2,820 tok/s** over 96 requests (1× 3090) | **1,134.5** @8 (`1×` `QEngine B`); **2,704.3** @16 (`TP3 B`); **4,037.5** @48 (`--replicas 3`, 262K) | 43 GB container skipped; 3-card 262K fleet exceeds 2,820 |
| [`lulakien/qwen4-35b-a3b-2x3090`](https://github.com/lulakien/qwen4-35b-a3b-2x3090) | 546 code, 1,026 @4 streams, 1M ctx (vLLM) | **226.5** code, **337.8** @4, 1M KV does not fit | **2.4× lower; 1M rejected** |
| [`JakeATX/llamAmpere`](https://github.com/JakeATX/llamAmpere) | 323–343 (`temp=1`) | 507.6–691.2 | Higher here |
| Stock `llama.cpp` | 110–134 (158 with MTP) | **213.0** (`MTP n=4`) | 1.6× |
| [`mw00/project-maya`](https://github.com/mw00/project-maya) `v1.2.8` | 1.6× decode, 2.2× drafting | 155.0 vs seppia 691.2 | 4.5× behind |

---

## Rig topology

No NVLink bridges exist on this box — every multi-GPU transfer crosses PCIe 4.0 ×16. With `gpu-unlock/2.0.0` + `nvidia-open-p2p/580.196.07` DKMS + root-port PCIe ACS disabled (`nvidia-p2p-acs.service`), **full 3-way bare-metal BAR1 P2P (`OK` across all 6 directions, `26.31–26.37 GB/s`)** is active without rebooting or losing persistence across kernel updates. Full host notes: [`sayomiyori/3x3090-ai-lab`](https://github.com/sayomiyori/3x3090-ai-lab).

```mermaid
flowchart LR
    subgraph Host["Host · EPYC 7543 · 503 GiB RAM · NVMe 915 GiB"]
        ENGRAM[("20B Engram / PLE Table\nPinned RAM & Page Cache\n0 GiB VRAM")]
    end

    subgraph Daily["Daily 2-card mode (:8003 + :8095)"]
        G0["GPU 0 · RTX 3090 24 GiB\nseppia main cu135 :8003\nStock UD-IQ4_XS + DFlash2\n680 @512K seal2 · 691 @262K int8"]
        G1["GPU 1 · RTX 3090 24 GiB\nFree / A-B & TP2 partner\n(PHB 26.37 GB/s BAR1 P2P)"]
        G2["GPU 2 · RTX 3090 24 GiB\nStrata :8095 (0/10 refusals)\nUnbound IQ3_XXS · 512K ctx\n403.1 B-tree · 133 @487K"]
    end

    subgraph Multi["Multi-card QEngine 2.2.0 + DFlash2 (:8080)"]
        TP["TP2 / TP3 · BAR1 P2P (26.4 GB/s)\nA-KF TP3: 734.6 solo · 2,610 @16 · 93.3% HE\nB INT4: 689.5 B-tree TP2 · 2,704 @16 TP3"]
        REP["--replicas 3 · 48 dynamic slots\n3 × 262K ctx · shared 20.8 GB host n-gram\nB: 3,703 @32 · 4,038 @48 (4,441 OC)"]
    end

    ENGRAM --> G0
    ENGRAM --> G2
    ENGRAM --> TP
    ENGRAM --> REP
    Daily -.->|"qe_tp2.sh / qe_tp3.sh / qe_replicas3.sh"| Multi

    classDef neutral fill:#140F11,stroke:#2C1F23,color:#F4EEEC
    classDef accent fill:#220D11,stroke:#DC2626,color:#F4EEEC
    classDef muted fill:#191215,stroke:#6E262B,color:#D8CCCE
    class G1,ENGRAM neutral
    class G0,TP,REP accent
    class G2 muted
```

| Part | Detail |
| :--- | :--- |
| GPUs | 3× NVIDIA RTX 3090 24 GiB (`sm_86`, 350 W stock, no overclock, 32 GiB Resizable BAR, `boot_vga=0`, **no NVLink**) |
| Interconnect &amp; P2P | `GPU 0 ↔ GPU 1` via PCIe 4.0 ×16 host bridge (`PHB`); `GPU 2` via second host bridge in NUMA 0 (`NODE`). Bare-metal BAR1 P2P **`OK` across all 6 pairs** (`26.31–26.37 GB/s` unidirectional `cudaMemcpyPeerAsync`; earlier Dec 8–10 `CNS` runs preserved for comparison) |
| CPU &amp; RAM | AMD EPYC 7543 (64 threads, Milan), **503 GiB** usable DDR4 |
| Storage | NVMe, 915 GiB (GGUF/QEngine shards + 20B n-gram table cached/pinned in RAM) |
| OS / driver / CUDA | Ubuntu 24.04.5, kernel `6.8.0-151-generic`, NVIDIA **`580.196.07`** (`nvidia-open-p2p` + `gpu-unlock/2.0.0` DKMS), CUDA `12.8–13.5` |

Rig snapshots captured on the host: [`logs/rig/rig-snapshot-2026-12-12-p2p.txt`](logs/rig/rig-snapshot-2026-12-12-p2p.txt) (BAR1 P2P `OK`) and [`logs/rig/rig-snapshot-2026-12-09.txt`](logs/rig/rig-snapshot-2026-12-09.txt) (stock `CNS`).

---

## Engines and weights

### Inference engines ([`docs/engines.md`](docs/engines.md))

| Engine | Upstream | Version | Verdict |
| :--- | :--- | :--- | :--- |
| **seppia** | [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | `main` `d1d7b4f` (`cu135`) | **1-GPU solo &amp; 1M leader** — **691.2 / 680.0 tok/s**, `SealKV` 512K–1M on 24 GiB (`1` slot only) |
| **QEngine** | [`bpx03/QEngine`](https://github.com/bpx03/QEngine) | `2.2.0` (`ad5e020`, `cu135`) | **Multi-GPU &amp; batch leader** — `A-KF`: **734.6** solo TP3 P2P (`93.3%` HE); `B` (`INT4`): **689.5** B-tree TP2, **2,704.3** @16 TP3, **4,037.5** @48 `--replicas 3` (`4,441` OC) |
| **Strata** (fork) | [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata) | `ead3842` | Uncensored GGUF 512K (`403.1` B-tree) &amp; 3-card layer split (`829.5` @8; `DFlash2` drops to `MTP` under split) |
| **Strata** (upstream) | [`Niko1221/Strata`](https://github.com/Niko1221/Strata) | `0.2.28` | Base of the fork above |
| **vLLM W4A16** | [`vllm-project/vllm`](https://github.com/vllm-project/vllm) | `0.34.0` (`cu130`) | 2 cards required (TP1 OOM) — `226.5` solo TP2, **1,697.4 tok/s** over 24 slots PP2 @8K ctx |
| **llama.cpp** | [`ggml-org/llama.cpp`](https://github.com/ggml-org/llama.cpp) | `b13004` | Reference baseline (`213 tok/s` with `MTP n=4`), no 512K on 24 GiB |
| **Maya** | [`mw00/project-maya`](https://github.com/mw00/project-maya) | `v1.2.8` | `155 tok/s` (`auto` draft); `--ablate` refusal-direction vector is useful |

Reviewed, not run: [`kaiLLM`](https://github.com/the-kaitchup/kaiLLM), [`NInfer-3090`](https://github.com/ashalliants/ninfer-3090), [`llamAmpere`](https://github.com/JakeATX/llamAmpere), [`HyperQwen`](https://github.com/syv-ai/HyperQwen), [`Mooncake`](https://github.com/kvcache-ai/Mooncake).

### Weights and drafters ([`docs/weights.md`](docs/weights.md))

| Role | Set | Source | Disk / GPU footprint |
| :--- | :--- | :--- | ---: |
| 1-GPU speed default | **Stock `UD-IQ4_XS`** | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) | 19.0 GiB (+ 11.5 GiB host engram) |
| QEngine native (`A-KF`) | **`KF4-DenseINT8`** | [`bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine`](https://huggingface.co/bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine) | ~18.9 GiB GPU + 20.8 GB host n-gram |
| QEngine high-TPS (`B`) | **`INT4-DenseINT4`** | [`bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine`](https://huggingface.co/bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine) | ~22.2–23.5 GiB GPU + 20.8 GB host n-gram |
| Uncensored (`0/10` refusals) | **Unbound v1.1** | [`nokeepai/Qwen4-35B-A3B-Unbound-GGUF`](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF) | 14.8 GiB (`IQ3_XXS`) / 19.3 GiB (`IQ4_XS`) |
| vLLM 2-card W4A16 | **`W4A16-FP8PLE`** | [`Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE`](https://huggingface.co/Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE) | 42.58 GiB (23.6 GiB GPU + 19 GiB PLE) |
| Low-VRAM GGUF | `GSQ-RCO IQ3_XXS` | [`ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) | 14.03 GiB |
| Block drafter | **`DFlash2`** | [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | 754 MB (`model.safetensors` / Radix) / 213 MiB (`q4_0-sel4`) |
| Base model | `Qwen4-35B-A3B` | [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) | 73 GiB (BF16) |

---

## How to reproduce

Full profiles, BAR1 P2P DKMS setup, pack conversion, and restore commands: [`docs/setup.md`](docs/setup.md). Launchers: [`scripts/`](scripts). Probes: [`bench/`](bench/README.md). Raw outputs: [`benchmarks/raw/`](benchmarks/raw/README.md).

```bash
# 1× RTX 3090: seppia main cu135 + stock UD-IQ4_XS + DFlash2, 512K seal2 (680.0 short / 481.7 B-tree; swap kv=int8 --ctx 262144 for 691.2)
CUDA_VISIBLE_DEVICES=0 seppia serve Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf \
  --drafter dflash2 --drafter-path ./dflash2-radix \
  --quant kv=seal2 --embed-host --ctx 524288 --port 8003

# 2× or 3× RTX 3090: QEngine 2.2.0 tensor parallel + DFlash2 + BAR1 P2P (686.0 TP2 / 734.6 TP3 solo; 2,308 / 2,610 @16)
./scripts/qe_tp2.sh          # --devices 0,1, FLASH_DFLASH=1, --max-ctx 262144
./scripts/qe_tp3.sh          # --devices 0,1,2, FLASH_PAR=tp, FLASH_DFLASH=1, 3.07M KV pool

# 3× RTX 3090 maximum fleet throughput: 3 independent 262K replicas sharing 20.8 GB pinned host n-gram (3,425.6 tok/s @32)
./scripts/qe_replicas3.sh    # --devices 0,1,2 --replicas 3, FLASH_DFLASH=1
```

Three non-obvious traps that cost real debugging time:
1. **Verify `QEngine` actually loaded `DFlash2`**: without `<model_dir>/dflash2` or `FLASH_DFLASH_MODEL=/path/to/model.safetensors`, Qwen4 silently falls back to `[flash] DFlash2 drafter: none found ... MTP drafts`, costing ~30 % single-stream speed.
2. **`strata --serve` has no `--gpus` flag and drops `DFlash2` under `--layer-split`**: pick cards exclusively via `CUDA_VISIBLE_DEVICES` (all cards free at start), and expect `MTP` fallback (`173.5 tok/s` solo) under layer split.
3. **1M context on `seppia` requires `seal2` KV**: `--quant kv=int8` works at 262K–512K, but crashes during generation at 1M (`qsa_indexer.cu:1409`).

---

## Caveats

| Caveat | Detail |
| :--- | :--- |
| Greedy vs sampled | Main tables use greedy `T=0` unless noted; `club-3090` rows report both `temp=0.6` and `T=0` |
| HTTP vs engine counter | Main tables measure HTTP end-to-end (`completion_tokens / (wall - TTFT)`); `c1json` uses engine-side `decode_ms` |
| Different quants | `seppia` runs `UD-IQ4_XS` (`19.0 GiB`) or `Unbound IQ4_XS` (`19.3 GiB`), `QEngine` runs `KF4-DenseINT8` (`A-KF`), `Strata`/`llama.cpp` run `IQ3_XXS` (`14.8 GiB`), `vLLM` runs `W4A16-FP8PLE` |
| `TP3` vs `--replicas 3` | `TP3` pools 3.07M KV tokens across all 3 cards and hits `734.6 tok/s` solo (`2,610.3` @16); `--replicas 3` runs three independent 262K instances (`508.6` solo, `3,425.6` @32) |
| Stock vs BAR1 P2P | Both no-P2P (`CNS`) and BAR1 P2P (`OK`) multi-GPU numbers are preserved in `docs/multi-card-3x3090.md` and `benchmarks/results.json` |
| Stock vs GDDR6X OC | All baseline tables use `0 MHz` stock clocks; `+1000 MHz` GDDR6X (`10,501 MHz`, NVML `+2000`) runs are separated and reset on exit |
| Excluded | Public suites beyond 164-task `HumanEval` (`SWE-bench`/`MMLU`), `Vision` on `QEngine`/`Strata`/`vLLM` (tested only on `seppia` GPU 0: `6/7` panel, `374.6 → 334.2 tok/s`, `reuse=none`), `HyperQwen` 43 GB Docker container, and **1M on `int8` KV or `vLLM`** |

---

## Docs

| Document | Scope |
| :--- | :--- |
| [`PROJECT-MAP.md`](PROJECT-MAP.md) | Unified map: repo boundaries, 31-stage chronology, live `GPU 0` snapshot, and full tree |
| [`docs/single-rtx-3090-benchmarks.md`](docs/single-rtx-3090-benchmarks.md) | Everything on **one** 3090: 691.2 / 680.0 tok/s, 1,134.5 @8 (`B`), 512K–1M `seal2`, VRAM math |
| [`docs/multi-card-3x3090.md`](docs/multi-card-3x3090.md) | 2× &amp; 3× 3090: layer split vs TP2/TP3 vs `--replicas 3`, `DFlash2` vs `MTP`, no-P2P vs BAR1 P2P (`26.37 GB/s`) |
| [`docs/seppia-512k-tuning.md`](docs/seppia-512k-tuning.md) | What moved `seppia` at 512K/1M: stock vs Unbound A/B, real-text vs needle depth, `cu134`/`cu135` builds |
| [`docs/faq.md`](docs/faq.md) | Short answers: 24 GB fit, fastest engine, DFlash2 vs MTP, BAR1 P2P without NVLink, 8–48 agents, quant choice |
| [`docs/stages.md`](docs/stages.md) | Chronological 31-stage engineering log with every run, dead end, fix, and caveat |
| [`docs/engines.md`](docs/engines.md) | 6 tested engines + 5 reviewed projects: exact versions, flags, and limits |
| [`docs/weights.md`](docs/weights.md) | Weight sets, `DFlash2` packs, disk/VRAM footprints, and format quirks |
| [`docs/repos.md`](docs/repos.md) | Audit of 13 third-party repos, published claims vs local measurements, 404 check |
| [`docs/methodology.md`](docs/methodology.md) | Hardware, prompts, counting rules, cross-project corrections, measurement traps |
| [`docs/setup.md`](docs/setup.md) | Exact launch commands, ports, `QEngine` + BAR1 P2P DKMS recipe, `vLLM` TP2/PP2, pack build |
| [`bench/`](bench/README.md) | Stdlib Python probe harness: 7-check panel, short/long code, `club_probe`, real-text depth, needles, batch |
| [`bench/agent_loop.md`](bench/agent_loop.md) | 9-task tool-calling agent benchmark: protocol, isolated grader, serial vs 4-way results |
| [`benchmarks/results.json`](benchmarks/results.json) | Single-source-of-truth JSON (114 measured records + dashboard spec driving `scripts/make-charts.py`) |
| [`benchmarks/raw/`](benchmarks/raw/README.md) | Raw run artifacts (panel JSONs, `c1json`, `QEngine`/`seppia`/`vLLM` logs) + `runs.csv` |
| [`logs/`](logs/README.md) | Engine startup logs and bare-metal rig snapshots (`CNS` and BAR1 P2P `OK`) |
| [`scripts/`](scripts) | Launchers and deterministic SVG dashboard generator (`scripts/make-charts.py`) |

---

## Dec 20–21 Engine Refresh (`seppia v0.8.2`, `QEngine 2.5.0`, `llamAmpere v0.9.1.2`)

Stock clocks (`0 MHz`), raw sanitized logs: [`results/engine-refresh-dec20/`](results/engine-refresh-dec20/).

| Engine / Profile | GPUs | `short_code` | `btree` | `batch 1 / 4 / 8 / 32` (agg) | `realdepth` (~104K) prefill / decode | Notes |
|---|---:|---:|---:|---:|---:|---|
| `seppia v0.8.2` (`int8`) | 1× | 475.1 (`474.5` solo) | 386.5 (`True`, 10 cls) | 478.2 / 481.0 / 481.1 / - | **10,407** / 288.1 | Fastest cold 104K prefill |
| `seppia v0.8.2` (`seal2`) | 1× | 464.2 (`514.3` `low`) | 360.2 (`False`, 10 cls) | 439.2 / 576.1 / **791.9** / - | 9,622 / 263.1 | `@8` `seal2` fix; `low` HE `151/164` (`474.7` wall), agent `9/9, 5.4s` |
| **`QEngine 2.5.0` (`B`)** | 1× | **680.7** (`697.1` warm) | 613.0 (`False`, 10 cls) | **612.1 / 835.4 / 1,198.2 / 1,655.5** | 8,337 / 259.6 | `0` errors across all batches |
| `QEngine 2.5.0` (`A-KF`) | 1× | 576.9 (`586.6` warm) | - | 501.7 / - / 1,036.7 / - | - | `0` errors |
| `QEngine 2.5.0` (`B`, TP2) | 2× | 676.9 (`709.2` warm) | 562.4 (`True`, 10 cls) | 620.1 / - / 1,399.8 / 2,065.5 (`1,849.4` @16) | - | Host-staged fallback: P2P check failed on `[1,2]`, root cause not isolated vs `2.4.0` `[0,1,2]` |
| `llamAmpere v0.9.1.2` | 1× | 375.5 (`384.4` warm) | 360.8 (`True`, 10 cls) | - | 3,319 / 208.2 | `cuda12` build |

Note: `qe250_tp2_b_realdepth.txt` was empty (0 bytes) and was omitted from the synced logs.

### New Dec 21 Engine: [`qwen4_fast v0.4.1`](https://github.com/chenwainuo/qwen4_fast) (`UD-IQ4_XS` `.q4iq`, `hybrid`, 262K `int8`)

1× RTX 3090 stock (`0 MHz`), single-client run (`GPU1=23513MiB`). Sanitized raw logs: [`results/new-engines-dec21/`](results/new-engines-dec21/).

| Probe | Effort | Result |
|---|---|---|
| `short_code` | `off` / `low` | 633.5 (632.9–634.2) / 455.6 (455.3–455.7) tok/s |
| `btree` | `off` | 466.8 tok/s (`compiles=True`, 10 cls, `ttft=0.09s`, `out=10405`) |
| `club` T=0.6 / T=0 (`wall_tps`) | `off` | **308.3 / 505.2** \| **299.5 / 510.7** (new 1× Qwen4 records) |
| `batch 1 / 4 / 8` (1-slot serialized) | `off` | **564.9** / 563.8 / 564.2 tok/s (`0` errors) |
| `realdepth @104,056` | `off` | 5,096 prefill / 280.8 decode (`20.4s` prefill) |
| **HumanEval (`max=16384`, `conc=1`)** | `off` | **155/164 (94.5 %) in `50.3s` — `666.5` agg wall / `981.8` mean decode** (`avg_ttft=70.3ms`) |
| `agent_loop serial` (9 tasks) | `low` | 9/9, 6.0 s/task (`301.8 tok/s`, 68 tool calls, 0.22 repairs, `wall=53.7s`) |

Packed existing `UD-IQ4_XS` shard 1 locally via `tools/pack_gguf_iq.py` into `.q4iq` (v0.4.1 prebuilt rejects raw GGUF).

### Dec 25 (Stage 34): `seppia v0.8.5` (`cu134`) & SealKV Matrix vs `v0.8.2`

1× RTX 3090 stock (`0 MHz`, isolated GPU 1, `40/40 resident`). Sanitized logs: [`results/seppia-v085-dec25/`](results/seppia-v085-dec25/) and [`stage34_seppia_v085_sealkv.txt`](benchmarks/raw/logs/stage34_seppia_v085_sealkv.txt). Bug report: [sfumato-ai/seppia#605](https://github.com/sfumato-ai/seppia/issues/605).

| Profile (ctx) | `short_code` (`off` / `low`) | `btree` (`off`) | `batch 1 / 4 / 8` (agg) | `realdepth` (~104K / 214K) prefill / decode | Notes |
| :--- | ---: | ---: | ---: | ---: | :--- |
| **`seppia v0.8.5` (`seal2` 512K)** | **631.8** / **681.1** | **405.5** (`True`, 10 cls) | 584.1 / **909.5** / 882.0 | **102.585 s** (1,017) / 238.9 | `club T=0.6`: `269.8 / 450.8` wall (`T=0`: `298.6 / 512.1`); **HE `155/164` (`41.1 s`, `800.4` wall)**; agent serial `9/9, 56.8 s`, p4 `7/9, 33.2 s` |
| **`seppia v0.8.5` (`int8` 262K)** | **621.7** / — | **407.9** (`True`, 11 cls) | 593.9 / **1,105.4** / **1,330.4** | **10.647 s** (9,800, `cpu_misses=0`) / 221.3 | Beats `QEngine 2.5.0 B` `@8` (`1,198.2`); unaffected by `#605` |
| **`seppia v0.8.5` (`seal2` 1M)** | **627.6** / — | — | — | **262.434 s** (817 @214K) / 187.9 | `23.43 GiB` VRAM, `cpu_misses=0` |

**SealKV prefill matrix at 104,339 tokens (`ctx=524288`, `40/40 resident`):**

| KV Format | `v0.8.5` `short_off` | `v0.8.5` `42K` (`reuse=none`) | `v0.8.5` `104K` prefill | `v0.8.2` `104K` prefill | Slowdown |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `int8` (262K, control) | 621.7 | — | **10.647 s** (`reuse=none`, 9,800 tok/s) | — | baseline |
| `seal2` (512K) | 631.8 | 19.390 s (2,167 tok/s) | **102.585 s** (`reuse=none`, 1,017 tok/s) | **10.880 s** (9,590 tok/s) | **9.4×** |
| `seal2` (`--kv-resident off`) | — | — | **102.794 s** (`reuse=none`, 1,015 tok/s) | — | **9.4×** |
| `seal3` (512K) | 625.7 | 19.690 s (2,134 tok/s) | **84.155 s** (+62,339 tok, 741 tok/s; sum 103.8 s) | **11.355 s** (9,189 tok/s) | **9.1×** |
| `seal4` (512K) | 640.6 | 19.476 s (2,157 tok/s) | **83.434 s** (+62,339 tok, 747 tok/s; sum 102.9 s) | **11.168 s** (9,343 tok/s) | **9.2×** |
| `seal42` (512K) | 635.1 | 19.480 s (2,157 tok/s) | **83.610 s** (+62,339 tok, 746 tok/s; sum 103.1 s) | **11.047 s** (9,445 tok/s) | **9.3×** |

Live GPU 0 stays on `seppia v0.8.2` (`ddf065c`, `seal2 512K`) until `#605` is resolved.

---

## License

MIT — see [`LICENSE`](LICENSE). Third-party engines, quantizations, and weights keep their own licenses; links are in [`docs/engines.md`](docs/engines.md) and [`docs/weights.md`](docs/weights.md).

---

<div align="center">

<sub><a href="https://github.com/sayomiyori">@sayomiyori</a> · <a href="README.ru.md">Русская версия</a> · <a href="PROJECT-MAP.md">Project Map</a> · <a href="docs/single-rtx-3090-benchmarks.md">Single 3090</a> · <a href="docs/multi-card-3x3090.md">3× 3090 &amp; P2P</a> · <a href="docs/faq.md">FAQ</a> · <a href="docs/stages.md">34-stage log</a> · <a href="llms.txt">llms.txt</a> · <a href="https://github.com/sayomiyori/3x3090-ai-lab">3x3090-ai-lab</a></sub>

</div>
