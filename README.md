<div align="center">

<img src="assets/hero-banner.svg" alt="qwen4-35b-a3b-lab — Qwen4-35B-A3B benchmarks on 1x, 2x and 3x RTX 3090" width="100%" />

<p>
  <img src="https://img.shields.io/badge/LANG-English-DC2626?style=flat-square&labelColor=140F11" alt="English" />
  <a href="README.ru.md"><img src="https://img.shields.io/badge/LANG-%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-3A262B?style=flat-square&labelColor=140F11" alt="Русский" /></a>
  <a href="https://github.com/sayomiyori/qwen4-35b-a3b-lab/stargazers"><img src="https://img.shields.io/github/stars/sayomiyori/qwen4-35b-a3b-lab?style=flat-square&logo=github&logoColor=F4EEEC&color=DC2626&labelColor=140F11" alt="GitHub Stars" /></a>
  <a href="https://github.com/sayomiyori/qwen4-35b-a3b-lab/commits/main"><img src="https://img.shields.io/github/last-commit/sayomiyori/qwen4-35b-a3b-lab?style=flat-square&logo=git&logoColor=F4EEEC&color=8F292F&labelColor=140F11" alt="Last Commit" /></a>
  <a href="docs/single-rtx-3090-benchmarks.md"><img src="https://img.shields.io/badge/1%C3%97%203090-Guide-8F292F?style=flat-square&logo=nvidia&logoColor=F4EEEC&labelColor=140F11" alt="1× 3090 Guide" /></a>
  <a href="docs/multi-card-3x3090.md"><img src="https://img.shields.io/badge/3%C3%97%203090-BAR1%20P2P-8F292F?style=flat-square&labelColor=140F11" alt="3× 3090 & BAR1 P2P" /></a>
  <a href="docs/stages.md"><img src="https://img.shields.io/badge/Log-37%20Stages-3A262B?style=flat-square&labelColor=140F11" alt="37-stage log" /></a>
  <a href="docs/setup.md"><img src="https://img.shields.io/badge/Docs-Setup-3A262B?style=flat-square&labelColor=140F11" alt="Setup" /></a>
  <a href="llms.txt"><img src="https://img.shields.io/badge/Index-llms.txt-3A262B?style=flat-square&labelColor=140F11" alt="llms.txt" /></a>
  <a href="https://github.com/sayomiyori/rtx3090-llm-benchmarks"><img src="https://img.shields.io/badge/Hub-rtx3090--llm--benchmarks-DC2626?style=flat-square&logo=github&logoColor=F4EEEC&labelColor=140F11" alt="rtx3090-llm-benchmarks" /></a>
  <a href="https://github.com/sayomiyori/3x3090-ai-lab"><img src="https://img.shields.io/badge/Host%20Rig-3x3090--ai--lab-3A262B?style=flat-square&logo=github&logoColor=F4EEEC&labelColor=140F11" alt="3x3090-ai-lab" /></a>
</p>

<p>
  <a href="assets/dashboard/badge-short-code.svg"><img src="assets/dashboard/badge-short-code.svg" alt="694 tok/s: 1x RTX 3090 short-code decode (seppia PR #713 693.5 at 320W / 689.3 1M, d1d7 691.2, QEngine 2.5 B 680.7, qwen4_fast 633.5; 916 on TP3 P2P)" width="32%" /></a>
  <a href="assets/dashboard/badge-long-code.svg"><img src="assets/dashboard/badge-long-code.svg" alt="758 tok/s: B-tree long-code decode on QEngine 2.4 B TP2 BAR1 P2P (613 QE2.5, 541 int8, 467 qwen4_fast, 428 v0.8.6-pre on 1x 3090)" width="32%" /></a>
  <a href="assets/dashboard/badge-batch-8.svg"><img src="assets/dashboard/badge-batch-8.svg" alt="4,729 tok/s aggregate across 48 streams on QEngine 2.4 B --replicas 3 (1x 3090: 1,330 @8 seppia v0.8.5 int8, 1,255 @4 v0.8.6-pre seal2, 1,819 @32 QEngine B)" width="32%" /></a>
</p>

<p>
  <a href="assets/dashboard/badge-prefill.svg"><img src="assets/dashboard/badge-prefill.svg" alt="10,407 tok/s 104K prefill on seppia v0.8.2 int8 (9,800 v0.8.5 int8, 9,622 v0.8.2 seal2; v0.8.6-pre fixes #605 to 7,665 tok/s)" width="32%" /></a>
  <a href="assets/dashboard/badge-context.svg"><img src="assets/dashboard/badge-context.svg" alt="1M context verified on seal2 KV (974K-1,021K, 2/2 needles, 22.8 GiB; PR #713 1M 689.3 solo, 6,374 prefill / 203.9 decode at 214K)" width="32%" /></a>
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

Hardware-verified benchmarking (8 Dec 2026 – 2 Jan 2027, 37 stages) of **Qwen4-35B-A3B** (35B MoE, ~3B active parameters per token, 20B n-gram / PLE table on NVMe + host RAM) on a **3× NVIDIA RTX 3090 (72 GiB VRAM, `sm_86`, permanent 3× 32 GiB Resizable BAR, BAR1 P2P at `26.30–26.40 GB/s` uni / `51.96–52.14 GB/s` bi, no NVLink)** + **AMD EPYC 7543** + **503 GiB RAM** server across twelve engines (`seppia`, `QEngine`, `qwen4_fast`, `Strata`, `Tundra`, `RustingStrata`, `Basalt-Ampere`, `NInfer`, `llamAmpere`, `llama.cpp`, `MayaEngine`, `vLLM`). The repository includes launch settings, sanitized logs and standard-library Python probes.

Only own one card? Start with [**Qwen4-35B-A3B on a single RTX 3090**](docs/single-rtx-3090-benchmarks.md) — **693.5 tok/s** solo (`seppia PR #713` on `320 W` GPU 0; **689.3 tok/s** at `1M` and **298.9** `T=0.6` / **325.8** `T=0` prose), **691.2 tok/s** (`seppia d1d7b4f int8`), **680.7 tok/s** (`QEngine 2.5.0 B`), **681.1 / 631.8 tok/s** (`seppia v0.8.5 seal2`, **155/164 = 94.5 % HumanEval in 41.1 s**), **1,330.4 tok/s @8** (`seppia v0.8.5 int8`), **1,270.7 @4** (`PR #713 int8`), **1,255.2 tok/s @4 / 1,206.2 @8** (`seppia v0.8.6-pre seal2`), **1,819.0 tok/s @32** (`QEngine 2.4.0 B`), **10,407 tok/s** 104K cold prefill (`seppia v0.8.2 int8`), and **1M verified on `seal2` KV** (`22.8 GiB`, 2/2 needles).

Every figure below was measured on this server and backed by committed logs in `results/` and `benchmarks/raw/`. Unverified or failing regimes — **1M context on `int8` KV** (crashes in `qsa_indexer.cu:1409`; `seal2` holds 1M cleanly), **`seppia v0.8.5` SealKV prefill regression** ([sfumato-ai/seppia#605](https://github.com/sfumato-ai/seppia/issues/605): 9.1–9.4× slower at 104K; **fixed in `v0.8.6-pre` / `v0.8.7`**), **`seppia v0.8.7` / `v0.8.8-dev` `>2K` decode & `seal2` `slots=2` regression** (`btree 361–364`, `104K` dec `178–181`; **fixed in `PR #713`** at `455.1` B-tree & `227.3` @104K, and `--max-batch 4` restores `1,088 @4 / 1,133 @8` + `509.8` 4-stream JSON-schema), **1M on `vLLM`** (KV capacity is 487K tokens), **suites beyond 164-task HumanEval** (`SWE-bench`/`MMLU` not run), and third-party **1,039 tok/s** claims that did not reproduce on their own harness — are marked explicitly as limits. Stock-clock baselines (`0 MHz`) and reversible **GDDR6X `+1000 MHz` (`10,501 MHz`)** OC runs are kept strictly separate.

**[Stage 37 · GPU 0 refresh, 2 January 2027](results/gpu0-20270102/README.md)** covers 20 profiles on one RTX 3090 at 350 W. On short code, the live seppia v0.8.2 averaged **684.5 tok/s** and v0.9.0 averaged **635.2**. QEngine B reached **652.8** on the first prompt and **1,356.7** on its second repeat with lookup. The report separates repeats, four-client throughput and long-code syntax. vLLM 0.36.0 served two test requests on one card with CPU offload.

**Stage 36 · 30 December 2026.** Permanent **3× 32 GiB BAR1** (`geforce-bar1-resize`) + ACS root-port fix (`0000:c0:03.1`) deliver `51.96–52.14 GB/s` bi / `1.03–1.06 us` P2P (`6/6`). Live GPU 0 remains on **`seppia v0.8.2` (`ddf065c`, `seal2` 512K)** while Stage 36 benchmarked `v0.8.7` (`cu134`), `main v0.8.8` (`8ab05461`), and `PR #713` (`2329333d`, **`693.5 tok/s` solo**, **`298.9` `T=0.6` prose**, **`509.8` 4-stream JSON-schema** with `--max-batch 4`) exclusively on `320 W` GPU 0. Full chronology: [`docs/stages.md`](docs/stages.md).

---

## TL;DR

On **one RTX 3090** (stock clocks), single-stream short-code decode reaches **693.5 tok/s** (`seppia PR #713` `seal2` 512K on `320 W` GPU 0; **689.3 tok/s** at `1M` and **298.9 / 325.8** `club` prose), **691.2 tok/s** (`seppia d1d7b4f int8` 262K) and **680.0 tok/s** (`seal2` 512K), **680.7 tok/s** (`697.1` warm on `QEngine 2.5.0 B`), **681.1 low / 631.8 off** (`seppia v0.8.5 seal2`), and **633.5 tok/s** (`qwen4_fast v0.4.1`, `308.3 / 505.2` `club` wall); `--drafter hybrid --suffix-corpus` pushes code-edit probes to **807.2 tok/s**. Single-card multi-stream batching reaches **1,330.4 tok/s @8** (`seppia v0.8.5 int8`), **1,270.7 @4** (`PR #713 int8`), **1,255.2 @4 / 1,206.2 @8** (`seppia v0.8.6-pre seal2`), and **1,819.0 tok/s @32** (`QEngine 2.4.0 B`), while cold 104K prefill peaks at **10,407 tok/s** (`seppia v0.8.2 int8`). Across **two and three PCIe 4.0 ×16 cards without NVLink**, permanent **BAR1 P2P** (`51.96–52.14 GB/s` bi) + adaptive `DFlash2` in **`QEngine 2.4.0`** (`b6e103c`) reaches **833.2 tok/s** (`TP2` `B`, `758.1` B-tree), **845.1 solo / 2,014.1 @8 / 2,781.4 @16** (`mixed 2+1` `B`), **915.9 tok/s** (`953.2` peak, `TP3` `B`), and **4,729.0 tok/s across 48 concurrent 262K streams** on `--replicas 3` `B` at stock `0 MHz` clocks. Full multi-card &amp; P2P breakdown: [`docs/multi-card-3x3090.md`](docs/multi-card-3x3090.md); 512K/1M tuning: [`docs/seppia-512k-tuning.md`](docs/seppia-512k-tuning.md).

| Workload | Best on this box (stock unless marked OC) | Engine, weights &amp; layout |
| :--- | ---: | :--- |
| **1× 3090**, short code (512K `seal2` / 262K `int8`) | **693.5** (`PR #713` `320W`) · **691.2** (`d1d7`) · **689.3** (`1M`) | `seppia PR #713` (`693.5` `seal2` / `689.3` `1M`); `d1d7b4f` (`691.2`, `716.2` OC); `QEngine 2.5.0 B` `680.7`; `v0.8.5` `681.1` `low` |
| **1× 3090**, code-edit probe (`--drafter hybrid`) | **807.2 tok/s** (vs `790.8`) | `seppia` `seal2` 512K + `DFlash2` + `37M` suffix corpus (`500.4` B-tree, `639.9` short) |
| **1× 3090**, short code, uncensored (`0/10` refusals) | **652.8 tok/s** `SC117` (`617.0` `v1.1`) | `seppia main` `d1d7b4f`, `SC117 UD-IQ4_XS` (`770.7` edit, **155/164 = 94.5 %** HE @ `775.6`, `-4.0 %` vs Stock) |
| **1× 3090**, long code (9–11.4K B-tree, compiles) | **541.2** (`int8`) / **500.4** (`hybrid`) / **466.8** (`qwen4_fast`) | `seppia` stock `UD-IQ4_XS` (`507.6` `Unbound`; `428.4` `v0.8.6-pre`; `QEngine 2.5.0 B` `613.0` `False`) |
| **1× 3090**, concurrent streams (262K–512K) | **1,330.4** `@8` (`v0.8.5`) · **1,255.2** `@4` (`v0.8.6`) · **1,819.0** `@32` | `seppia v0.8.5 int8` (`1,330.4 @8`), `v0.8.6-pre seal2` (`1,255.2 @4 / 1,206.2 @8`), `QEngine 2.4.0 B` (`1,819.0 @32`) |
| **2× 3090**, tensor parallel (`TP2` + BAR1 P2P) | **833.2** `B` (`830.8` `A-KF`) · **2,496.4** `@16` · **2,829.8** `@32` | `QEngine 2.4.0` + `DFlash2`, 262K (`B`: `758.1` B-tree `False`, `1,840.1 @8`; `A-KF`: `2,775.4 @32`) |
| **3× 3090**, mixed `2+1` (`--replicas mixed`) | **845.1** solo · **2,014.1** `@8` · **2,781.4** `@16` · **3,183.1** `@48` | `QEngine 2.4.0 B` (TP2 + 1-card behind one port; fastest aggregate at 8–16 streams) |
| **3× 3090**, tensor parallel (`TP3` + BAR1 P2P) | **915.9** `B` (`953.2` peak) · **2,738.4** `@16` `A-KF` · **2,818.0** `@32` `B` | `QEngine 2.4.0` + `DFlash2`, 3.1M shared KV (`B`: `726.2` B-tree `True`; `A-KF`: `698.0 / 715.0` `club` code) |
| **3× 3090**, 3-replica fleet (`--replicas 3`, 262K/card) | **4,729.0** `@48` · **3,859.1** `@32` · **4,040.6** `@64` | `QEngine 2.4.0 B` (`677.2` solo, `3,585.0 @24`), stock `0 MHz`, `0` errors |
| **Public HumanEval** (164 tasks, `python -I` `pass@1`) | **155/164 (94.5 %)** `off` · **160/164 (97.6 %)** `xhigh` | `seppia v0.8.5 seal2` (**`41.1 s`**, `800.4` wall), `qwen4_fast` (`50.3 s`, `666.5` wall), `SC117` (`775.6` dec) |
| Single stream, `club` free text / code (`T=0.6` wall) | **308.3 / 505.2** (1×) · **453.6 / 698.0** (3×) | `qwen4_fast v0.4.1` (1×) · `QEngine 2.2 B` / `2.4 A-KF` TP3 BAR1 P2P (3×) |
| Cold prefill at 104K prompt (1× 3090) | **10,407** (`v0.8.2 int8`) · **9,800** (`v0.8.5 int8`) · **9,622** (`v0.8.2 seal2`) | `v0.8.5` SealKV regressed to `1,017` (`#605`); **`v0.8.6-pre` restored `7,665` (`seal2`) / `9,797` (`fp8` 84K)** |
| Real-text decode at 132K / 484K depth (1× 3090) | **246** / **231 tok/s** | `seppia` `seal2` 512K (`288.1` @104K `v0.8.2 int8`, `280.8` @104K `qwen4_fast`) |
| Deepest verified context (1× 3090) | **1M** (`974K–1,021K`, 2/2 needles) | `seppia` + `seal2` (**136 tok/s** stock in `22.8 GiB`; **166** Unbound in `20.2 GiB`; `v0.8.6` `6,295 / 175.5` @214K) |
| Prefix-cache hit (5,098 tok repeated) | **TTFT 0.00 s** (255×) | `seppia` (`0.61 s` cold to `0.00 s` cached); `Strata` `1.22 s` to `0.06 s` |
| 9-task tool-calling agent loop (serial / 4 in flight) | **9/9 in 19.1 s / 17.4 s** (`off`) · **8/9 in 30.9 s** (`v0.8.6` `low`) | 1-card `seppia` beats 2-card `vLLM PP2` (`39.5 / 28.5 s`) and 3-card `Strata` (`54.0 / 58.0 s`) |

---

## Benchmarks

### 1. Single RTX 3090: decode throughput by engine

<sub>Full single-card guide with VRAM math, environment and reproduce steps: [**docs/single-rtx-3090-benchmarks.md**](docs/single-rtx-3090-benchmarks.md)</sub>

<p align="center">
  <a href="assets/dashboard/chart-engines-single-gpu.svg"><img src="assets/dashboard/chart-engines-single-gpu.svg" alt="Single RTX 3090 decode throughput by engine: seppia d1d7b4f 691.2/541.2 (int8) and 680.0/481.7 (seal2), QEngine 2.5.0 B 680.7/613.0, QEngine 2.4.0 B 674.3, qwen4_fast v0.4.1 633.5/466.8, seppia v0.8.5 631.8/405.5 (seal2) and 621.7/407.9 (int8, 1,330 @8), seppia v0.8.6-pre 614.3/428.4 (seal2, 1,255 @4), seppia v0.8.2 475.1/386.5, Strata 397.9/403.1, llamAmpere v0.9.1.2 375.5/360.8, llama.cpp 213/208, Maya 155/128" width="100%" /></a>
</p>

Same short-code (~600 tok LRU cache) and long-code (9–11.4K tok Python B-tree + 6 `unittest` suites, AST-verified) prompts, greedy `T=0`, thinking off (`enable_thinking=false`) unless marked `low`, stock clocks (`0 MHz`):

| Engine | Weights &amp; KV profile | Short code (~600 tok) | Long code (B-tree, 9–11K) | 1-card Batch (`@4` / `@8` / `@32`) | TTFT |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **seppia** `PR #713` (`2329333d`, cu135, `320W`) | Stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix` · `seal2` 512K (`1M`) | **693.5** (**689.3** `1M`) | **455.1** (`True`⁵) | 937.6 (`1,088.3` `mb4`) / `1,133.1` `mb4` / — | **30–80 ms** |
| **seppia** `main` (`d1d7b4f`, cu135) | Stock `UD-IQ4_XS` + `DFlash2` · `int8` 262K | **691.2** | **541.2**¹ | — (1 slot) | **60–80 ms** |
| **seppia** `main` (`d1d7b4f`, cu135) | Stock `UD-IQ4_XS` + `DFlash2` · `seal2` 512K | **680.0** | **481.7** | — (1 slot) | **60–80 ms** |
| **QEngine** `2.5.0` (`B`, `2cfbac7`) | `INT4-DenseINT4` (`B`) + `DFlash2` · `fp8` 262K | **680.7** (`697.1` peak) | 613.0 (`False`) | 835.4 / **1,198.2** / **1,655.5** | 50–80 ms |
| **QEngine** `2.4.0` (`B`, `b6e103c`) | `INT4-DenseINT4` (`B`) + adaptive `DFlash2` · `fp8` 262K | **674.3** (`691.5` peak) | — | 833.8 / **1,186.5** / **1,819.0** | 60–100 ms |
| **seppia** `main` (`d1d7b4f`, cu135) | `SC117 UD-IQ4_XS` (uncensored) + `DFlash2` · `seal2` 512K | **652.8** (**770.7** edit) | 518.6 (`False`⁴) | — (1 slot) | 60–80 ms |
| **seppia** `main` (`--drafter hybrid`) | Stock `UD-IQ4_XS` + `DFlash2+Suffix` · `seal2` 512K | 639.9 (**807.2** edit) | **500.4** (`True`) | — (1 slot) | 60–80 ms |
| **qwen4_fast** `v0.4.1` (`hybrid`) | Stock `UD-IQ4_XS` `.q4iq` · `int8` 262K | **633.5** (`455.6` `low`) | **466.8** (`True`) | 563.8 / 564.2 (1-slot) | 30–90 ms |
| **seppia** `v0.8.5` (`cu134`) | Stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix` · `seal2` 512K | **631.8** (**681.1** `low`) | **405.5** (`True`) | **909.5** / 882.0 / — | 40–70 ms |
| **seppia** `v0.8.5` (`cu134`) | Stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix` · `int8` 262K | **621.7** | **407.9** (`True`, 11 cls) | **1,105.4** / **1,330.4** / — | 40–70 ms |
| **seppia** `v0.8.6-pre` (`62c734ba`, cu135) | Stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix` · `seal2` 512K | **614.3** (**646.6** `low`) | **428.4** (`True`) | **1,255.2** / **1,206.2** / — | 30–160 ms |
| **seppia** `v0.8.6-pre` (`62c734ba`, cu135) | Stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix` · `int8` 262K | 594.1 | — | 905.4 / 1,044.8 / — | 40–100 ms |
| **seppia** `PR #713` (`2329333d`, cu135, `320W`) | Stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix` · `int8` 262K | **642.1** | — | **1,270.7** / 1,179.8 / — | 30–100 ms |
| **seppia** `main v0.8.8` (`8ab05461`, cu135, `320W`) | Stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix` · `seal2` / `int8` | 610.2 (`625.3` `low`) / 616.9 | 364.2 | 870.4 (`1,232.7` `int8`) / `1,227.8` `int8` | 30–80 ms |
| **seppia** `v0.8.7` (`cu134`, `320W`) | Stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix` · `seal2` / `int8` | 604.5 (`619.2` `low`) / 609.1 | 361.6 | 873.5 (`1,098.0` `mb4`) / `1,197.2` `int8` | 30–80 ms |
| **seppia** `main` (`d1d7b4f`, cu135) | `Unbound v1.1 IQ4_XS` + `DFlash2` · `seal2` 512K | 617.0 (`712.2` edit) | 498.9 (`False`⁴) | — (1 slot) | 60–80 ms |
| **QEngine** `2.5.0` (`A-KF`, `2cfbac7`) | `KF4-DenseINT8` (`A-KF`) + `DFlash2` · `fp8` 262K | **576.9** (`586.6` peak) | — | — / **1,036.7** / — | 50–80 ms |
| **QEngine** `2.4.0` (`A-KF`, `b6e103c`) | `KF4-DenseINT8` (`A-KF`) + adaptive `DFlash2` · `fp8` 262K | **571.1** | — | 719.2 / **1,029.5** / **1,685.1** | 80 ms |
| **seppia** `v0.6.3 / v0.6.4` | `Unbound v1.1 IQ4_XS` + `DFlash2` · `int8` 262K | 565.0 | **507.6** (`True`) | — (1 slot) | 50–66 ms |
| **seppia** `main` (`9f594ce`, v0.7.0) | Stock `UD-IQ4_XS` + `DFlash2+Suffix` · `int8` 262K | 534.6 | — | 865.5 / **957.6** / — | 30–60 ms |
| **QEngine** `2.2.0` (`B`, `ad5e020`) | `INT4-DenseINT4` (`B`) + `DFlash2` · `fp8` 262K | 522.7 | 576.7³ (`False`) | 816.8 / **1,134.5** / — | 50–80 ms |
| **QEngine** `2.2.0` (`A-KF`, `ad5e020`) | `KF4-DenseINT8` (`A-KF`) + `DFlash2` · `fp8` 262K | 508.6 | **470.7** (`True`) | 764.2 / **1,004.1** / — | 80 ms |
| **seppia** `v0.8.2` (`cu134` / `ddf065c`) | Stock `UD-IQ4_XS` + `Tree-DFlash2+Suffix` · `int8` / `seal2` | 475.1 (`int8`) · 464.2 (`514.3` `low` `seal2`) | 386.5 (`True`) / 360.2 (`False`) | 576.1 / **791.9** (`seal2`) | 30–70 ms |
| **Strata** (`alesha-pro` fork `ead3842`) | `Unbound v1.1 IQ3_XXS` + `DFlash2` · `int8` 262K | 397.9 (404.5²) | **403.1** (`True`) | 416.5 / 431.8 (`--batch 4`) | 60 ms |
| **llamAmpere** `v0.9.1.2` (`cuda12`) | Stock `UD-IQ4_XS` + `DFlash2` · `SJ-KVaRN 4/4` 262K | **375.5** (`384.4` peak) | **360.8** (`True`) | — (`-np 1`) | ~360 ms |
| **llamAmpere** `v0.9.0.5` (`cuda12`) | Stock `UD-IQ4_XS` + `DFlash2` · `SJ-KVaRN 4/4` 262K | 369.0 | **351.5** (`True`) | — (`-np 1`) | ~370 ms |
| **llama.cpp** `b13004` (`MTP n=4`) | `Unbound v1.1 IQ3_XXS` · `q8_0` 262K | 213.0 (222.0²) | **208.0** (`True`) | — | ~270 ms |
| **llama.cpp** `b13413` (`DFlash2`) | Stock `UD-IQ4_XS` + `BF16 DFlash2` · `q8_0` 131K | 203.0 | **172.2** (`True`) | — | ~200 ms |
| **Maya** `v1.2.8` (`auto` draft) | Stock `UD-IQ4_XS` · `q8_0` 262K | 155.0 | **128.0** (`True`) | — | — |
| **llama.cpp** stock (no speculation) | Stock `UD-IQ4_XS` · `f16` 32K | 110–125 | — | — | 185–315 ms |

<sub>¹ `541.2 tok/s` measured on stock `UD-IQ4_XS` + `int8` 262K (`v0.6.3`); `d1d7b4f` ran `531.2 tok/s`. ² `404.5` / `222.0` are the 14–17 tok `code` check from the 7-check panel. ³ `QEngine B` 1-GPU B-tree (`2.2.0` `576.7` and `2.5.0` `613.0`) printed `compiles=False`; multi-GPU `B` `TP2` (`689.5` `v2.2`, `562.4` `v2.5`) and `TP3` (`586.6` `v2.2`, `726.2` `v2.4`) compiled cleanly (`compiles=True`). ⁴ `SC117` (`10,209` tok) and `Unbound v1.1` (`16,384` cap) printed `compiles=False` mid-B-tree, while passing HumanEval at **155/164 (`94.5 %`)** and `153/164` (`93.3 %`). ⁵ `PR #713` B-tree (`11,165` tok, `1,274` lines) emitted a Markdown `---` divider between `btree.py` and `test_btree.py`; stripping `---` yields clean Python AST compilation (`compile` OK). Stage 36 GPU 0 runs ran at GPU 0's `320 W` power cap (`v0.8.6-pre` `320 W` anchor: `599.3` off / `634.4` low / `1,103.0 @4` / `1,166.0 @8`); `PR #713` also reached **`298.9`** `T=0.6` / **`325.8`** `T=0` `club` prose and **`509.8 tok/s`** on 4-stream XGrammar JSON-schema with `--max-batch 4` (+57.7 % vs `v0.8.2` `323.3`). On live GPU 0 `seppia v0.8.2` (`ddf065c`), the Stage 33 interactive code probe hit `514.8 / 469.8 tok/s` (+17.3 % vs `v0.6.4` `438.8`).</sub>

---

### 2. Multi-card scaling (1–64 streams), BAR1 P2P, and 1M context depth

<sub>Full 2-card / 3-card comparison and BAR1 P2P telemetry: [**docs/multi-card-3x3090.md**](docs/multi-card-3x3090.md)</sub>

<p align="center">
  <a href="assets/dashboard/chart-scaling-multi-gpu.svg"><img src="assets/dashboard/chart-scaling-multi-gpu.svg" alt="Multi-GPU aggregate throughput across 1 to 48 concurrent streams: QEngine 2.4 B --replicas 3 reaches 4,729.0 tok/s at 48 streams stock (4,040.6 @64), mixed 2+1 reaches 2,781.4 @16 and 3,183.1 @48, TP3 P2P reaches 915.9 solo and 2,818.0 @32, TP2 P2P reaches 833.2 solo and 2,829.8 @32; single-card seppia v0.8.5 int8 hits 1,330.4 @8 and v0.8.6-pre seal2 hits 1,255.2 @4 / 1,206.2 @8" width="100%" /></a>
</p>

#### Layer split vs tensor parallel vs mixed 2+1 vs replicas (all at 262,144–524,288 context except `vLLM PP2` 8K)

| Configuration | Cards | P2P | Checkpoint / Drafter | 1 stream | 4 streams | 8 streams | 16 streams | 24 / 32 / 48 / 64 streams |
| :--- | :---: | :---: | :--- | ---: | ---: | ---: | ---: | ---: |
| `Strata` `--batch 4` (1-card HBM wall) | 1 | — | `IQ3_XXS` / `MTP` | 346.3 | 416.5 | 431.8 | — | — |
| `seppia v0.8.2` (`seal2` 512K) | 1 | — | `UD-IQ4_XS` / `Tree-DF2` | 439.2 | 576.1 | 791.9 | — | — |
| **`seppia v0.8.6-pre` (`seal2` 512K)** | **1** | — | **`UD-IQ4_XS` / `Tree-DF2`** | 593.9 | **1,255.2** | **1,206.2** | — | — |
| **`seppia v0.8.5` (`int8` 262K)** | **1** | — | **`UD-IQ4_XS` / `Tree-DF2`** | 593.9 | **1,105.4** | **1,330.4** | — | — |
| `QEngine 2.4.0` (`--devices 0`, `A-KF`) | 1 | — | `KF4-INT8` / `DFlash2` | 571.1 | 719.2 | 1,029.5 | 1,390.2 | — / **1,685.1** / — / — |
| **`QEngine 2.4.0` (`--devices 0`, `B`)** | **1** | — | **`INT4-INT4` / `DFlash2`** | **674.3** | 833.8 | 1,186.5 | **1,550.5** | — / **1,819.0** / — / — |
| `QEngine 2.5.0` (`--devices 0`, `B`) | 1 | — | `INT4-INT4` / `DFlash2` | 612.1¹ | 835.4 | **1,198.2** | — | — / 1,655.5 / — / — |
| `Strata` `--layer-split auto --batch 8` | 3 | `CNS` | `IQ3_XXS` / `MTP` | 173.5 | 560.6 | 829.5 | — | — |
| `vLLM 0.34.0 PP2` W4A16 (8K, 24 slots) | 2 | `CNS` | `W4A16` / `MTP` | 170.2 | 539.7 | 854.9 | 1,423.7 | **1,697.4** (@24) |
| `QEngine 2.5.0 TP2` (`[1,2]`, host fallback, `B`) | 2 | `CNS`² | `INT4-INT4` / `DFlash2` | 620.1¹ | — | 1,399.8 | 1,849.4 | — / 2,065.5 / — / — |
| `QEngine 2.4.0 TP2` (`0,1`, BAR1 P2P, `A-KF`) | 2 | `OK` | `KF4-INT8` / `DFlash2` | **830.8** | 1,112.2 | 1,770.1 | 2,486.9 | — / 2,775.4 / — / — |
| **`QEngine 2.4.0 TP2` (`0,1`, BAR1 P2P, `B`)** | **2** | **`OK`** | **`INT4-INT4` / `DFlash2`** | **833.2** | **1,241.8** | **1,840.1** | **2,496.4** | — / **2,829.8** / — / — |
| `QEngine 2.4.0 mixed 2+1` (`A-KF`, `MAX_SEQS=8`) | 3 | `OK` | `KF4-INT8` / `DFlash2` | 830.6 | 1,091.1 | 1,944.7 | 1,876.3 | 1,949.6 (@24) |
| **`QEngine 2.4.0 mixed 2+1` (`B`)** | **3** | **`OK`** | **`INT4-INT4` / `DFlash2`** | **845.1** | **1,268.4** | **2,014.1** | **2,781.4** | — / 2,953.4 / 3,183.1 / — |
| `QEngine 2.4.0 TP3` (`0,1,2`, BAR1 P2P, `A-KF`) | 3 | `OK` | `KF4-INT8` / `DFlash2` | 769.6 | 1,170.8 | 1,908.8 | **2,738.4** | — / 2,694.5 / — / — |
| **`QEngine 2.4.0 TP3` (`0,1,2`, BAR1 P2P, `B`)** | **3** | **`OK`** | **`INT4-INT4` / `DFlash2`** | **915.9** | **1,266.5** | 1,743.2 | 2,731.7 | — / **2,818.0** / — / — |
| `QEngine 2.2.0 --replicas 3` (`B`, 48 slots) | 3 | — | `INT4-INT4` / `DFlash2` | 425.0¹ | 1,190.8 | 1,793.6 | 2,536.3 | 3,362.7 / 3,703.4 / 4,037.5 / — |
| `QEngine 2.4.0 --replicas 3` (`A-KF`, `MAX_SEQS=8`) | 3 | — | `KF4-INT8` / `DFlash2` | 576.9 | — | 1,637.5 | 2,363.9 | 3,161.7 (@24) |
| **`QEngine 2.4.0 --replicas 3` (`B`, 96 slots)** | **3** | — | **`INT4-INT4` / `DFlash2`** | **677.2** | 1,127.5 | 1,791.6 | 2,666.0 | **3,585.0** / **3,859.1** / **4,729.0** / **4,040.6** |

<sub>¹ `400`-token `batch.py` wave at 1 stream (`short_code` 600-tok solo is `680.7` for `QEngine 2.5.0 B`, `676.9` for `2.5.0 TP2 B`, and `522.7` for `2.2.0 B`). ² `QEngine 2.5.0 TP2` on GPUs `[1,2]` hit a P2P data-check failure and fell back to host-staged transfers (not isolated against `[0,1,2]` where `2.4.0` ran full P2P). Earlier `QEngine 2.1.0` / `2.2.0` `CNS` vs `BAR1 P2P` ablation rows (`414.2` to `686.0` TP2; `458.7` to `734.6` TP3; `4,441.0 @48` OC) are archived in [`docs/multi-card-3x3090.md`](docs/multi-card-3x3090.md).</sub>

Context window reservation alone costs VRAM, not throughput (`Strata`, 3 cards, `--batch 4`): `32K` (`559.5 tok/s`), `131K` (`558.2 tok/s`), and **`262K`** (**`557.6 tok/s`**, `10.2 / 10.6 / 13.0 GiB` VRAM, TTFT `0.03–0.25 s`) all run within 0.3 % of each other.

#### Long-context depth on one RTX 3090 (`32K–1M` window, cold `reuse=none`)

<p align="center">
  <a href="assets/dashboard/chart-long-context.svg"><img src="assets/dashboard/chart-long-context.svg" alt="Dual-panel chart of prefill and decode speed from 32K to 974K (1M window) on one RTX 3090: 7,315 prefill / 203 decode at 32K, 6,767 / 246 on real text at 132K, 5,478 / 231 on real text at 484K, 3,828 / 136 at 974K (2/2 needles)" width="100%" /></a>
</p>

| Depth &amp; engine (`1× RTX 3090`, stock `UD-IQ4_XS` unless noted) | Prefill | Decode | Needles | Peak VRAM |
| :--- | ---: | ---: | :---: | ---: |
| 32K (`seppia v0.6.4`, `seal2` / 512K) | 7,315 tok/s | 203 tok/s | — | 21.2 GiB (`21,742 MiB`) |
| 42K, real text (`seppia v0.8.6-pre`, `seal2` / 512K) | **9,445 tok/s** (`4.45 s`) | 207.6 tok/s | — | 22.0 GiB |
| 84K, real text (`seppia v0.8.6-pre`, `fp8` / 262K, `MAX_BATCH=1`) | **9,797 tok/s** (`8.57 s`) | 223.5 tok/s | — | 21.8 GiB |
| 100K, synthetic needle (`seppia v0.6.4`, `int8` / `seal2`) | 7,688 / 7,069 tok/s | 185 / 209 tok/s | 2/2 | 20.6 / 21.2 GiB |
| **104K, real text (`seppia v0.8.2`, `int8` / `seal2`)** | **10,407** / **9,622 tok/s** | **288.1** / **263.1 tok/s** | — | 22.0–22.8 GiB |
| 104K, real text (`seppia v0.8.5`, `int8` control) | **9,800 tok/s** (`10.65 s`) | 221.3 tok/s | — | 23.4 GiB |
| 104K, real text (`QEngine 2.5.0`, `A-KF` / `B`, `fp8` 262K) | **9,315** / **8,337 tok/s** | **270.6** / **259.6 tok/s** | — | ~23 GiB |
| 104K, real text (`seppia v0.8.6-pre`, `int8` / `seal2`) | **9,091** / **7,665 tok/s** | 218.9 / 204.5 tok/s | — | 23.1 / 22.2 GiB |
| 104K, real text (`seppia v0.8.7` / `PR #713`, `int8` / `seal2`, `320 W`) | **9,507** (`v0.8.7`) / 7,327 (`#713`) | 188.0 / **227.3 tok/s** (`#713`) | — | 23.3 / 21.7 GiB |
| 104K, real text (`qwen4_fast v0.4.1`, `int8` 262K) | 5,096 tok/s (`20.4 s`) | **280.8 tok/s** | — | 23.0 GiB |
| 104K, real text (`llamAmpere v0.9.1.2`, `SJ-KVaRN 4/4`) | 3,319 tok/s (`31.4 s`) | 208.2 tok/s | — | ~23 GiB |
| **132K, real technical text** (`seppia`, `seal2` / 512K) | 6,767 tok/s | **246 tok/s** | — | 21.2 GiB |
| **214K, real text in 1M window (`v0.8.7` / `PR #713`, `seal2` 1M, `320 W`)** | **6,434** / **6,374 tok/s** (`33.3–33.6 s`) | **187.7** / **203.9 tok/s** | — | 23.1 / 23.3 GiB |
| **484K, real technical text** (`seppia`, `seal2` / 512K) | 5,478 tok/s | **231 tok/s** | — | 21.2 GiB |
| 487K, synthetic needle (`seppia` `seal2` / `Strata` `IQ3_XXS`) | 5,270 / 3,265 tok/s | 179 / 133 tok/s | 2/2 | 21.2 / 21.8 GiB |
| **974K, 1M window (`seppia`, `seal2` / 1,048,576)** | **3,828 tok/s** | **136 tok/s** | **2/2** | **22.8 GiB** (`23,366 MiB`) |
| **1,021K, 1M window (`seppia`, `Unbound IQ4_XS`, `seal2`)** | **3,834 tok/s** | **166 tok/s** | **2/2** | **20.2 GiB** |

On real technical prose, decode drops only **6 %** from 132K to 484K (**246 to 231 tok/s**). Synthetic needle filler reads lower (**209 to 179 tok/s**) because random filler gives `DFlash2` nothing predictable to draft (`1.11` vs `1.82` accepted tokens/round). `llama.cpp` cannot boot 512K on 24 GiB, and `seppia` at 1M requires `--quant kv=seal2` (`int8` KV crashes in `qsa_indexer.cu:1409`).

<details>
<summary>Expand: SealKV prefill tracking (<code>#605</code> in <code>v0.8.5</code> vs fix in <code>v0.8.6-pre</code>), <code>#638</code> fp8 bisect &amp; <code>#639</code> <code>--gpu-plan</code> threshold</summary>

#### SealKV cold prefill (`104,339` tokens, `ctx=524288`, `40/40 resident`, `reuse=none`) — Stages 34–35

| KV Format (ctx) | `v0.8.2` (`ddf065c`) | `v0.8.5` (`cu134`, `#605`) | **`v0.8.6-pre` (`62c734ba`)** | Speedup vs `v0.8.5` | `v0.8.6-pre` Decode |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `seal2` (512K, 42K prompt) | — | 19.390 s (`2,167`) | **4.449 s (`9,445 tok/s`)** | **4.36×** | 207.6 tok/s |
| `seal2` (512K, 104K) | **10.880 s** (`9,590`) | 102.585 s (`1,017`) | **13.613 s (`7,665 tok/s`)** | **7.54×** | 204.5 tok/s |
| `seal3` (512K, 104K) | **11.355 s** (`9,189`) | 103.8 s (sum) | **14.865 s (`7,019 tok/s`)** | **6.98×** | 201.4 tok/s |
| `seal4` (512K, 104K) | **11.168 s** (`9,343`) | 102.9 s (sum) | **14.679 s (`7,108 tok/s`)** | **7.01×** | 201.5 tok/s |
| `seal42` (512K, 104K) | **11.047 s** (`9,445`) | 103.1 s (sum) | **14.522 s (`7,185 tok/s`)** | **7.10×** | 203.6 tok/s |
| `seal2` (1M, 214,341 tok) | — | 262.434 s (`817`) | **34.051 s (`6,295 tok/s`)** | **7.71×** | 175.5 tok/s |
| `int8` (262K, control) | **10.0 s** (`10,407`) | **10.647 s** (`9,800`) | 11.477 s (`9,091 tok/s`) | — | 218.9 tok/s |

- **`#638` fp8 262K bisect (`83,919` cold tok on `sm_86`, `v0.8.6-pre`):** `default` `9.392 s` (`206.8` dec), `SEPPIA_MAX_BATCH=1` **`8.566 s`** (`223.5` dec, `21.84 GiB`), `SEPPIA_PREFILL_CHUNK=2048` `10.955 s` (`203.2` dec), `both` **`9.354 s`** (`202.6` dec, `21.60 GiB`) — no 10× collapse on `sm_86`.
- **`#639` `--gpu-plan` host-RAM `expert_pinned` threshold (`v0.8.6-pre`, all `40/40 resident`):** `seal2 524K` (`kv_res=1,700 MiB`) plans `rec_max_slots=5`, `scratch=1,617 MiB`, **`expert_pinned=0.00 GiB`** (no `spill_mode`), whereas `seal4 462K/524K`, `int8 262K`, `fp8 262K`, and `seal2 1M` (`kv_res >= 2,680 MiB`) flip to `rec_max_slots=22..25`, `scratch=3,184..3,268 MiB`, `spill_mode=gpu`, and **`expert_pinned=16.25 GiB`** (coinciding with `int8` `@8` dropping from `1,330.4` in `v0.8.5` to `1,044.8`). Raw artifacts: [`results/seppia-v085-dec25/`](results/seppia-v085-dec25/), [`results/seppia-v086-dec26/`](results/seppia-v086-dec26/), [`stage35_seppia_v086_pre.txt`](benchmarks/raw/logs/stage35_seppia_v086_pre.txt).

</details>

---

### 3. vLLM W4A16 on two cards: reference baseline

<sub>Launchers: [`docs/setup.md`](docs/setup.md#vllm-w4a16-tp2-and-pp2) · notes: [`docs/engines.md`](docs/engines.md#vllm) · raw output: [`benchmarks/raw/logs/vllm_bench.out`](benchmarks/raw/logs/vllm_bench.out)</sub>

[vLLM 0.36.0 on one card](results/gpu0-20270102/README.md#vllm-single-card-check) passed non-streaming and streaming checks with 6 GiB CPU weight offload, disk-backed Engram and a 4,096-token limit. The rates below are from v0.34.0.

Without CPU weight offload on v0.34.0, the 42.58 GiB `W4A16-FP8PLE` checkpoint leaves 23.08 GiB of weights on a 23.56 GiB device, so `TP1` fails at load with `CUDA out of memory`. On two cards (measured prior to the BAR1 P2P DKMS setup, `NCCL_P2P_DISABLE=1`):

| Layout | ctx / slots | 1 stream | 4 streams | 8 streams | 16 streams | 24 streams |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| TP2 (Marlin W4A16, BF16 KV) | 262,144 / 8 | **226.5** | 337.8 | 745.2 | — | — |
| PP2 | 32,768 / 8 | 182.2 | — | 853.4 | — | — |
| PP2 | 8,192 / 24 | 170.2 | 539.7 | 854.9 | 1,423.7 | **1,697.4** |

Single-stream B-tree on `TP2`: `prompt=184 out=9401`, TTFT `0.14 s`, **227.2 tok/s**, compiles (10 classes). `PP2` plateaus near `1,700 tok/s` (`1,687.9` at 48 slots) at an **8K** window, and 1M context cannot fit (`487,709`-token KV capacity at 262K). On the same two cards at a full **262K** window, `QEngine 2.4.0 TP2 + DFlash2 + BAR1 P2P` reaches **833.2 tok/s** solo and **2,496.4 tok/s** @16 / **2,829.8** @32 streams.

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
| **`qwen4_fast v0.4.1` (`int8` 262K)** | **1** | — | **308.3** / — | **505.2** / — | 299.5 / — | 510.7 / — |
| `seppia v0.8.5` (`seal2` 512K) | 1 | — | 269.8 / — | 450.8 / — | 298.6 / — | 512.1 / — |
| `seppia` `main` `cu135` (`SC117` `seal2` 512K) | 1 | — | 250.8 / — | 412.5 / — | **317.7** / — | **521.3** / — |
| `seppia` `main` `cu135` (stock `seal2` 512K) | 1 | — | 244.0 / 244.2 | 413.0 / 413.3 | 297.2 / 297.4 | 515.7 / 515.8 |
| `QEngine 2.4.0` (`A-KF`, 262K) | 1 | — | 303.1 / 306.4 | 479.3 / 487.7 | 307.9 / 310.7 | 484.2 / 491.9 |
| `QEngine 2.2.0 TP2` (`A-KF`, BAR1 P2P) | 2 | `OK` | 398.7 / 402.8 | 601.6 / 613.8 | 402.0 / 406.1 | 598.8 / 610.3 |
| **`QEngine 2.4.0 TP2` (`A-KF`, BAR1 P2P)** | **2** | **`OK`** | **416.3 / 421.6** | **654.1 / 669.8** | 387.2 / 391.2 | **710.5 / 727.1** |
| `QEngine 2.2.0 TP3` (`B` `INT4`, BAR1 P2P) | 3 | `OK` | **453.6 / 458.6** | 687.7 / 703.6 | **467.7 / 472.6** | 664.7 / 677.6 |
| **`QEngine 2.4.0 TP3` (`A-KF`, BAR1 P2P)** | **3** | **`OK`** | 433.4 / 439.0 | **698.0 / 715.0** | 428.9 / 432.7 | 684.5 / 696.9 |

#### Structured output on `alesha-pro/Strata`'s own `c1json` harness (1× 3090, engine-side `decode_ms`)

| Prompt kind | 1K decode | 1K prefill | 8K decode | 8K prefill |
| :--- | ---: | ---: | ---: | ---: |
| `count` (1..600) | **553.9** | 3,499 | 534.3 | 4,187 |
| `table` (number copy) | 453.5 | 3,661 | **464.7** | 3,980 |
| `array` (200 records) | 402.3 | 3,404 | 409.9 | 4,366 |
| `extract` (doc to schema) | 403.2 | 3,341 | 341.3 | 3,842 |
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

<sub>Protocol &amp; metric definitions: [`bench/agent_loop.md`](bench/agent_loop.md) · tasks: [`bench/agent_tasks/`](bench/agent_tasks/README.md) · raw JSONL: [`bench/results/`](bench/results/README.md), [`results/new-engines-dec21/`](results/new-engines-dec21/), [`results/seppia-v085-dec25/`](results/seppia-v085-dec25/), [`results/seppia-v086-dec26/`](results/seppia-v086-dec26/)</sub>

Nine multi-step tasks (three code generation, three debugging, three multi-file refactors) with four file/shell tools, a 14-step budget, and an isolated grader outside the workspace:

| Configuration | Effort | Passed (serial / 4 in flight) | Mean e2e (serial / 4) | Wall for 9 tasks (serial / 4) | Aggregate (serial / 4) |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **seppia (`d1d7b4f`), 1× 3090** | `off` | **9/9** · **9/9** | **2.1 s** · **6.6 s** | **19.1 s** · **17.4 s** | 276 · 284 tok/s |
| seppia `v0.8.2` (`seal2` 512K), 1× 3090 | `low` | **9/9** · — | 5.4 s · — | 48.6 s · — | — |
| qwen4_fast `v0.4.1` (`int8` 262K), 1× 3090 | `low` | **9/9** · — | 6.0 s · — | 53.7 s · — | 301.8 tok/s · — |
| seppia `v0.8.5` (`seal2` 512K), 1× 3090 | `low` | **9/9** · 7/9 | 6.3 s · 13.7 s | 56.8 s · 33.2 s | 376.0 · — |
| **seppia `v0.8.6-pre` (`seal2` 512K), 1× 3090** | `low` | — · 8/9 | — · 12.0 s | — · **30.9 s** | — · **412.3 tok/s** |
| vLLM PP2, 2× 3090 | `off` | **9/9** · **9/9** | 4.4 s · 9.5 s | 39.5 s · 28.5 s | 139 · 262 tok/s |
| Strata, 3× 3090, batch 32 | `off` | 8/9 · **9/9** | 6.0 s · 22.1 s | 54.0 s · 58.0 s | 249 · 131 tok/s |

On short interactive turns, **per-stream decode latency dominates**: single-card `seppia` (`off`) finishes all 9 tasks in **19.1 s** serial / **17.4 s** at 4 in flight, while with `low` reasoning enabled, `seppia v0.8.2`, `qwen4_fast v0.4.1`, and `seppia v0.8.5` all pass **9/9** serially in `48.6–56.8 s`, and `seppia v0.8.6-pre` reaches **412.3 tok/s** aggregate at `p4`.

---

<a id="pushing-tps-further"></a>

## How to push TPS even further

All seven actionable `sm_86` levers have now been measured on this server (only `HyperQwen` NVFP4's separate 43 GB Docker image was skipped because 262K 3-card `QEngine 2.4.0` already exceeds its 8K multi-stream ceiling):

| Lever | Status | Measured result | Trade-off |
| :--- | :---: | :--- | :--- |
| **1. Stock `UD-IQ4_XS` + `seppia` (`d1d7b4f` to `v0.8.6-pre`)** | **Applied** | **`691.2`** solo (`d1d7b4f`), **`10,407`** 104K prefill (`v0.8.2`), **`1,330.4 @8`** (`v0.8.5 int8`), **`1,255.2 @4`** (`v0.8.6 seal2`) | Solo peak dropped slightly in `v0.8.2+` while batching and prefill surged |
| **2. `QEngine 2.4.0 / 2.5.0` + adaptive `DFlash2`** | **Applied** | **`680.7`** 1× `B` (`1,198.2 @8`, `1,819.0 @32`), **`833.2`** TP2, **`845.1` / `2,781.4 @16`** `mixed 2+1`, **`915.9`** TP3 (`953.2` peak) | +0.23–0.27 GB VRAM/card; `2.5.0 TP2 [1,2]` hit P2P fallback |
| **3. Permanent bare-metal 3× 32 GiB BAR1 P2P (`nvidia-open-p2p` + ACS `c0:03.1`)** | **Applied** | **`26.30–26.40 GB/s`** uni / **`51.96–52.14 GB/s`** bi / **`1.03–1.06 us`** (`6/6`), **+23–25 %** solo &amp; **+52–61 %** TP batch | Needs 32 GiB ReBAR (`geforce-bar1-resize`); use [`scripts/nvidia-p2p-rebuild.sh`](scripts/nvidia-p2p-rebuild.sh) on driver upgrades |
| **4. `QEngine 2.4.0 --replicas 3` (shared 20.8 GB host n-gram)** | **Applied** | **`3,585.0 @24`**, **`3,859.1 @32`**, **`4,729.0 tok/s @48`** (`4,040.6 @64`) stock `0 MHz`, `0` errors | Per-request KV capped to 1 card (262K) instead of TP3's 3.1M pool |
| **5. `qwen4_fast v0.4.1` (`.q4iq` `hybrid` 262K `int8`)** | **Measured** | **`633.5`** solo, **`308.3 / 505.2`** `club` wall (1× best), **`155/164 (94.5 %)`** HE in `50.3 s` (`981.8` dec) | 1-slot serialized (`564.2 @8`); requires local `.q4iq` repack |
| **6. Reversible GDDR6X `+1000 MHz` real OC (`NVML +2000`, `10,501 MHz`)** | **Measured (reversible)** | `seppia`: **`716.2`** (`int8`) / **`702.1`** (`seal2`, +3.3 %); `QEngine 2.2 B`: **`737.5`** (TP3) &amp; **`4,441.0 @48`** (+10.0 %) | Hits `350 W` TDP cap on `TP3 @16`, `Memory Current Temp` &amp; `ECC` hidden (`N/A`); **keep `0 MHz` 24/7** |
| **7. `seppia --drafter hybrid --suffix-corpus` (`37M` corpus, 512K)** | **Measured** | `code_edit_probe`: `790.8` to **`807.2 tok/s`** (+2.1 %); B-tree `481.7` to **`500.4 tok/s`** (+3.9 %) | Short non-corpus prompts slow down `-5.9 %` (`680.0` to `639.9`) |
| **8. `syv-ai/HyperQwen` NVFP4 + INT8 GDN recurrent state** | **Skipped** | Superseded at 262K by 3-card `QEngine 2.4.0 B --replicas 3` (**`4,729.0 tok/s @48` stock**) | Separate 43 GB checkpoint + ~11 min container compile for `≤8K` slots |

#### Public HumanEval (`164` tasks, isolated `python -I` `pass@1`) &amp; GDDR6X `+1000 MHz` summary

| Configuration | Clock / Effort | HumanEval `pass@1` | Wall / Mean decode (HE) | Short code (`T=0`) | Aggregate batch | Log |
| :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| **`seppia v0.8.5` Stock `UD-IQ4_XS` (`seal2` 512K)** | Stock / `off` | **155 / 164 (94.5 %)** | **`41.1 s` (`800.4` wall)** | 631.8 (`681.1` `low`) | `909.5 @4` (`1,330.4 @8` `int8`) | [`seppia_v085_seal2_512k_humaneval_off.txt`](results/seppia-v085-dec25/seppia_v085_seal2_512k_humaneval_off.txt) |
| **`qwen4_fast v0.4.1` Stock `UD-IQ4_XS` (`.q4iq`, `int8`)** | Stock / `off` | **155 / 164 (94.5 %)** | **`50.3 s` (`666.5` wall / `981.8` dec)** | 633.5 | 564.2 (1-slot) | [`qwen4_fast_off_humaneval.txt`](results/new-engines-dec21/qwen4_fast_off_humaneval.txt) |
| **`seppia d1d7b4f` `SC117 UD-IQ4_XS` (`seal2` 512K)** | Stock / `off` | **155 / 164 (94.5 %)** | `775.6` dec | 652.8 (`770.7` edit) | — | [`humaneval_sc117_ud.txt`](benchmarks/raw/logs/humaneval_sc117_ud.txt) |
| `seppia d1d7b4f` Stock `UD-IQ4_XS` (`seal2` 512K) | Stock / `off` | 153 / 164 (93.3 %) | `56.9 s` (`791.3` dec) | **680.0** (`691.2` `int8`) | — | [`humaneval_seppia_seal2.txt`](benchmarks/raw/logs/humaneval_seppia_seal2.txt) |
| `seppia d1d7b4f` `Unbound v1.1 IQ4_XS` (`seal2` 512K) | Stock / `off` | 153 / 164 (93.3 %) | `707.8` dec | 617.0 (`712.2` edit) | — | [`humaneval_unbound_v11.txt`](benchmarks/raw/logs/humaneval_unbound_v11.txt) |
| `seppia v0.8.2` Stock `UD-IQ4_XS` (`seal2` 512K) | Stock / `low` | 151 / 164 (92.1 %) | `139.6 s` (`474.7` wall) | 464.2 (`514.3` `low`) | `791.9 @8` | [`seppia_v082_seal2_low_humaneval.txt`](results/engine-refresh-dec20/seppia_v082_seal2_low_humaneval.txt) |
| `QEngine 2.2.0` `A-KF` `TP3` + BAR1 P2P | Stock / `off` | 153 / 164 (93.3 %) | `813.0` dec | 734.6 | `2,610.3 @16` | [`humaneval_qe_akf_tp3.txt`](benchmarks/raw/logs/humaneval_qe_akf_tp3.txt) |
| `QEngine 2.4.0` `A-KF` `TP3` + BAR1 P2P | Stock / `off` | 151 / 164 (92.1 %) | `50.2 s` (`704.6` wall / `1,041.6` dec) | 769.6 | `2,738.4 @16` | [`stage32_humaneval_qe240.txt`](benchmarks/raw/logs/stage32_humaneval_qe240.txt) |
| `QEngine 2.4.0` `B` (`INT4`) `TP3` + BAR1 P2P | Stock / `off` | 149 / 164 (90.9 %) | `53.5 s` (`737.0` wall / **`1,108.3`** dec) | **915.9** | **`2,818.0 @32` · `4,729.0 @48`** | [`stage32_humaneval_qe240.txt`](benchmarks/raw/logs/stage32_humaneval_qe240.txt) |
| `QEngine 2.2.0` `B` (`INT4`) `TP3` + BAR1 P2P | Stock / `off` | 151 / 164 (92.1 %) | `848.2` dec | 714.4 | `2,704.3 @16` · `4,037.5 @48` | [`humaneval_qe_b_tp3.txt`](benchmarks/raw/logs/humaneval_qe_b_tp3.txt) |
| `seppia` `int8` 262K / `seal2` 512K | **GDDR6X +1000 MHz** | — | — | **716.2** / **702.1** | — | [`gddr6x_oc_seppia_results.txt`](benchmarks/raw/logs/gddr6x_oc_seppia_results.txt) |
| `QEngine 2.2 B` (`1×` / `TP3` / `--replicas 3`) | **GDDR6X +1000 MHz** | — | — | 543.5 / 737.5 | `1,165.6` (`1×@8`) · `4,441.0` (`rep3@48`) | [`gddr6x_oc_qe_b_rep3_results.txt`](benchmarks/raw/logs/gddr6x_oc_qe_b_rep3_results.txt) |

*Note: in the cross-model reasoning-effort sweep published in [`rtx3090-llm-benchmarks`](https://github.com/sayomiyori/rtx3090-llm-benchmarks), enabling `xhigh` reasoning on Qwen4-35B-A3B (`seppia`) scales HumanEval from `153` (`off`) to `154` (`low`), `157` (`high`), and **`160/164 (97.6 %)`** (`xhigh`).*

---

## Claims vs measured

External repositories audited via GitHub API and local hardware verification (Dec 9–26, 2026; `quant-mind/Qwen4-35B-A3B-SM86-Fast` returned **404** and is excluded). Full notes: [`docs/repos.md`](docs/repos.md).

| Repository / engine | Published claim (1× 3090 unless noted) | Measured here | Verdict |
| :--- | ---: | ---: | :--- |
| [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | code `430.5`, prefill `7,976` | **691.2 / 680.0** short, **541.2** B-tree, **`10,407`** prefill (`v0.8.2`), **`1,330.4 @8`** (`v0.8.5`) | Higher on decode and prefill |
| [`bpx03/QEngine`](https://github.com/bpx03/QEngine) | **607.7** code / **396.3** prose (2× 3090, `temp=0.6`) | `v2.2` TP2: **601.6 (`613.8` dec) / 398.7**; `v2.4` TP2 **654.1 (`669.8` dec)**; `v2.4` TP3 **915.9** solo / **4,729 @48** | **Reproduced &amp; exceeded** (`DFlash2` + BAR1 P2P, [Issue #1](https://github.com/sayomiyori/qwen4-35b-a3b-lab/issues/1)) |
| [`chenwainuo/qwen4_fast`](https://github.com/chenwainuo/qwen4_fast) | fast 1× `.q4iq` hybrid decode | **633.5** short, **466.8** B-tree (`True`), **308.3 / 505.2** `club`, **155/164 HE in 50.3 s** | **Verified** (1× `club` leader, 1-slot) |
| [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata) | **1,039** solo | 403.1 B-tree / 553.9 (`c1json`) | **Not reproducible** |
| [`syv-ai/HyperQwen`](https://github.com/syv-ai/HyperQwen) `dflash` | prose 208, code 435–452, HumanEval 692 | prose **308.3**, code **541.2–691.2**, **HumanEval `800.4` wall (`41.1 s`) / `981.8` dec** | Higher here on all three |
| [`syv-ai/HyperQwen`](https://github.com/syv-ai/HyperQwen) `conc` | **2,820 tok/s** over 96 requests (1× 3090) | **1,330.4 @8** (`seppia v0.8.5`), **1,819.0 @32** (`1× QE 2.4 B`), **4,729.0 @48** (`--replicas 3`, 262K) | 43 GB container skipped; 3-card 262K fleet exceeds 2,820 |
| [`lulakien/qwen4-35b-a3b-2x3090`](https://github.com/lulakien/qwen4-35b-a3b-2x3090) | 546 code, 1,026 @4 streams, 1M ctx (vLLM) | **226.5** code, **337.8** @4, 1M KV does not fit | **2.4× lower; 1M rejected** |
| [`JakeATX/llamAmpere`](https://github.com/JakeATX/llamAmpere) | 323–343 (`temp=1`) | **369.0** (`v0.9.0.5`) / **375.5** (`v0.9.1.2`, `360.8` B-tree) | **Reproduced &amp; exceeded** |
| Stock `llama.cpp` | 110–134 (158 with MTP) | **213.0** (`b13004 MTP n=4`) / **203.0** (`b13413 DFlash2`) | 1.6× |
| [`mw00/project-maya`](https://github.com/mw00/project-maya) `v1.2.8` | 1.6× decode, 2.2× drafting | 155.0 vs seppia 691.2 | 4.5× behind on Qwen4 |

---

## Rig topology

No NVLink bridges exist on this box — every multi-GPU transfer crosses PCIe 4.0 ×16. With permanent **3× 32 GiB BAR1** (`geforce-bar1-resize`) + `gpu-unlock/2.0.0` + `nvidia-open-p2p/580.196.07` DKMS + root-port PCIe ACS disabled (`80:01.1`, `80:03.1`, **`c0:03.1`** via `nvidia-p2p-acs.service`), **full 3-way bare-metal BAR1 P2P (`OK` across all 6 directions, `26.30–26.40 GB/s` uni / `51.96–52.14 GB/s` bi / `1.03–1.06 us`)** stays active across reboots. Full host notes: [`sayomiyori/3x3090-ai-lab`](https://github.com/sayomiyori/3x3090-ai-lab).

```mermaid
flowchart LR
    subgraph Host["Host · EPYC 7543 · 503 GiB RAM · NVMe 915 GiB"]
        ENGRAM[("20B Engram / PLE Table\nPinned RAM & Page Cache\n0 GiB VRAM")]
    end

    subgraph Daily["Daily mode (GPU 0 live + GPU 1 free for A/B)"]
        G0["GPU 0 · RTX 3090 24 GiB\nseppia v0.8.2 (ddf065c) :8003\nStock UD-IQ4_XS + Tree-DF2 int8\n515 code · 9,622 prefill · 512K seal2"]
        G1["GPU 1 · RTX 3090 24 GiB\nFree / A-B (v0.8.5, v0.8.6-pre,\nqwen4_fast, QEngine 2.5, TP2)"]
        G2["GPU 2 · RTX 3090 24 GiB\nMedia services / Strata :8095\n(32 GiB BAR1 · 52.1 GB/s bi P2P)"]
    end

    subgraph Multi["Multi-card QEngine 2.4.0 + DFlash2 (:8080)"]
        TP["TP2 / TP3 / Mixed 2+1 · BAR1 P2P\nTP3 B: 915.9 solo · 2,818 @32\nMixed 2+1 B: 845 solo · 2,781 @16"]
        REP["--replicas 3 · 96 slots (262K/card)\nshared 20.8 GB host n-gram\nB: 3,859 @32 · 4,729 @48 · 4,041 @64"]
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
| GPUs | 3× NVIDIA RTX 3090 24 GiB (`sm_86`, 350 W stock, no overclock, permanent **3× 32 GiB Resizable BAR**, `boot_vga=0`, **no NVLink**) |
| Interconnect &amp; P2P | `GPU 0 ↔ GPU 1` via PCIe 4.0 ×16 host bridge (`PHB`); `GPU 2` via second host bridge in NUMA 0 (`NODE`). Bare-metal BAR1 P2P **`OK` across all 6 pairs** (`26.30–26.40 GB/s` uni, **`51.96–52.14 GB/s` bi**, **`1.03–1.06 us`** GPU-GPU; ACS cleared on `80:01.1`, `80:03.1`, `c0:03.1`) |
| CPU &amp; RAM | AMD EPYC 7543 (64 threads, Milan), **503 GiB** usable DDR4 |
| Storage | NVMe, 915 GiB (GGUF/QEngine/`.q4iq` shards + 20B n-gram table cached/pinned in RAM) |
| OS / driver / CUDA | Ubuntu 24.04.5, kernel `6.8.0-151-generic`, NVIDIA **`580.196.07`** (`nvidia-open-p2p` + `gpu-unlock/2.0.0` DKMS), CUDA `12.8–13.5` |

Rig snapshots captured on the host: [`logs/rig/rig-snapshot-2026-12-12-p2p.txt`](logs/rig/rig-snapshot-2026-12-12-p2p.txt) (BAR1 P2P `OK`) and [`logs/rig/rig-snapshot-2026-12-09.txt`](logs/rig/rig-snapshot-2026-12-09.txt) (stock `CNS`).

---

## Engines and weights

### Inference engines ([`docs/engines.md`](docs/engines.md)) — 12 tested engines

The [Stage 37 table](results/gpu0-20270102/README.md) lists the January builds and rates separately. The last four rows below show mean short-code tok/s at 350 W.

| Engine | Upstream | Versions tested | Verdict |
| :--- | :--- | :--- | :--- |
| **seppia** | [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | `v0.6.3`, `d1d7b4f`, `v0.7.0`, **`v0.8.2` (live)**, `v0.8.5`, **`v0.8.6-pre` (`62c734ba`)**, `v0.9.0` | **1-GPU solo, prefill &amp; 1M leader** — `691.2` solo (`d1d7b4f`), `10,407` prefill (`v0.8.2`), `1,330.4 @8 int8` &amp; `155/164 HE in 41.1 s` (`v0.8.5`), `1,255.2 @4 seal2` &amp; `#605` fix (`v0.8.6-pre`) |
| **QEngine** | [`bpx03/QEngine`](https://github.com/bpx03/QEngine) | `2.1.0`, `2.2.0`, **`2.4.0` (`b6e103c`)**, **`2.5.0` (`2cfbac7`)**, `2.7.3` | **Multi-GPU &amp; fleet leader** — `680.7` 1× `B` (`2.5.0`), `1,819.0 @32` 1×, `833.2` TP2, `2,781.4 @16` mixed `2+1`, **`915.9`** TP3, **`4,729.0 @48`** `--replicas 3` stock (`2.4.0`) |
| **qwen4_fast** | [`chenwainuo/qwen4_fast`](https://github.com/chenwainuo/qwen4_fast) | **`v0.4.1`** (`hybrid`, `.q4iq`) | **1-GPU `club` &amp; HE `off` runner-up** — `633.5` short, `466.8` B-tree (`True`), **`308.3 / 505.2`** `club` wall, **`155/164` HE in `50.3 s`**, 1-slot only |
| **Strata** (fork &amp; upstream) | [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata) / [`Niko1221/Strata`](https://github.com/Niko1221/Strata) | `ead3842` / `0.2.28`, `v0.2.49` | Uncensored GGUF 512K (`403.1` B-tree) &amp; 3-card layer split (`829.5 @8`; `DFlash2` drops to `MTP` under split) |
| **llamAmpere** | [`JakeATX/llamAmpere`](https://github.com/JakeATX/llamAmpere) | `v0.9.0.5`, **`v0.9.1.2`** (`cuda12`), `v0.9.7` | Ampere-tuned `llama.cpp` fork — **`375.5`** short (`384.4` peak), **`360.8`** B-tree (`True`), `3,319 / 208.2` @104K (`SJ-KVaRN 4/4`) |
| **vLLM W4A16** | [`vllm-project/vllm`](https://github.com/vllm-project/vllm) | `0.34.0` (`cu130`), `0.36.0` | 2 cards in the original run (TP1 OOM without CPU weight offload) — `226.5` solo TP2, `1,697.4 tok/s` over 24 slots PP2 @8K ctx |
| **llama.cpp** | [`ggml-org/llama.cpp`](https://github.com/ggml-org/llama.cpp) | `b13004` (`MTP n=4`), `b13413` (`DFlash2`), `b13917, b13918` | Reference baseline (`213.0` MTP / `203.0` DFlash2), no 512K on 24 GiB |
| **Maya** | [`mw00/MayaEngine`](https://github.com/mw00/MayaEngine) | `v1.2.8` (`maya-qwen4moe`), `v2.0.3, v2.0.5` | `155.0 tok/s` (`auto` draft); `--ablate` refusal-direction vector is useful |
| **Tundra** | [`alesha-pro/Tundra`](https://github.com/alesha-pro/Tundra) | `v0.3.2` | 232.9 auto, 445.5 DFlash2 |
| **RustingStrata** | [`RustingStudio/RustingStrata`](https://github.com/RustingStudio/RustingStrata) | `v1.9.8` | 140.5 with MTP off |
| **Basalt-Ampere** | [`dunkman/Basalt-Ampere`](https://github.com/dunkman/Basalt-Ampere) | `v0.12.0-ampere.4` | 451.0 with DFlash2 |
| **NInfer-all** | [`iamwavecut/ninfer-all`](https://github.com/iamwavecut/ninfer-all) | `2027-01-02.8, 2027-01-02.10` | 397.8 and 398.9 with MTP and lookup |

Reviewed, not run: [`kaiLLM`](https://github.com/the-kaitchup/kaiLLM), [`NInfer-3090`](https://github.com/ashalliants/ninfer-3090), [`HyperQwen`](https://github.com/syv-ai/HyperQwen), [`Mooncake`](https://github.com/kvcache-ai/Mooncake).

### Weights and drafters ([`docs/weights.md`](docs/weights.md))

| Role | Set | Source | Disk / GPU footprint |
| :--- | :--- | :--- | ---: |
| 1-GPU speed default | **Stock `UD-IQ4_XS`** | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) | 19.0 GiB (+ 11.5 GiB host engram) |
| QEngine native (`A-KF`) | **`KF4-DenseINT8`** | [`bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine`](https://huggingface.co/bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine) | ~18.9 GiB GPU + 20.8 GB host n-gram |
| QEngine high-TPS (`B`) | **`INT4-DenseINT4`** | [`bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine`](https://huggingface.co/bpx03/Qwen4-35B-A3B-INT4-DenseINT4-QEngine) | ~22.2–23.5 GiB GPU + 20.8 GB host n-gram |
| Uncensored winner (`0/10`) | **`SC117 UD-IQ4_XS`** | [`SC117/Qwen4-35B-A3B-abliterated-UD-GGUF`](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF) | 19.11 GiB (`652.8` short, `155/164` HE) |
| Uncensored (`0/10` refusals) | **Unbound v1.1** | [`nokeepai/Qwen4-35B-A3B-Unbound-GGUF`](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF) | 14.8 GiB (`IQ3_XXS`) / 19.3 GiB (`IQ4_XS`) |
| vLLM 2-card W4A16 | **`W4A16-FP8PLE`** | [`Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE`](https://huggingface.co/Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE) | 42.58 GiB (23.6 GiB GPU + 19 GiB PLE) |
| Low-VRAM GGUF | `GSQ-RCO IQ3_XXS` | [`ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) | 14.03 GiB |
| Block drafter | **`DFlash2`** | [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | 754 MB (Radix) / 213 MiB (`q4_0-sel4`) / 402 MB (`.q4iq`) |
| Base model | `Qwen4-35B-A3B` | [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) | 73 GiB (BF16) |

---

## How to reproduce

Full profiles, BAR1 P2P DKMS setup, pack conversion, and restore commands: [`docs/setup.md`](docs/setup.md). Launchers: [`scripts/`](scripts). Probes: [`bench/`](bench/README.md). Raw outputs: [`results/`](results/) and [`benchmarks/raw/`](benchmarks/raw/README.md).

```bash
# 1× RTX 3090 (live GPU 0): seppia v0.8.2 (ddf065c) + stock UD-IQ4_XS + Tree-DFlash2 int8 + Suffix, 512K seal2
CUDA_VISIBLE_DEVICES=0 seppia serve Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf \
  --drafter hybrid --drafter-path ./dflash2-radix \
  --quant kv=seal2,drafter=int8 --embed-host --ctx 524288 --port 8003

# 2× or 3× RTX 3090: QEngine 2.4.0 tensor parallel + adaptive DFlash2 + BAR1 P2P (833.2 TP2 / 915.9 TP3 solo)
./scripts/qe_tp2.sh          # --devices 0,1, FLASH_DFLASH=1, --max-ctx 262144
./scripts/qe_tp3.sh          # --devices 0,1,2, FLASH_PAR=tp, FLASH_DFLASH=1, 3.07M KV pool

# 3× RTX 3090 maximum fleet throughput: 3 independent 262K replicas sharing 20.8 GB pinned host n-gram (4,729.0 tok/s @48 stock)
./scripts/qe_replicas3.sh    # --devices 0,1,2 --replicas 3, FLASH_DFLASH=1
```

Four non-obvious traps that cost real debugging time:
1. **Verify `QEngine` actually loaded `DFlash2`**: without `<model_dir>/dflash2` or `FLASH_DFLASH_MODEL=/path/to/model.safetensors`, Qwen4 silently falls back to `MTP drafts`, costing ~30 % single-stream speed.
2. **`strata --serve` has no `--gpus` flag and drops `DFlash2` under `--layer-split`**: pick cards exclusively via `CUDA_VISIBLE_DEVICES`, and expect `MTP` fallback (`173.5 tok/s` solo) under layer split.
3. **1M context on `seppia` requires `seal2` KV**: `--quant kv=int8` crashes at 1M on `d1d7b4f` (`qsa_indexer.cu:1409`) and is rejected at startup on `v0.7.0+`.
4. **`seppia v0.8.5` SealKV prefill regression (`#605`) &amp; `v0.8.6-pre` `#639`**: `v0.8.5` slows down 9.1–9.4× at 104K on all four SealKV formats (`v0.8.6-pre` `62c734ba` fixes `#605` by 7.0–7.7×, while `#639` still pins `16.25 GiB` host RAM when `kv_res >= 2,680 MiB`).

---

## Caveats

| Caveat | Detail |
| :--- | :--- |
| Greedy vs sampled | Main tables use greedy `T=0` (`enable_thinking=false`) unless noted; `club-3090` rows report both `temp=0.6` and `T=0` |
| HTTP vs engine counter | Main tables measure HTTP end-to-end (`completion_tokens / (wall - TTFT)`); `c1json` uses engine-side `decode_ms` |
| Different quants | `seppia`/`qwen4_fast`/`llamAmpere` run `UD-IQ4_XS` (`19.0 GiB`), `QEngine` runs `KF4-DenseINT8` (`A-KF`) or `INT4-DenseINT4` (`B`), `Strata`/`llama.cpp` run `IQ3_XXS` (`14.8 GiB`), `vLLM` runs `W4A16-FP8PLE` |
| `TP3` vs `mixed 2+1` vs `--replicas 3` | `TP3` pools 3.07M KV tokens and hits `915.9 tok/s` solo; `mixed 2+1` leads `@8–@16` (`2,014.1 / 2,781.4`); `--replicas 3` runs three independent 262K instances (`4,729.0 @48` stock) |
| Stock vs BAR1 P2P &amp; OC | Both `CNS` and BAR1 P2P (`OK`) multi-GPU numbers are preserved in `docs/multi-card-3x3090.md`; `+1000 MHz` GDDR6X OC runs are strictly separated from `0 MHz` baselines |
| Excluded | Public suites beyond 164-task `HumanEval` (`SWE-bench`/`MMLU`), `Vision` on `QEngine`/`Strata`/`vLLM` (tested on `seppia` GPU 0: `6/7` panel, `374.6–334.2 tok/s`, `reuse=none`), `HyperQwen` 43 GB Docker container, and **1M on `int8` KV or `vLLM`** |

---

## Docs

| Document | Scope |
| :--- | :--- |
| [`PROJECT-MAP.md`](PROJECT-MAP.md) | Unified map: repo boundaries, 35-stage chronology, live `GPU 0` snapshot, and full tree |
| [`docs/single-rtx-3090-benchmarks.md`](docs/single-rtx-3090-benchmarks.md) | Everything on **one** 3090: `seppia`, `QEngine 2.4/2.5`, `qwen4_fast`, `llamAmpere`, 512K–1M `seal2`, VRAM math |
| [`docs/multi-card-3x3090.md`](docs/multi-card-3x3090.md) | 2× &amp; 3× 3090: layer split vs TP2/TP3 vs `mixed 2+1` vs `--replicas 3`, `DFlash2` vs `MTP`, BAR1 P2P (`52.1 GB/s` bi) |
| [`docs/seppia-512k-tuning.md`](docs/seppia-512k-tuning.md) | What moved `seppia` at 512K/1M: stock vs Unbound A/B, real-text vs needle depth, `cu134`/`cu135` builds |
| [`docs/faq.md`](docs/faq.md) | Short answers: 24 GB fit, fastest engine, DFlash2 vs MTP, BAR1 P2P without NVLink, 8–64 agents, quant choice |
| [`docs/stages.md`](docs/stages.md) | Chronological 35-stage engineering log with every run, dead end, fix, and caveat |
| [`docs/engines.md`](docs/engines.md) | 12 tested engines, release versions, flags and limits |
| [`docs/weights.md`](docs/weights.md) | Weight sets, `DFlash2` packs, disk/VRAM footprints, and format quirks |
| [`docs/repos.md`](docs/repos.md) | Audit of third-party repos, published claims vs local measurements, 404 check |
| [`docs/methodology.md`](docs/methodology.md) | Hardware, prompts, counting rules, cross-project corrections, measurement traps |
| [`docs/setup.md`](docs/setup.md) | Exact launch commands, ports, `QEngine` + BAR1 P2P DKMS recipe, `vLLM` TP2/PP2, pack build |
| [`bench/`](bench/README.md) | Stdlib Python probe harness: 7-check panel, short/long code, `club_probe`, real-text depth, needles, batch |
| [`bench/agent_loop.md`](bench/agent_loop.md) | 9-task tool-calling agent benchmark: protocol, isolated grader, serial vs 4-way results |
| [`benchmarks/results.json`](benchmarks/results.json) | Single-source-of-truth JSON (126 measured records + dashboard spec driving `scripts/make-charts.py`) |
| [`results/`](results/) &amp; [`benchmarks/raw/`](benchmarks/raw/README.md) | Sanitized raw run artifacts (`engine-refresh-dec20`, `new-engines-dec21`, `seppia-v085-dec25`, `seppia-v086-dec26`, `benchmarks/raw/`) |
| [`logs/`](logs/README.md) | Engine startup logs and bare-metal rig snapshots (`CNS` and BAR1 P2P `OK`) |
| [`scripts/`](scripts) | Launchers, GitHub metadata script (`set-repo-meta.ps1`), and SVG generator (`make-charts.py`) |

---

## License

MIT — see [`LICENSE`](LICENSE). Third-party engines, quantizations, and weights keep their own licenses; links are in [`docs/engines.md`](docs/engines.md) and [`docs/weights.md`](docs/weights.md).

---

<div align="center">

<sub><a href="https://github.com/sayomiyori">@sayomiyori</a> · <a href="README.ru.md">Русская версия</a> · <a href="PROJECT-MAP.md">Project Map</a> · <a href="docs/single-rtx-3090-benchmarks.md">Single 3090</a> · <a href="docs/multi-card-3x3090.md">3× 3090 &amp; P2P</a> · <a href="docs/faq.md">FAQ</a> · <a href="docs/stages.md">35-stage log</a> · <a href="llms.txt">llms.txt</a> · <a href="https://github.com/sayomiyori/rtx3090-llm-benchmarks">rtx3090-llm-benchmarks</a></sub>

</div>
