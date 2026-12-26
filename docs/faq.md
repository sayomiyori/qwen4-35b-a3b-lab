# FAQ

Short answers, each pointing at the measurement behind it. Everything below was measured on the rig described in [`methodology.md`](methodology.md) — 3× RTX 3090 (72 GiB, `sm_86`, no NVLink) + AMD EPYC 7543 + 503 GiB RAM. Numbers marked *single card* ran on one 3090 only.

---

### How fast is Qwen4-35B-A3B on RTX 3090?

- **On a single RTX 3090**: **691.2 tok/s** peak short-code decode (`int8` 262K) and **680.0 tok/s** short / **481.7 tok/s** 11.4K B-tree (`seal2` 512K; **807.2 tok/s** edit on `--drafter hybrid`) on `seppia` `main` (`d1d7b4f`, CUDA 13.5, stock `UD-IQ4_XS` + `DFlash2`); **680.7 tok/s** (`697.1` peak) on `QEngine 2.5.0 B`; **633.5 tok/s** on `qwen4_fast v0.4.1`; **652.8 tok/s** on uncensored `SC117 UD-IQ4_XS`; **297.2–298.6 tok/s** on an 800-word greedy essay (`269.8` on `seppia v0.8.5` @`temp=0.6`); **10,407 tok/s** prefill at `104K` (`seppia v0.8.2 int8`; `7,665` on `v0.8.6-pre seal2` after `#605` fix); **246 / 231 tok/s** on real technical text at 132K / 484K depth; **136 tok/s** at 974K depth inside a **1M** `seal2` window; and single-card batching up to **1,330.4 tok/s @8** (`seppia v0.8.5 int8` 262K), **1,255.2 tok/s @4** (`seppia v0.8.6-pre seal2` 512K), and **1,819.0 tok/s @32** (`QEngine 2.4.0 B`, `1,198.2 @8` / `1,655.5 @32` on `2.5.0 B`).
- **On 2× / 3× RTX 3090 (PCIe 4.0 ×16 BAR1 P2P, no NVLink)**: **833.2 tok/s** short / **758.1** B-tree / **2,829.8 @32** on `QEngine 2.4.0 TP2 B` (`830.8` `A-KF`), **845.1** solo / **2,014.1 @8** / **2,781.4 @16** on `--replicas mixed (2+1)`, **915.9 tok/s** short (`953.2` peak) / **726.2** B-tree (`True`) / **2,818.0 @32** on `QEngine 2.4.0 TP3 B` (`2,738.4 @16` `A-KF`), and **4,729.0 tok/s @48** stock (**4,040.6 @64**, **3,859.1 @32**) on `QEngine 2.4.0 --replicas 3` (`4,037.5 @48` stock / `4,441.0` OC on `2.2.0`).

Full conditions: [single RTX 3090 benchmarks](single-rtx-3090-benchmarks.md), [3-card multi-GPU benchmarks](multi-card-3x3090.md), raw log [`stages.md`](stages.md).

### Can Qwen4-35B-A3B run on a single 24 GB GPU?

Yes. 4-bit `IQ4_XS` weights are **19.3 GiB** on device, and the 20B-parameter n-gram (engram) table stays on NVMe/RAM with `--embed-host`, so it costs 0 GiB of VRAM. Measured footprint: **20.6 GiB at a 262K window**, 20.6 GiB at 512K with `int8` KV.

Do not try BF16 (73 GiB) or a dense 8-bit quant. `IQ3_XXS` (14.8 GiB) works too and buys ~4.5 GiB of headroom for context, at a small quality cost.

### What is the fastest inference engine for Qwen4 on RTX 3090?

- **Single card, single stream &amp; 512K–1M depth:** **`seppia`** (`d1d7b4f`: **680.0–691.2 tok/s** short code; `v0.8.2 ddf065c` live GPU 0: **10,407** `int8` / **9,622** `seal2` prefill @104K; `v0.8.5`: **1,330.4 @8** `int8` and **155/164 HE in 41.1 s**; `v0.8.6-pre`: `#605` fix **7,665** @104K and **1,255.2 @4** `seal2` 512K). Runners-up on one card: `QEngine 2.5.0 / 2.4.0` **680.7 / 674.3** (`B`) solo and **1,819.0 @32**, `qwen4_fast v0.4.1` **633.5** solo (**155/164 HE in 50.3 s**), `Strata` fork **397.9 / 403.1**, `llamAmpere v0.9.1.2` **375.5 / 360.8**, `llama.cpp b13004` **213 / 208**, `Maya v1.2.8` **155 / 128**, stock `llama.cpp` **110–134**.
- **Multi-card single stream OR concurrent agents:** **`QEngine 2.4.0 / 2.5.0`** — **915.9 tok/s** solo (`B`) and **2,818.0 @32** (`2,738.4 @16` `A-KF`) on `TP3` + BAR1 P2P (3.07M-token shared KV pool), **833.2** short / **758.1** B-tree / **2,829.8 @32** on `TP2` `B`, **2,014.1 @8 / 2,781.4 @16** on `--replicas mixed`, and **4,729.0 tok/s @48** stock on `--replicas 3` at 262K ctx/card. Engine details: [`engines.md`](engines.md).

### Is DFlash2 faster than MTP?

Yes, on one card, and by a wide margin:

| Drafter | Short code | Long code |
| :--- | ---: | ---: |
| `DFlash2` (seppia / Strata) | 565 | 507.6 |
| `MTP n=4` (llama.cpp b13004) | 213 | 222 |
| no speculation (llama.cpp) | 110–125 | — |

Two caveats worth knowing before you plan around it:

- **`DFlash2` silently falls back to `MTP` under `Strata --layer-split`.** The engine logs `Drafting: MTP (DFlash2 didn't start)` and single-stream speed drops to 173.5 tok/s, which is why multi-card batch rows must not be compared to single-card `DFlash2` rows.
- **`DFlash2` is a separate download** (213 MiB for the `q4_0-sel4` pack, 754 MB Radix). `MTP` is built into the GGUF, so it is the zero-setup option.

### Can Qwen4 run on 3x RTX 3090 without NVLink?

Yes — every multi-card number in this repo runs over **PCIe 4.0 ×16 with zero NVLink bridges**. Three layouts were measured on the exact same three cards:

1. **3-replica fleet (`QEngine 2.4.0 --devices 0,1,2 --replicas 3` + adaptive `DFlash2`)** — three independent 262K instances sharing one 20.8 GB pinned host n-gram table: **1,791.6** @8, **3,585.0** @24, **3,859.1** @32, **4,729.0 tok/s** @48, and **4,040.6** @64 streams on stock clocks (`Checkpoint B`; `A-KF` with `MAX_SEQS=8` reaches **3,161.7** @24). Works with or without PCIe P2P.
2. **Tensor parallel (`QEngine 2.4.0` `TP2` / `TP3` / `mixed 2+1` + adaptive `DFlash2`)** — with bare-metal 3× 32 GiB BAR1 P2P (`nvidia-open-p2p` DKMS + `gpu-unlock` + `geforce-bar1-resize` + ACS off on `80:01.1`, `80:03.1`, `c0:03.1`; `26.30–26.40 GB/s` uni, `51.96–52.14 GB/s` bi, `1.03–1.06 us`) jumps to **833.2** solo / **2,829.8** @32 on `TP2 B`, **2,014.1** @8 / **2,781.4** @16 on `mixed 2+1`, and **915.9 tok/s** solo (`953.2` peak) / **726.2** B-tree (`True`) / **2,818.0** @32 on `TP3 B` over a 3.07M-token KV pool.
3. **Layer split (`Strata --layer-split auto --batch 8`)** — drops `DFlash2` for `MTP`, collapsing single-stream to `173.5 tok/s` and topping out at `829.5 tok/s` @8 (`557.6` @4×256K). Useful only if you must serve an uncensored GGUF pack across three cards.

### What is the best setup for running multiple coding agents?

`QEngine 2.4.0 / 2.5.0` with `RadixArk/Qwen4-35B-A3B-Dflash2` enabled (`scripts/qe_replicas3.sh` for maximum fleet throughput at ≤262K per agent, `--replicas mixed` for 8–16 agents, or `scripts/qe_tp3.sh` when agents share a 3.07M-token KV pool and you also want 916 tok/s single-stream bursts):

```bash
# Maximum fleet throughput (4,729.0 tok/s @48 streams on QEngine 2.4.0 B stock, 262K ctx per card)
bash scripts/qe_replicas3.sh

# Maximum single-stream + shared 3.07M KV pool (915.9 solo / 2,818.0 @32 B with BAR1 P2P)
bash scripts/qe_tp3.sh
```

Even on a **single** RTX 3090, modern `seppia` (`v0.8.5` / `v0.8.6-pre`) now supports continuous batching (**`1,330.4 tok/s @8`** on `int8 262K`, **`1,255.2 @4 / 1,206.2 @8`** on `seal2 512K`), while `QEngine 2.4.0 / 2.5.0` scales further to **`1,198.2 @8` and `1,819.0 tok/s @32`** at 262K context. Day-to-day on this rig, GPU 0 serves `seppia v0.8.2` (`ddf065c`, `seal2 512K`, `40/40` resident, `22.02 GiB`) and GPU 2 serves uncensored `Strata` 512K (`:8095`); commands in [`setup.md`](setup.md).

### Why does the third-party 1 039 tok/s claim not reproduce?

Measured on their own `c1json` harness, on this card, their prompts, their counter: maximum **553.9 tok/s** (`count` kind), and **205–217 tok/s** on free-form and tool-call prompts. The claim assumes long copy-heavy generations with a warm suffix drafter; my rig runs a smaller suffix corpus and lower drafter acceptance. See [stage 20](stages.md) and [`repos.md`](repos.md) for the claim-by-claim audit.

### Which quant should I download?

| Quant | Size on device | When |
| :--- | ---: | :--- |
| `UD-IQ4_XS` (stock) | 19.0 GiB | **GPU 0 daily default**: fastest single-card `seppia` (`680–691 tok/s`), `93.3 %` HumanEval, `0/10` refusals on `seppia` (`thinking=off`) |
| `SC117 UD-IQ4_XS` (abliterated) | 19.11 GiB | **uncensored winner**: `652.8` short / `770.7` edit (`-2.5..4.0 %` vs Stock), **155/164 (94.5 %)** HumanEval, `0/10` refusals |
| Unbound v1.1 `IQ4_XS` | 19.3 GiB | `617.0` short on `seppia main` (`0/10` refusals, `7/7` panel, `93.3 %` HE, compiling B-tree on `llama.cpp`/`Strata`) |
| `IQ3_XXS` | 14.8 GiB | 262K+ context with real headroom, and the only format `Strata` packs cleanly today |
| `GSQ-RCO IQ3_XXS` | 14.03 GiB | lowest footprint measured here, 100.2 % of base quality per its authors |

`IQ4_XS` sets are two shards where the second shard is the engram table — keep both files, the loader needs the `-00002-of-00002` name next to the first. Details: [`weights.md`](weights.md).

### How much VRAM does 512K and 1M context cost?

On `seppia`:
- **512K window on `seal2` KV** (`main` `d1d7b4f`, stock `UD-IQ4_XS` + `DFlash2`): **19.6–21.2 GiB** (`20 073–21 742 MiB`), holding **680.0 tok/s** on short code and **231 tok/s** on real technical text at 484K depth.
- **512K window on `int8` KV**: **20.6 GiB**, holding **177 tok/s** at 487K synthetic needle depth (2/2 needles).
- **1M window on `seal2` KV**: **22.8 GiB** (`23 366 MiB`) on stock `UD-IQ4_XS` at **974 063** tokens (**136 tok/s** decode, 2/2 needles) and **20.2 GiB** on `Unbound IQ4_XS` at **1 021 463** tokens (**166 tok/s**, 2/2 needles). Do **not** run 1M on `int8` KV — `int8` crashes during generation on `sm_86` (`qsa_indexer.cu:1409`).

### Is the code actually usable, or just fast?

Every engine tested produced a compiling Python B-tree with all ten classes, and the fixed 7-check panel (smoke, Russian list, arithmetic, strict JSON, code + `ast.parse`, tool call, "the row is missing so the stock is unknown") passed **7/7** on Unbound v1.1. Refusals on [`bench/refusal.py`](../bench/refusal.py) (10 borderline prompts): **0/10** on `SC117 UD-IQ4_XS` (`652.8 tok/s` short code), **0/10** on `Unbound v1.1` (`617.0 tok/s`), and **0/10** on `seppia main` (`d1d7b4f`) Stock `UD-IQ4_XS` with `enable_thinking=false` (while earlier Dec 8–9 `llama.cpp` runs saw 1/10 on Stock and `alesha`).

Public HumanEval (164 tasks, isolated `python -I` execution via [`bench/humaneval_probe.py`](../bench/humaneval_probe.py)): **`seppia v0.8.5` Stock `UD-IQ4_XS` (`seal2` 512K) leads both accuracy and wall speed at `155/164` (`94.5 %`) in `41.1 s` (`800.4` agg wall)**, tied at `155/164` (`94.5 %`) by **`qwen4_fast v0.4.1`** (`50.3 s`, `666.5` wall / `981.8` dec) and **`SC117 UD-IQ4_XS`** (`775.6 tok/s` mean decode). **`seppia d1d7b4f` Stock** (`791.3`), **`Unbound v1.1`** (`707.8`), and **`QEngine 2.2.0 A-KF TP3`** (`813.0`) pass **`153/164` (`93.3 %`)**; **`QEngine 2.4.0 A-KF TP3`** (`1,041.6` dec) and **`QEngine 2.2.0 B TP3`** (`848.2`) pass **`151/164` (`92.1 %`)**; **`QEngine 2.4.0 B TP3`** (`1,108.3` dec) passes **`149/164` (`90.9 %`)**. Suites beyond HumanEval (`SWE-bench`, `MMLU`) were not run. See [methodology § Quality checks](methodology.md#quality-checks).

### Is keeping GDDR6X `+1000 MHz` (`10,501 MHz`) 24/7 safe on RTX 3090?

**No — keep `0 MHz` stock clocks for 24/7 operation** and apply `+1000 MHz` only for temporary benchmark bursts. On `nvidia-smi -i 0 -q`, RTX 3090 exposes `Memory Current Temp: N/A` and `ECC Mode: N/A` (hiding both passive backside GDDR6X `Tjunction` and silent EDC replay stalls), GPU 0 already logged `627.8 s` of `SW Power Capping` against its `350 W` TDP limit, and daily single-card `seppia seal2 512K` gains only **+3.3 %** (`680.0 → 702.1 tok/s`; full breakdown in [`single-rtx-3090-benchmarks.md`](single-rtx-3090-benchmarks.md#1-rtx-3090-reversible-gddr6x-1000-mhz-oc-10501-mhz-nvml-2000--humaneval)).

### How long does the server take to start?

40–90 s — weights are read from NVMe, the expert cache warms up and `DFlash2` captures its CUDA graphs. `--embed-host` reads the 20B table on first use; after that it lives in page cache (473 GiB of it, on this host) and the SSD is not touched again.

### Can Qwen4 run under vLLM on RTX 3090?

Yes, but not on one card. The W4A16 checkpoint leaves 23.08 GiB of weights on a 23.56 GiB device, so `TP1` dies with `CUDA out of memory` before it serves anything. On two cards: **226.5 tok/s** single stream (TP2), **745.2 tok/s** over 8 streams, and **1,697.4 tok/s** aggregate over 24 slots with PP2 at an 8K window — the fastest aggregate on this box before `QEngine` (now surpassed by `QEngine 2.4.0 --replicas 3` at **4,729.0 @48** stock at 262K, and `TP3 P2P` at **2,818.0 @32**), and 2.5–3× slower than `seppia` per stream.

Three things bite: `--chat-template` is mandatory (the checkpoint ships none, and transformers ≥4.44 refuses to guess), `--max-num-batched-tokens` must stay at 8192 under PP2 (`0 KV cache blocks fit` otherwise), and 1M context does not fit — KV capacity at 262,144 is 487,709 tokens. Details: [`engines.md`](engines.md#vllm), commands: [`setup.md`](setup.md#vllm-w4a16-tp2-and-pp2).

### Can I compare these numbers to a published benchmark directly?

Only if the prompt, quant, KV type, sampling mode, context depth and counter match. Common mismatches that move results by 2–4×:

| Difference | Effect measured here |
| :--- | :--- |
| Greedy `T=0` vs `temp=1` sampled | 482.7 → 474.1 (seppia), 400.4 → 369.9 (Strata) |
| Copy-heavy vs free-form prompt | 554 → 205 |
| HTTP wall clock vs engine `decode_ms` | includes transport, so slightly lower |
| `IQ4_XS` (19.3 GiB) vs `IQ3_XXS` (14.8 GiB) | 541.2 vs 403.1 on the same prompt |
| Context depth 0 vs 100K vs 487K | 213/208 vs 185 vs 177 (decode) |

[`methodology.md`](methodology.md#known-measurement-traps) lists the traps that produced wrong numbers before they were caught, including the busy-card layer split and the stale-process port collision.

---

Something not covered here? Open an issue with the flags you used — a contradicting result with a full configuration is welcome.
