# FAQ

Short answers, each pointing at the measurement behind it. Everything below was measured on the rig described in [`methodology.md`](methodology.md) — 3× RTX 3090 (72 GiB, `sm_86`, no NVLink) + AMD EPYC 7543 + 503 GiB RAM. Numbers marked *single card* ran on one 3090 only.

---

### How fast is Qwen4-35B-A3B on RTX 3090?

- **On a single RTX 3090**: **691.2 tok/s** peak short-code decode (`int8` 262K) and **680.0 tok/s** short / **481.7 tok/s** 11.4K B-tree (`seal2` 512K; **807.2 tok/s** edit on `--drafter hybrid`) on `seppia` `main` (`d1d7b4f`, CUDA 13.5, stock `UD-IQ4_XS` + `DFlash2`); **541.2 tok/s** B-tree on stock `int8` 262K; **652.8 tok/s** on uncensored `SC117 UD-IQ4_XS` (`565 / 507.6` on `Unbound v1.1` `int8` 262K); **297.2 tok/s** on an 800-word greedy essay (`244.0` @`temp=0.6`); **246 / 231 tok/s** on real technical text at 132K / 484K depth; **136 tok/s** at 974K depth inside a **1M** `seal2` window; and **1,134.5 tok/s** (`Checkpoint B`; `1,004.1` `A-KF`) over 8 concurrent 262K streams on 1-card `QEngine 2.2.0 + DFlash2`.
- **On 2× / 3× RTX 3090 (PCIe 4.0 ×16 BAR1 P2P, no NVLink)**: **686.0 tok/s** short (`A-KF`) and **689.5 tok/s** B-tree (`Checkpoint B`) on `QEngine 2.2.0 TP2 + DFlash2`, **734.6 tok/s** short (`A-KF`; **737.5** `B`+OC) / **586.6 tok/s** B-tree (`B`) / **453.6 wall (`458.6` dec)** `temp=0.6` prose / **2,704.3 tok/s** @16 streams (`B`; `2,610.3` `A-KF`) on `QEngine 2.2.0 TP3 + DFlash2`, and **4,037.5 tok/s** across 48 streams stock (**4,441.0** OC; **3,703.4** @32 `B`, **3,425.6** @32 `A-KF`) on `QEngine 2.2.0 --replicas 3`.

Full conditions: [single RTX 3090 benchmarks](single-rtx-3090-benchmarks.md), [3-card multi-GPU benchmarks](multi-card-3x3090.md), raw log [`stages.md`](stages.md).

### Can Qwen4-35B-A3B run on a single 24 GB GPU?

Yes. 4-bit `IQ4_XS` weights are **19.3 GiB** on device, and the 20B-parameter n-gram (engram) table stays on NVMe/RAM with `--embed-host`, so it costs 0 GiB of VRAM. Measured footprint: **20.6 GiB at a 262K window**, 20.6 GiB at 512K with `int8` KV.

Do not try BF16 (73 GiB) or a dense 8-bit quant. `IQ3_XXS` (14.8 GiB) works too and buys ~4.5 GiB of headroom for context, at a small quality cost.

### What is the fastest inference engine for Qwen4 on RTX 3090?

- **Single card, single stream &amp; 512K–1M depth:** **`seppia`** (`main` `d1d7b4f`, CUDA 13.5) — **680.0–691.2 tok/s** short code (**807.2** hybrid edit), **481.7–541.2 tok/s** B-tree, and **1M context** on `seal2` KV. Runners-up on one card: `QEngine 2.2.0 + DFlash2` **522.7** (`B`) / **508.6** (`A-KF`) solo (and **1,134.5 @8** streams!), `Strata` fork **397.9 / 403.1**, `llama.cpp` `b13004` (`MTP n=4`) **213 / 208**, `Maya` v1.2.8 **155 / 128**, stock `llama.cpp` **110–134**.
- **Multi-card single stream OR concurrent agents:** **`QEngine 2.2.0 + DFlash2`** — **734.6 tok/s** solo (`A-KF`) and **2,704.3 tok/s** @16 streams (`B`; `2,610.3` `A-KF`) on `TP3` + BAR1 P2P (3.07M-token shared KV pool), **689.5 tok/s** B-tree (`B`) on `TP2` + BAR1 P2P, and **4,037.5 tok/s** @48 streams stock (**4,441.0** OC; **3,703.4** @32 `B`) on `--replicas 3` at 262K ctx/card. Engine details: [`engines.md`](engines.md).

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

1. **3-replica fleet (`QEngine 2.2.0 --devices 0,1,2 --replicas 3` + `DFlash2`)** — three independent 262K instances sharing one 20.8 GB pinned host n-gram table: **1,793.6** @8, **3,362.7** @24, **3,703.4** @32, and **4,037.5 tok/s** @48 streams (`Checkpoint B`, or **4,441.0** OC; `A-KF` reaches **3,026.8** @24 and **3,425.6** @32). Works with or without PCIe P2P.
2. **Tensor parallel (`QEngine 2.2.0` `TP2` / `TP3` + `DFlash2`)** — keeps `DFlash2` drafts across cards (`557.6` TP2 / `588.8` TP3 without P2P), and with bare-metal BAR1 P2P (`nvidia-open-p2p` DKMS + `gpu-unlock` + ACS off, `26.37 GB/s`) jumps to **686.0 tok/s** solo (`A-KF`) / **689.5** B-tree (`B`) / **2,308.1** @16 (`A-KF`) on `TP2` and **734.6 tok/s** solo (`A-KF`; **737.5** `B`+OC) / **1,933.5** @8 (`B`) / **2,704.3** @16 (`B`) on `TP3` over a 3.07M-token KV pool.
3. **Layer split (`Strata --layer-split auto --batch 8`)** — drops `DFlash2` for `MTP`, collapsing single-stream to `173.5 tok/s` and topping out at `829.5 tok/s` @8 (`557.6` @4×256K). Useful only if you must serve an uncensored GGUF pack across three cards.

### What is the best setup for running multiple coding agents?

`QEngine 2.2.0` with `RadixArk/Qwen4-35B-A3B-Dflash2` enabled (`scripts/qe_replicas3.sh` for maximum fleet throughput at ≤262K per agent, or `scripts/qe_tp3.sh` when agents share a 3.07M-token KV pool and you also want 735 tok/s single-stream bursts):

```bash
# Maximum fleet throughput (4,037.5 tok/s @48 streams on B, 3,425.6 @32 on A-KF, 262K ctx per card)
bash scripts/qe_replicas3.sh

# Maximum single-stream + shared 3.07M KV pool (734.6 solo, 1,933.5 @8 / 2,704.3 @16 B with BAR1 P2P)
bash scripts/qe_tp3.sh
```

Even on a **single** RTX 3090, `QEngine 2.2.0 + DFlash2` delivers **764.2 tok/s** @4 and **1,004.1 tok/s** @8 (`A-KF`) or **1,134.5 tok/s** @8 (`Checkpoint B`) at 262K context (`seppia` has 1 slot only). Day-to-day on this rig, GPU 0 serves `seppia` (`680.0 tok/s` @ 512K `seal2`, `93.3 %` HumanEval) and GPU 2 serves uncensored `Strata` 512K (`:8095`); commands in [`setup.md`](setup.md).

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

Public HumanEval (164 tasks, isolated `python -I` execution via [`bench/humaneval_probe.py`](../bench/humaneval_probe.py)): **`SC117 UD-IQ4_XS` (`seppia` `seal2` 512K) leads accuracy at `155/164` (`94.5 %`)** (`775.6 tok/s` mean decode, `-2.0 %` vs Stock), **Stock `UD-IQ4_XS` passes `153/164` (`93.3 %`)** (`791.3 tok/s`), **`Unbound v1.1 IQ4_XS` matches `153/164` (`93.3 %`)** (`707.8 tok/s`, `-10.6 %` speed), **`QEngine A-KF TP3` passes `153/164` (`93.3 %`)** (`813.0 tok/s`), and **`QEngine B (INT4) TP3` passes `151/164` (`92.1 %`)** (`848.2 tok/s`). Suites beyond HumanEval (`SWE-bench`, `MMLU`) were not run. See [methodology § Quality checks](methodology.md#quality-checks).

### Is keeping GDDR6X `+1000 MHz` (`10,501 MHz`) 24/7 safe on RTX 3090?

**No — keep `0 MHz` stock clocks for 24/7 operation** and apply `+1000 MHz` only for temporary benchmark bursts. On `nvidia-smi -i 0 -q`, RTX 3090 exposes `Memory Current Temp: N/A` and `ECC Mode: N/A` (hiding both passive backside GDDR6X `Tjunction` and silent EDC replay stalls), GPU 0 already logged `627.8 s` of `SW Power Capping` against its `350 W` TDP limit, and daily single-card `seppia seal2 512K` gains only **+3.3 %** (`680.0 → 702.1 tok/s`; full breakdown in [`single-rtx-3090-benchmarks.md`](single-rtx-3090-benchmarks.md#1-rtx-3090-reversible-gddr6x-1000-mhz-oc-10501-mhz-nvml-2000--humaneval)).

### How long does the server take to start?

40–90 s — weights are read from NVMe, the expert cache warms up and `DFlash2` captures its CUDA graphs. `--embed-host` reads the 20B table on first use; after that it lives in page cache (473 GiB of it, on this host) and the SSD is not touched again.

### Can Qwen4 run under vLLM on RTX 3090?

Yes, but not on one card. The W4A16 checkpoint leaves 23.08 GiB of weights on a 23.56 GiB device, so `TP1` dies with `CUDA out of memory` before it serves anything. On two cards: **226.5 tok/s** single stream (TP2), **745.2 tok/s** over 8 streams, and **1,697.4 tok/s** aggregate over 24 slots with PP2 at an 8K window — the fastest aggregate on this box before `QEngine 2.2.0` (now surpassed by `QEngine --replicas 3` at **4,037.5 @48** stock / **4,441.0 OC** at 262K, and `TP3 P2P` at **2,704.3 @16**), and 2.5–3× slower than `seppia` per stream.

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
