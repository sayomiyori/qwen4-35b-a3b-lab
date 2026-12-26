# Three RTX 3090s: layer split vs tensor parallel vs replicas (and BAR1 P2P)

Measured 10–22 December 2026 on the same box as everything else: 3× RTX 3090 24 GiB (`sm_86`, 350 W stock, **3× 32 GiB Resizable BAR**, **no NVLink**), AMD EPYC 7543, 503 GiB RAM, Ubuntu 24.04.5 (`6.8.0-151-generic`), NVIDIA driver `580.196.07`.

This page settles three multi-card questions on PCIe-only Ampere hardware:

1. **Layer split vs tensor parallel vs mixed `2+1` vs 3-way replicas** across the exact same three PCIe Gen4 ×16 cards.
2. **MTP vs `DFlash2` vs adaptive `DFlash2` (`0..7`)** on `QEngine` (`2.2.0` / `2.4.0` / `2.5.0`): Qwen4-35B-A3B uses its own dedicated DFlash2 kernel path in `src/flash/flash_dfl.cuh` (loaded via `<model_dir>/dflash2` or `FLASH_DFLASH_MODEL=/path/to/model.safetensors`, logging `[flash] DFlash2 drafter: 0.27 GB per card`).
3. **Stock no-P2P (`CNS`, host-staged collectives) vs native bare-metal PCIe BAR1 P2P (`OK`, `26.30–26.40 GB/s` uni / `51.96–52.14 GB/s` bi, `1.03–1.06 us` latency)** via permanent DKMS `gpu-unlock/2.0.0` + `nvidia-open-p2p/580.196.07` + `geforce-bar1-resize` on GPU 1 + PCIe root-port ACS off (`80:01.1`, `80:03.1`, `c0:03.1`).

Single-card GGUF numbers (`seppia` `680.0–691.2 tok/s`, 512K–1M `seal2`) live in [`single-rtx-3090-benchmarks.md`](single-rtx-3090-benchmarks.md).

---

## Headline comparison (all at 262,144 context unless noted)

| Configuration | Cards | P2P | Checkpoint / Drafter | 1 stream (short) | B-tree (9–11K) | 4 streams | 8 streams | 16 streams | 24 / 32 / 48 streams |
| :--- | :---: | :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Strata` `--layer-split auto --batch 8` | 3 | `CNS` | `IQ3_XXS` / `MTP`¹ | 173.5 | — | 560.6 | 829.5 | — | — |
| `vLLM` 0.34.0 `PP2` W4A16 (8K ctx, 24 slots) | 2 | `CNS` | `W4A16` / `MTP` | 170.2 | 227.2² | 539.7 | 854.9 | 1,423.7 | **1,697.4** (@24) |
| `QEngine` 2.2.0 (`--devices 0`, `A-KF`) | 1 | — | `KF4-INT8` / `DFlash2` | 508.6 | 470.7 | 764.2 | 1,004.1 | — | — |
| **`QEngine` 2.2.0 (`--devices 0`, `B`)** | **1** | — | **`INT4-INT4` / `DFlash2`** | **522.7** | 576.7⁵ (fail) | **816.8** | **1,134.5** | — | — |
| `QEngine` 2.1.0 `TP2` (`0,1`, `A-KF`) | 2 | `CNS` | `KF4-INT8` / `MTP`³ | 414.2 | 380.5 | — | 1,222.0 | 1,549.0 | — |
| `QEngine` 2.2.0 `TP2` (`0,1`, host `D3`, `A-KF`) | 2 | `CNS` | `KF4-INT8` / `DFlash2` | 557.6 | 504.4 | 846.1 | 1,206.8 | 1,514.6 | — |
| **`QEngine` 2.2.0 `TP2` (`0,1`, BAR1 P2P, `A-KF`)** | **2** | **`OK`** | **`KF4-INT8` / `DFlash2`** | **686.0** | 591.6 | 1,022.2 | **1,629.0** | **2,308.1** | — |
| **`QEngine` 2.2.0 `TP2` (`0,1`, BAR1 P2P, `B`)** | **2** | **`OK`** | **`INT4-INT4` / `DFlash2`** | **666.5** | **689.5** | **1,024.2** | 1,496.4 | 2,084.0 | — |
| `QEngine` 2.1.0 `TP3` (`0,1,2`, `A-KF`) | 3 | `CNS` | `KF4-INT8` / `MTP`³ | 458.7 | 400.0 | 935.1 | 1,313.5 | 1,611.0 | — |
| `QEngine` 2.2.0 `TP3` (`0,1,2`, `A-KF`) | 3 | `CNS` | `KF4-INT8` / `DFlash2` | 588.8 | 497.3 | 847.9 | 1,301.4 | 1,626.3 | — |
| **`QEngine` 2.2.0 `TP3` (`0,1,2`, BAR1 P2P, `A-KF`)** | **3** | **`OK`** | **`KF4-INT8` / `DFlash2`** | **734.6** | 571.8 | 1,063.8 | 1,889.7 | 2,610.3 | — |
| **`QEngine` 2.2.0 `TP3` (`0,1,2`, BAR1 P2P, `B`)** | **3** | **`OK`** | **`INT4-INT4` / `DFlash2`** | **714.4** | **586.6** | **1,144.7** | **1,933.5** | **2,704.3** | — |
| `QEngine` 2.2.0 `--replicas 3` (`A-KF`, 48 slots) | 3 | — | `KF4-INT8` / `DFlash2` | 439.4⁴ | — | 1,053.2 | 1,666.9 | 2,320.8 | 3,026.8 (@24) · 3,425.6 (@32) |
| `QEngine` 2.2.0 `--replicas 3` (`B`, 48 slots) | 3 | — | `INT4-INT4` / `DFlash2` | 425.0⁴ | — | 1,190.8 | 1,793.6 | 2,536.3 | 3,362.7 (@24) · 3,703.4 (@32) · 4,037.5 (@48) |
| `QEngine` 2.4.0 (`--devices 0`, `A-KF`) | 1 | — | `KF4-INT8` / `DFlash2` adapt | 571.1 | — | 719.2 | 1,029.5 | 1,390.2 | **1,685.1** (@32) |
| **`QEngine` 2.4.0 (`--devices 0`, `B`)** | **1** | — | **`INT4-INT4` / `DFlash2` adapt** | **674.3** | — | **833.8** | **1,186.5** | **1,550.5** | **1,819.0** (@32) |
| `QEngine` 2.4.0 `TP2` (`0,1`, BAR1 P2P, `A-KF`) | 2 | `OK` | `KF4-INT8` / `DFlash2` adapt | **830.8** | — | 1,112.2 | 1,770.1 | 2,486.9 | 2,775.4 (@32) |
| **`QEngine` 2.4.0 `TP2` (`0,1`, BAR1 P2P, `B`)** | **2** | **`OK`** | **`INT4-INT4` / `DFlash2` adapt** | **833.2** | **758.1** | **1,241.8** | **1,840.1** | **2,496.4** | **2,829.8** (@32) |
| `QEngine` 2.4.0 `mixed 2+1` (`0,1,2`, `B`) | 3 | `OK` | `INT4-INT4` / `DFlash2` adapt | **845.1** | — | **1,268.4** | **2,014.1** | **2,781.4** | 2,953.4 (@32) · 3,183.1 (@48) |
| `QEngine` 2.4.0 `mixed 2+1` (`0,1,2`, `A-KF`, `MAX_SEQS=8`) | 3 | `OK` | `KF4-INT8` / `DFlash2` adapt | **830.6** | — | 1,091.1 | **1,944.7** | 1,876.3 | 1,949.6 (@24) |
| `QEngine` 2.4.0 `TP3` (`0,1,2`, BAR1 P2P, `A-KF`) | 3 | `OK` | `KF4-INT8` / `DFlash2` adapt | 769.6 | — | 1,170.8 | **1,908.8** | **2,738.4** | 2,694.5 (@32) · **151/164 HE** (`1,041.6`) |
| **`QEngine` 2.4.0 `TP3` (`0,1,2`, BAR1 P2P, `B`)** | **3** | **`OK`** | **`INT4-INT4` / `DFlash2` adapt** | **915.9** | **726.2** (`True`) | **1,266.5** | 1,743.2 | **2,731.7** | **2,818.0** (@32) · **149/164 HE** (`1,108.3`) |
| `QEngine` 2.4.0 `--replicas 3` (`A-KF`, `MAX_SEQS=8`) | 3 | — | `KF4-INT8` / `DFlash2` adapt | 576.9 | — | — | 1,637.5 | 2,363.9 | 3,161.7 (@24) |
| **`QEngine` 2.4.0 `--replicas 3` (`B`, 96 slots)** | **3** | — | **`INT4-INT4` / `DFlash2` adapt** | **677.2** | — | 1,127.5 | 1,791.6 | 2,666.0 | **3,585.0** (@24) · **3,859.1** (@32) · **4,729.0** (@48) · **4,040.6** (@64) |
| `QEngine` 2.5.0 (`--devices 1`, `A-KF`) | 1 | — | `KF4-INT8` / `DFlash2` adapt | **576.9** (586.6 peak) | — | — | **1,036.7** | — | — |
| **`QEngine` 2.5.0 (`--devices 1`, `B`)** | **1** | — | **`INT4-INT4` / `DFlash2` adapt** | **680.7** (697.1 peak) | 613.0 (`False`) | **835.4** | **1,198.2** | — | **1,655.5** (@32) |
| `QEngine` 2.5.0 `TP2` (`1,2`, host fallback⁶, `B`) | 2 | host | `INT4-INT4` / `DFlash2` adapt | 676.9 (709.2 peak) | 562.4 (`True`) | — | 1,399.8 | 1,849.4 | 2,065.5 (@32) |

<sub>¹ `Strata` silently falls back from `DFlash2` to `MTP` under `--layer-split`. ² `vLLM` B-tree (`227.2 tok/s`) was measured on `TP2` at 262K ctx. ³ Dec 10 `QEngine` runs omitted `FLASH_DFLASH_MODEL`, falling back to `MTP` drafts ([Issue #1](https://github.com/sayomiyori/qwen4-35b-a3b-lab/issues/1)). ⁴ `400`-token batch probe single-stream wave; 1-card 600-token short-code probe is `508.6` (`A-KF`) / `522.7 tok/s` (`B`). ⁵ On 1-GPU `B` only, B-tree printed `compiles=False`; `TP2 B` (`689.5`) and `TP3 B` (`586.6` in `2.2.0`, `726.2` in `2.4.0`) compiled cleanly (`compiles=True`). ⁶ Dec 20 `QEngine 2.5.0 TP2` ran on GPUs `1,2` before Stage 33 fixed `geforce-bar1-resize` on GPU 1 and ACS `c0:03.1`, so collectives fell back to host-staged transfers (`results/engine-refresh-dec20/`).</sub>

### Checkpoint `A-KF` (`KF4-DenseINT8`) vs Checkpoint `B` (`INT4-DenseINT4`) + Public HumanEval + GDDR6X OC

- **Quality vs throughput (`HumanEval` 164 tasks, isolated `python -I`):** `A-KF TP3 BAR1 P2P` passes **`153 / 164` (`93.3 %`)** at `813.0 tok/s` mean decode (`67.3 ms` TTFT) — matching `seppia` `seal2` `512K` (`153 / 164 = 93.3 %`, `791.3 tok/s`) — while `Checkpoint B TP3 BAR1 P2P` passes **`151 / 164` (`92.1 %`)** at `848.2 tok/s` mean decode (`-1.2 pp`, `-2` tasks).
- **Reversible GDDR6X `+1000 MHz` OC (`NVML +2000` → `10,501 MHz`, reset to `0 MHz` on exit):**
  - `Checkpoint B` `1× 3090`: short `522.7 →` **`543.5 tok/s`** (+4.0 %), `batch@4` `816.8 →` **`841.9`**, `batch@8` `1,134.5 →` **`1,165.6 tok/s`** (`75 °C`, `348.7 W`).
  - `Checkpoint B` `TP3 BAR1 P2P`: short `714.4 →` **`737.5 tok/s`** (`740.3` warm peak, +3.2 %), B-tree `586.6 →` **`599.2 tok/s`**, `batch@4` `1,144.7 →` **`1,230.0 tok/s`**, `club` `temp=0.6` code `687.7 →` **`692.6 wall / 707.1 dec`** (`batch@16` hits `348.8 W` TDP limit at `2,637.9` vs `2,704.3`).
  - `Checkpoint B` `--replicas 3`: `batch@12` `2,422.6 →` **`2,532.5`**, `batch@24` `3,362.7 →` **`3,452.6`**, `batch@32` **`3,710.0`**, `batch@48` `4,037.5 →` **`4,441.0 tok/s`** (+10.0 %, `67–74 °C`, `349.4 W`, 0 errors).

---

## Isolating the two levers: `DFlash2` vs `BAR1 P2P`

Enabling `RadixArk/Qwen4-35B-A3B-Dflash2` and enabling bare-metal PCIe BAR1 P2P move completely different parts of the stack, and their gains stack multiplicatively:

1. **Enabling `DFlash2` without P2P (`CNS`)** raises single-stream decode by **+28 % to +35 %** (`TP2`: `414.2 → 557.6`, B-tree `380.5 → 504.4`; `TP3`: `458.7 → 588.8`, B-tree `400.0 → 497.3`), while 8–16 stream batch stays flat (`~1,207–1,626 tok/s`) because host-staged PCIe collectives (`~13.2 GB/s`) bottleneck multi-stream step time.
2. **Enabling native BAR1 P2P (`OK`, `26.31–26.37 GB/s` unidirectional across both `PHB` `0↔1` and `NODE` `0/1↔2`)** cuts QEngine's measured decode collective time from `7.03 → 5.82 ms/step` on TP2 and `8.24 → 6.86 ms/step` on TP3 (`P2P SM stores` beat host memory in 4/4 calibration rounds). Single-stream jumps another **+23 % to +25 %** (**`686.0 tok/s` on TP2, `734.6 tok/s` on TP3**) and **16-stream TP aggregate jumps +52 % to +61 %** (**`2,308.1 tok/s` on TP2, `2,610.3 tok/s` on TP3**)!
3. **Switching 3 cards from `TP3` to `--replicas 3`** (when requests fit inside 262K per card instead of needing TP3's shared 3.07M-token KV pool) eliminates inter-GPU collectives altogether while sharing a single 20.8 GB pinned host n-gram table across all three processes, scaling cleanly to **`3,026.8 tok/s` @24 and `3,425.6 tok/s` @32 streams** (`~111 tok/s` per agent, TTFT `0.10–0.55 s`, 0 errors) — **2.02×** the previous box record (`1,697.4` on vLLM PP2 8K), at full 262K context.

Note why **TP2 beats TP3 on the 10.9K B-tree** (`591.6` vs `571.8 tok/s`) while **TP3 beats TP2 on short code and batch** (`734.6` vs `686.0`; `2,610.3` vs `2,308.1` @16): GPUs `0` and `1` sit under the same PCIe host bridge (`PHB`), whereas GPU `2` crosses AMD Milan's intra-socket `NODE` fabric (`co-run load tax 1.56` vs `1.37` on `PHB`), and `TP2` runs QEngine's `D3` hybrid context-parallel worker (`pp_prefill`).

---

## Cross-check on the canonical `club-3090` prompt set (Issue #1 verification)

To compare directly against `@bpx03`'s published `QEngine` numbers (`607.7 tok/s` code, `396.3 tok/s` narrative on 2× RTX 3090 at `temp=0.6`) and the `club-3090` leaderboard, we ran `bench/club_probe.py` (3 warmups + 5 measured runs, 800-word narrative essay + quicksort implementation) across every layout:

| Engine &amp; layout | Cards | P2P | Narrative (`temp=0.6` wall / dec) | Code (`temp=0.6` wall / dec) | Narrative (`T=0` wall / dec) | Code (`T=0` wall / dec) |
| :--- | :---: | :---: | ---: | ---: | ---: | ---: |
| `seppia` `main` (`d1d7b4f`), `seal2` 512K | 1 | — | 244.0 / 244.2 | 413.0 / 413.3 | 297.2 / 297.4 | 515.7 / 515.8 |
| `QEngine` 2.2.0 + `DFlash2`, 262K | 1 | — | 293.5 / 296.1 | 436.5 / 443.2 | 294.4 / 296.7 | 452.7 / 459.7 |
| `QEngine` 2.1.0 (`MTP` only), 262K | 3 | `CNS` | 372.7 / — | 433.6 / — | 378.7 / — | 427.5 / — |
| `QEngine` 2.2.0 `TP2` + `DFlash2` | 2 | `CNS` | 332.0 / 335.6 | 472.7 / 483.0 | 337.7 / 341.4 | 488.2 / 497.9 |
| **`QEngine` 2.2.0 `TP2` + `DFlash2` (`A-KF`)** | **2** | **`OK`** | **398.7 / 402.8** | **601.6 / 613.8** | **402.0 / 406.1** | **598.8 / 610.3** |
| `QEngine` 2.2.0 `TP2` + `DFlash2` (`B` `INT4`) | 2 | `OK` | 433.2 / 438.4 | 639.9 / 654.0 | 443.3 / 448.5 | 657.2 / 671.6 |
| `QEngine` 2.2.0 `TP3` + `DFlash2` (`A-KF`) | 3 | `CNS` | 362.5 / 366.2 | 522.1 / 531.6 | 363.7 / 367.3 | 505.4 / 514.1 |
| **`QEngine` 2.2.0 `TP3` + `DFlash2` (`A-KF`)** | **3** | **`OK`** | **422.2 / 426.1** | **625.7 / 636.9** | **431.0 / 435.0** | **626.0 / 636.7** |
| `QEngine` 2.2.0 `TP3` + `DFlash2` (`B` `INT4`) | 3 | `OK` | **453.6 / 458.6** | **687.7 / 703.6** | **467.7 / 472.6** | **664.7 / 677.6** |
| `QEngine` 2.2.0 `TP3` + `B` (+1000 MHz OC) | 3 | `OK` | 472.9 / 478.0 | 692.6 / 707.1 | 480.9 / 486.0 | 679.8 / 692.8 |
| `QEngine` 2.4.0 (`--devices 0`, `A-KF`) | 1 | — | 303.1 / 306.4 | 479.3 / 487.7 | 307.9 / 310.7 | 484.2 / 491.9 |
| `QEngine` 2.4.0 `TP2` (`A-KF`, BAR1 P2P) | 2 | `OK` | 416.3 / 421.6 | 654.1 / 669.8 | 387.2 / 391.2 | 710.5 / 727.1 |
| **`QEngine` 2.4.0 `TP3` (`A-KF`, BAR1 P2P)** | **3** | **`OK`** | **433.4 / 439.0** | **698.0 / 715.0** | **428.9 / 432.7** | **684.5 / 696.9** |

**Verdict on `@bpx03`'s published `396.3 / 607.7` TP2 claim:** **100 % reproduced** once `DFlash2` and BAR1 P2P are active (`398.7` wall / `402.8` decode on narrative, `601.6` wall / `613.8` decode on code — within 1 % of upstream on wall clock and slightly higher on pure decode; TP3 pushes further to `422.2 / 625.7` wall and `426.1 / 636.9` decode). Our earlier `414.2 / 458.7` figures were caused entirely by missing `<model_dir>/dflash2` (`MTP` fallback) plus stock `CNS` non-P2P driver modules.

---

## Bare-metal PCIe BAR1 P2P telemetry (`3× RTX 3090`, no NVLink)

Measured with `owner_verify --peer` (hardware peer kernel write + read + guard check across 16 MiB buffers, `delta=0`, `guard_errors=0` on all 6 pairs) and CUDA `p2pBandwidthLatencyTest` after Stage 33 enabled `32 GiB` BAR1 on GPU 1 (`geforce-bar1-resize`) and fixed root-port ACS `0000:c0:03.1` ([`stage33_seppia_v082_rebar_p2p.txt`](../benchmarks/raw/logs/stage33_seppia_v082_rebar_p2p.txt)):

| Pair | PCIe topology | `nvidia-smi topo -p2p r/w` | `owner_verify` | Unidirectional | Bidirectional | Latency |
| :--- | :---: | :---: | :---: | ---: | ---: | ---: |
| `GPU 0 <-> GPU 1` | `PHB` (same host bridge) | `OK / OK` | `PASS / PASS` | **26.30–26.40 GB/s** | **51.96–52.14 GB/s** | **1.03–1.06 us** |
| `GPU 0 <-> GPU 2` | `NODE` (intra-socket Milan) | `OK / OK` | `PASS / PASS` | **26.30–26.40 GB/s** | **51.96–52.14 GB/s** | **1.03–1.06 us** |
| `GPU 1 <-> GPU 2` | `NODE` (intra-socket Milan) | `OK / OK` | `PASS / PASS` | **26.30–26.40 GB/s** | **51.96–52.14 GB/s** | **1.03–1.06 us** |

*(Without P2P, the same pairs measure `11.26–11.77 GB/s` uni, `14.92–16.55 GB/s` bi, and `11.44–16.02 us` latency.)*

Permanent host stack (survives reboots and kernel updates):
- BIOS Resizable BAR (`32 GiB` BAR1 on all three RTX 3090s, with GPU 1 unlocked persistently via `Cinderella-Man/geforce-bar1-resize --layout off --driver-option off --enable --yes`) + BMC ASPEED owning `boot_vga=1` (`boot_vga=0` on all three 3090s).
- `gpu-unlock/2.0.0` DKMS (`gpu_unlock.targets=all iommu=pt` in `/etc/default/grub`, `softdep nvidia pre: gpu_unlock`).
- `nvidia-open-p2p/580.196.07` DKMS (`NVIDIA/open-gpu-kernel-modules` + `aikitoria` `580-p2p` static-BAR1 patch, signed for Secure Boot / MOK and installed for `6.8.0-151-generic` and `6.8.0-155-generic`).
- `nvidia-p2p-acs.service` clearing PCIe root-port ACS (`setpci -s <rp> ECAP_ACS+0x6.w=0000` on `80:01.1`, `80:03.1`, **`c0:03.1`**) and enabling `nvidia-smi -pm 1` at boot.

---

## Reproduce

```bash
# TP2 on GPUs 0,1 (QEngine 2.4.0 B: 833.2 short / 758.1 B-tree / 2,829.8 @32; 2.2.0 A-KF: 686.0 / 2,308.1 @16)
bash scripts/qe_tp2.sh

# TP3 on GPUs 0,1,2 (QEngine 2.4.0 B: 915.9 short / 726.2 B-tree True / 2,818.0 @32; 2.2.0 A-KF: 734.6 / 2,610.3 @16)
bash scripts/qe_tp3.sh
bash scripts/qe_tp3_run.sh

# 3-card replicas sharing 20.8 GB pinned host n-gram table (QEngine 2.4.0 B: 4,729.0 @48 stock / 4,040.6 @64)
bash scripts/qe_replicas3.sh

# Canonical club-3090 cross-check (temp=0.6 + greedy T=0)
python3 bench/club_probe.py http://127.0.0.1:8080 qwen4-35b-a3b-qengine

# Restore daily services: seppia v0.8.2 (ddf065c) seal2/512K on GPU0 (:8003), Strata 512K on GPU2 (:8095)
bash scripts/restore-standard.sh
```

- **3-card replicas sharing 20.8 GB host n-gram table (`--replicas 3`):** pass `QE_MODEL=.../Qwen4-35B-A3B-INT4-DenseINT4-QEngine` to [`scripts/qe_replicas3.sh`](../scripts/qe_replicas3.sh) for **`3,859.1 @32` / `4,729.0 tok/s @48`** stock on `QEngine 2.4.0` (`4,037.5 @48` stock / `4,441.0` OC on `2.2.0`).
- **Maintenance across driver updates (`99-nvidia-p2p-blacklist`):** use [`scripts/nvidia-p2p-rebuild.sh`](../scripts/nvidia-p2p-rebuild.sh) (`--check`, or `--driver <ver> --reload`) to rebuild `nvidia-open-p2p` for future driver major versions so BAR1 P2P never falls back to `CNS`.

Raw artifacts:
- BAR1 P2P & topology: [`logs/rig/rig-snapshot-2026-12-12-p2p.txt`](../logs/rig/rig-snapshot-2026-12-12-p2p.txt), [`p2p_owner_verify.txt`](../benchmarks/raw/logs/p2p_owner_verify.txt), [`p2p_bandwidth.txt`](../benchmarks/raw/logs/p2p_bandwidth.txt), [`stage33_seppia_v082_rebar_p2p.txt`](../benchmarks/raw/logs/stage33_seppia_v082_rebar_p2p.txt)
- QEngine 2.4.0 & 2.5.0: [`stage32_qe240_1gpu_b.txt`](../benchmarks/raw/logs/stage32_qe240_1gpu_b.txt), [`stage32_qe240_tp2.txt`](../benchmarks/raw/logs/stage32_qe240_tp2.txt), [`stage32_qe240_mixed.txt`](../benchmarks/raw/logs/stage32_qe240_mixed.txt), [`stage32_qe240_3gpu.txt`](../benchmarks/raw/logs/stage32_qe240_3gpu.txt), [`stage32_qe240_akf_3gpu.txt`](../benchmarks/raw/logs/stage32_qe240_akf_3gpu.txt), [`stage32_humaneval_qe240.txt`](../benchmarks/raw/logs/stage32_humaneval_qe240.txt), [`results/engine-refresh-dec20/`](../results/engine-refresh-dec20/)
- QEngine + DFlash2 (`A-KF`, P2P): [`qe_tp2_p2p_dflash2_results.txt`](../benchmarks/raw/logs/qe_tp2_p2p_dflash2_results.txt), [`qe_tp2_p2p_boot_lines.txt`](../benchmarks/raw/logs/qe_tp2_p2p_boot_lines.txt), [`club_probe_qe_tp2_p2p_dflash2.txt`](../benchmarks/raw/logs/club_probe_qe_tp2_p2p_dflash2.txt), [`qe_tp3_p2p_dflash2_results.txt`](../benchmarks/raw/logs/qe_tp3_p2p_dflash2_results.txt), [`qe_tp3_p2p_boot_lines.txt`](../benchmarks/raw/logs/qe_tp3_p2p_boot_lines.txt), [`club_probe_qe_tp3_p2p_dflash2.txt`](../benchmarks/raw/logs/club_probe_qe_tp3_p2p_dflash2.txt), [`humaneval_qe_akf_tp3.txt`](../benchmarks/raw/logs/humaneval_qe_akf_tp3.txt)
- QEngine + DFlash2 (`B INT4`, stock & OC): [`qe_b_1gpu_dflash2_results.txt`](../benchmarks/raw/logs/qe_b_1gpu_dflash2_results.txt), [`qe_b_tp2_p2p_results.txt`](../benchmarks/raw/logs/qe_b_tp2_p2p_results.txt), [`qe_b_tp3_p2p_results.txt`](../benchmarks/raw/logs/qe_b_tp3_p2p_results.txt), [`qe_b_rep3_results.txt`](../benchmarks/raw/logs/qe_b_rep3_results.txt), [`humaneval_qe_b_tp3.txt`](../benchmarks/raw/logs/humaneval_qe_b_tp3.txt), [`gddr6x_oc_qe_b_tp3_results.txt`](../benchmarks/raw/logs/gddr6x_oc_qe_b_tp3_results.txt), [`gddr6x_oc_qe_b_rep3_results.txt`](../benchmarks/raw/logs/gddr6x_oc_qe_b_rep3_results.txt)
- QEngine + DFlash2 (1-card, no-P2P, replicas): [`qe_1gpu_dflash2_results.txt`](../benchmarks/raw/logs/qe_1gpu_dflash2_results.txt), [`qe_tp2_dflash2_results.txt`](../benchmarks/raw/logs/qe_tp2_dflash2_results.txt), [`qe_tp3_dflash2_results.txt`](../benchmarks/raw/logs/qe_tp3_dflash2_results.txt), [`qe_rep3_dflash2_results.txt`](../benchmarks/raw/logs/qe_rep3_dflash2_results.txt)
- Earlier Dec 10 MTP-only baseline: [`qe_tp3.txt`](../benchmarks/raw/logs/qe_tp3.txt), [`qe_tp3_startup.log`](../benchmarks/raw/logs/qe_tp3_startup.log)
