# FAQ

Short answers, each pointing at the measurement behind it. Everything below was measured on the rig described in [`methodology.md`](methodology.md) — 3× RTX 3090 (72 GiB, `sm_86`, no NVLink) + AMD EPYC 7543 + 503 GiB RAM. Numbers marked *single card* ran on one 3090 only.

---

### How fast is Qwen4-35B-A3B on RTX 3090?

**565 tok/s** peak decode on generated code, **507.6 tok/s** on a 10 852-token B-tree, **205–230 tok/s** on free-form prose, **185 tok/s** at 100K context depth.

That is with `seppia` + Unbound v1.1 `IQ4_XS` + `DFlash2`, greedy `T=0`, thinking off. Full conditions: [single RTX 3090 benchmarks](single-rtx-3090-benchmarks.md), raw log [`stages.md`](stages.md).

The number depends on the workload more than on the engine: copy-heavy output lets the block drafter accept long runs (400–554 tok/s), free text does not (205–217 tok/s).

### Can Qwen4-35B-A3B run on a single 24 GB GPU?

Yes. 4-bit `IQ4_XS` weights are **19.3 GiB** on device, and the 20B-parameter n-gram (engram) table stays on NVMe/RAM with `--embed-host`, so it costs 0 GiB of VRAM. Measured footprint: **20.6 GiB at a 262K window**, 20.6 GiB at 512K with `int8` KV.

Do not try BF16 (73 GiB) or a dense 8-bit quant. `IQ3_XXS` (14.8 GiB) works too and buys ~4.5 GiB of headroom for context, at a small quality cost.

### What is the fastest inference engine for Qwen4 on RTX 3090?

**`seppia`** — 507.6–565 tok/s, and the only engine here that holds a 512K window stable on one card. Runners-up measured on the same prompt: `Strata` fork 398–404.5, `llama.cpp` b13004 with `MTP n=4` 213, `Maya` v1.2.8 155, stock `llama.cpp` 110–134.

Trade-off: `seppia` has no batch slots, so concurrent requests serialise. If you run several agents at once, `Strata` with `--layer-split auto --batch N` wins on aggregate — see [the multi-agent answer below](#what-is-the-best-setup-for-running-multiple-coding-agents). Engine details: [`engines.md`](engines.md).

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

Yes — every multi-card number in this repo runs over **PCIe only**. Two layouts were measured on the same three cards, and the choice decides the result: layer split (`--layer-split auto`) keeps whole layers per card and drops the per-token all-reduce, which is what the batch runs use (**559.5 tok/s** over 4 streams, **829.5 tok/s** over 8, 4 agents at a 256K history holding 557.6 tok/s); tensor parallel (`QEngine` TP3, `FLASH_PAR=tp`) keeps the drafts alive across cards and gives **458.7 tok/s** on a single stream against 173.5 under a split, plus **1,313.5 tok/s** over 8 streams.

The constraint is memory, not bandwidth: all three cards must be free when the split starts, or the engine drops the busy one and quietly benchmarks two. Rig layout: [main README § Rig topology](../README.md#rig-topology).

### What is the best setup for running multiple coding agents?

`Strata` fork with batch slots, one engine across all three cards:

```bash
CUDA_VISIBLE_DEVICES=0,1,2 strata --serve --pack packs/unbound-iq3xxs \
  --native unbound/unbound-trunk40.gguf --kv int8 --max-context 262144 \
  --layer-split auto --batch 8 --batch-groups auto --spec 8
```

- 4 agents → **559.5 tok/s** aggregate (~140 each), TTFT < 250 ms
- 8 agents → **829.5 tok/s** aggregate (~104 each) on `Strata`; **1,313.5 tok/s** (~164 each) on `QEngine` TP3, which also keeps single-stream at 458.7
- 4 agents with a **256K** history → **557.6 tok/s**, over 10 GiB free per card

Context length costs VRAM, not throughput: 32K, 131K and 262K windows all measured within 2 tok/s of each other. This mode runs `MTP` (the layer-split fallback), so single-stream requests are slower than a dedicated `seppia` server. Day-to-day I keep `seppia` on GPU 0 for single-stream work and start the 3-card batch launcher only when a swarm is needed — commands in [`setup.md`](setup.md).

### Why does the third-party 1 039 tok/s claim not reproduce?

Measured on their own `c1json` harness, on this card, their prompts, their counter: maximum **553.9 tok/s** (`count` kind), and **205–217 tok/s** on free-form and tool-call prompts. The claim assumes long copy-heavy generations with a warm suffix drafter; my rig runs a smaller suffix corpus and lower drafter acceptance. See [stage 20](stages.md) and [`repos.md`](repos.md) for the claim-by-claim audit.

### Which quant should I download?

| Quant | Size on device | When |
| :--- | ---: | :--- |
| `UD-IQ4_XS` (stock) | 19.0 GiB | reference runs, best fidelity per byte in the 4-bit family |
| Unbound v1.1 `IQ4_XS` | 19.3 GiB | my default: 0/10 refusals, 7/7 control panel, compiles the B-tree |
| `IQ3_XXS` | 14.8 GiB | 262K+ context with real headroom, and the only format `Strata` packs cleanly today |
| `GSQ-RCO IQ3_XXS` | 14.03 GiB | lowest footprint measured here, 100.2 % of base quality per its authors |

`IQ4_XS` sets are two shards where the second shard is the engram table — keep both files, the loader needs the `-00002-of-00002` name next to the first. Details: [`weights.md`](weights.md).

### How much VRAM does 512K context cost?

On `seppia` with `int8` KV: **20.6 GiB total** at a 512K window (weights 19.3 GiB + KV + drafter), leaving ~3.4 GiB free. Decode holds at **177 tok/s** at 487K depth with both needles recalled. `seal2` (2-bit KV) is only needed if you chase 1M, and on `sm_86` that path crashes in generation.

### Is the code actually usable, or just fast?

Every engine tested produced a compiling Python B-tree with all ten classes, and the fixed 7-check panel (smoke, Russian list, arithmetic, strict JSON, code + `ast.parse`, tool call, "the row is missing so the stock is unknown") passed **7/7** on Unbound v1.1. Refusals on 10 borderline prompts: **0/10** for Unbound v1.1, 1/10 for the stock and `alesha` uncensored builds.

What is *not* verified: public suites (HumanEval and friends) were never run, so no score is claimed. See [methodology § Quality checks](methodology.md#quality-checks).

### How long does the server take to start?

40–90 s — weights are read from NVMe, the expert cache warms up and `DFlash2` captures its CUDA graphs. `--embed-host` reads the 20B table on first use; after that it lives in page cache (473 GiB of it, on this host) and the SSD is not touched again.

### Can Qwen4 run under vLLM on RTX 3090?

Yes, but not on one card. The W4A16 checkpoint leaves 23.08 GiB of weights on a 23.56 GiB device, so `TP1` dies with `CUDA out of memory` before it serves anything. On two cards: **226.5 tok/s** single stream (TP2), **745.2 tok/s** over 8 streams, and **1,697.4 tok/s** aggregate over 24 slots with PP2 at an 8K window — the fastest aggregate on this box, and 2.5× slower than `seppia` per stream.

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
