<div align="center">

<img src="assets/hero-banner.svg" alt="qwen4-35b-a3b-lab — Qwen4-35B-A3B benchmarks on 1x and 3x RTX 3090" width="100%" />

<p>
  <strong>English</strong> ·
  <a href="README.ru.md">Русский</a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="docs/stages.md">21-stage log</a> ·
  <a href="docs/setup.md">Setup</a> ·
  <a href="llms.txt"><code>llms.txt</code></a> ·
  <a href="https://github.com/sayomiyori/3x3090-ai-lab">3x3090-ai-lab</a>
</p>

<p>
  <a href="assets/dashboard/badge-short-code.svg"><img src="assets/dashboard/badge-short-code.svg" alt="644 tok/s: single-GPU short code decode" width="260" /></a>
  <a href="assets/dashboard/badge-long-code.svg"><img src="assets/dashboard/badge-long-code.svg" alt="477 tok/s: single-GPU long code decode (507.6 on the uncensored set)" width="260" /></a>
  <a href="assets/dashboard/badge-batch-8.svg"><img src="assets/dashboard/badge-batch-8.svg" alt="1,314 tok/s aggregate over 8 agents, about 164 tok/s each" width="260" /></a>
</p>

<p>
  <a href="assets/dashboard/badge-prefill.svg"><img src="assets/dashboard/badge-prefill.svg" alt="7,688 tok/s peak prefill at 100K (6,767 on the 512K profile)" width="260" /></a>
  <a href="assets/dashboard/badge-context.svg"><img src="assets/dashboard/badge-context.svg" alt="1M context on seal2, 974K needles recalled; 512K stable on int8 KV" width="260" /></a>
  <a href="assets/dashboard/badge-prefix-cache.svg"><img src="assets/dashboard/badge-prefix-cache.svg" alt="0.00 s prefix-cache time to first token" width="260" /></a>
</p>

<p>
  <a href="#tldr">TL;DR</a> ·
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="docs/single-rtx-3090-benchmarks.md">1× 3090 only</a> ·
  <a href="#claims-vs-measured">Claims vs measured</a> ·
  <a href="#rig-topology">Rig topology</a> ·
  <a href="#engines-and-weights">Engines &amp; weights</a> ·
  <a href="docs/faq.md">FAQ</a> ·
  <a href="#how-to-reproduce">Reproduce</a> ·
  <a href="#caveats">Caveats</a> ·
  <a href="#docs">Docs</a>
</p>

</div>

---

Two days of benchmarking **Qwen4-35B-A3B** (35B MoE, ~3B active parameters, 20B n-gram table on NVMe/RAM) on my **3× RTX 3090 (72 GiB VRAM, `sm_86`, no NVLink)** + **AMD EPYC 7543** + **503 GiB RAM** box across six engines actually measured here (seppia, Strata, llama.cpp, Maya, vLLM, QEngine — seven reviewed in total) and five weight/drafter sets, with every launch flag recorded.

Only own one card? Start with [**Qwen4-35B-A3B on a single RTX 3090**](docs/single-rtx-3090-benchmarks.md) — 644.6 tok/s decode, 512K stable on `int8` KV (1M holds only on `seal2`), 23.4 GiB VRAM, same commands.

Every number below was measured on this server. Unverified or unstable regimes — **1M context on `int8` KV** (crashes during generation; `seal2` holds 1M with 2/2 needles), **HumanEval**, and third-party **1,039 tok/s** claims that did not reproduce on their own harness — are marked as limits rather than capabilities.

---

## TL;DR

Single-stream speed on one RTX 3090 tops out at **644.6 tok/s** on the 512K profile with stock weights (steady state, runs 2-3 on `seppia` main `cu134`; the first run after a fresh boot reads ~1.5 % low at 640.9), and **565** on the uncensored set at 262K. Getting past that requires more cards, but *which* multi-card mode decides how far: on the same three cards, **layer split gives 173.5 tok/s single stream** while **tensor parallel gives 458.7** (QEngine TP3), and batch aggregate goes **829.5 → 1,611 tok/s**. See [the 3-card TP page](docs/multi-card-3x3090.md) and [the 512K tuning page](docs/seppia-512k-tuning.md).

| Workload | Best on this box | Engine &amp; layout |
| :--- | ---: | :--- |
| Single stream, short code, **512K profile** | **644.6 tok/s** | `seppia` main `cu134`, stock `UD-IQ4_XS` + `DFlash2`, `seal2` ([tuning](docs/seppia-512k-tuning.md)) |
| Single stream, short code (600 tok), uncensored set | **565 tok/s** | `seppia`, 1 card (`Unbound IQ4_XS` + `DFlash2`, `int8`/262K) |
| Single stream, long code (8.9K B-tree out) | **477.5 tok/s** (507.6 on the uncensored set) | `seppia`, 1 card, 512K profile |
| Single stream, free text | **251.3 tok/s** | `seppia` / `Maya` / `Strata` |
| 4 agents at once | **559.5 tok/s** (557.6 @256K) | `Strata` fork, 3 cards, `--batch 4` (~140/agent) |
| 8 agents at once | **1,313.5 tok/s** (×2.86 over one card) | `QEngine` TP3, 3 cards, 262K (~164/agent); `Strata` split gives 829.5 |
| 3 cards, tensor parallel | **458.7 tok/s** single stream · **1,611 tok/s** @16 streams | `QEngine` TP3, 262K, `MTP` drafts ([page](docs/multi-card-3x3090.md)) |
| 24 streams on 2 cards | **1,697.4 tok/s** | `vLLM` PP2, 24 slots, 8K ctx, W4A16 (~71/stream) |
| Prefill at 100K prompt | **7,688 tok/s** | `seppia` (1 card, `int8` KV) |
| Decode at 100K depth | **246 tok/s** on real text (209 on a synthetic needle) | `seppia` (1 card) |
| Deepest verified context | **1M** (974K needle 2/2) | `seppia` + `seal2` (**136 tok/s**, 636 on short code); `int8` KV crashes at 1M, `Strata` tops out at 512K (133 tok/s) |
| Prefix-cache hit (5,098 tok repeated) | **TTFT 0.00 s** (255×) | `seppia` (`0.61 s → 0.00 s`) |
| Refusals on uncensored weights | **0 / 10** | `Unbound v1.1` on all tested engines |
| Code compiles (Python B-tree + 6 test suites) | **pass (7/7 panel)** | Every engine tested |

---

## Benchmarks

### 1. Single stream on one RTX 3090

<sub>Full single-card page with VRAM math, environment and reproduce steps: [**docs/single-rtx-3090-benchmarks.md**](docs/single-rtx-3090-benchmarks.md)</sub>

<p align="center">
  <a href="assets/dashboard/chart-engines-single-gpu.svg"><img src="assets/dashboard/chart-engines-single-gpu.svg" alt="Bar chart: decode speed by engine on one RTX 3090 — seppia 565 short code and 507.6 long code, stock seppia 541.2, Strata 398/404.5, llama.cpp 213/222, Maya 155/128" width="100%" /></a>
</p>

Same weights where loaders allow, same Python B-tree prompt (10,852 tokens out), greedy `T=0`, thinking off (`enable_thinking=false`):

| Engine | Weights | Short code | Long code | B-tree | TTFT |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **seppia** | `Unbound v1.1 IQ4_XS` + `DFlash2` | **565** | **507.6** | — | **50–66 ms** |
| **seppia** | Stock `UD-IQ4_XS` + `DFlash2` | — | — | **541.2** | 66 ms |
| **Strata** (`alesha-pro` fork) | `Unbound v1.1 IQ3_XXS` + `DFlash2` | 398 | 404.5 | 403.1 | 60 ms |
| **llama.cpp** `b13004` (`MTP n=4`) | `Unbound v1.1 IQ3_XXS` | 213 | 222 | 208 | ~270 ms |
| **Maya** `v1.2.8` (`auto` draft) | Stock `UD-IQ4_XS` | 155 | — | 128 | — |
| **llama.cpp** (`alesha` uncensored) | `IQ3_XXS` (older MTP head) | — | — | 139.9 | — |

Stock `llama.cpp` without MTP runs at **110–134 tok/s** on this box; enabling the updated MTP head (`--spec-type draft-mtp --spec-draft-n-max 4`) brings it to **213 tok/s** (+75% over the 122 baseline).

---

### 2. Multi-card batch scaling and context depth

<p align="center">
  <a href="assets/dashboard/chart-scaling-multi-gpu.svg"><img src="assets/dashboard/chart-scaling-multi-gpu.svg" alt="Line chart: aggregate throughput at 1, 4, 8, 16 and 24 streams - QEngine TP3 tops out at 1,611 tok/s over 16 streams, about 101 per agent" width="100%" /></a>
</p>

#### Batch slots and 3-card PCIe layer split (`Strata` `--batch N --layer-split auto`)

| Configuration | 1 stream | 4 streams | 8 streams |
| :--- | ---: | ---: | ---: |
| 1 card, 1 slot (`DFlash2`) | **397.9** | 408.0 | 407.2 |
| 1 card, `--batch 4` (HBM wall) | 346.3 | 416.5 | 431.8 |
| 3 cards, `--batch 4` (layer split, `MTP`) | 173.8 | **559.5** | 585.1 |
| 3 cards, `--batch 8` (layer split, `MTP`) | 173.5 | 560.6 | **829.5** |
| 3 cards, **`QEngine` TP3** (tensor parallel, `MTP`) | **458.7** | **935.1** | **1,313.5** |

Context length costs VRAM, not throughput (`Strata`, 3 cards, `--batch 4`):

| Context window (`--max-context`) | 4-stream aggregate | VRAM per card (`GPU 0 / 1 / 2`) | TTFT (4 streams) |
| ---: | ---: | :---: | :---: |
| `32,768` | 559.5 tok/s | `6,276 / 6,600 / 7,853 MiB` | 0.02–0.23 s |
| `131,072` | 558.2 tok/s | `8,068 / 8,392 / 10,195 MiB` | 0.02–0.24 s |
| **`262,144`** | **557.6 tok/s** | `10,486 / 10,810 / 13,353 MiB` | **0.03–0.25 s** |

Four parallel agents with a **256K working history** hold **557.6 tok/s** (~140 tok/s per agent, TTFT under 250 ms) with over 10 GiB free per card.

#### Long-context depth (1× RTX 3090, `int8` KV, two needles at 25% and 75%)

<p align="center">
  <a href="assets/dashboard/chart-long-context.svg"><img src="assets/dashboard/chart-long-context.svg" alt="Chart: prefill and decode at depth — 7,315 tok/s prefill and 203 decode at 32K, 6,767 and 246 on real text at 132K, 5,478 and 231 at 484K, 3,265 and 133 on Strata" width="100%" /></a>
</p>

| Depth &amp; engine | Prefill | Decode | Needles | VRAM |
| :--- | ---: | ---: | :---: | ---: |
| 32K (`seppia`, `seal2`/512K) | 7,315 tok/s | 203 tok/s | - | 21.7 GiB |
| 100K, synthetic needle | **7,069 tok/s** | 209 tok/s | 2/2 | 21.7 GiB |
| **132K, real text** | 6,767 tok/s | **246 tok/s** | - | 21.7 GiB |
| **484K, real text** | 5,478 tok/s | **231 tok/s** | - | 21.7 GiB |
| 487K, synthetic needle | 5,270 tok/s | 179 tok/s | 2/2 | 21.7 GiB |
| 974K, 1M window | 3,828 tok/s | 136 tok/s | 2/2 | 23.4 GiB |
| 487K (`Strata`, 512K window) | 3,265 tok/s | 133 tok/s | 2/2 | 22.3 GiB |

Decode barely drops from 132K to 484K on real text (**246 → 231 tok/s**, -6%). The synthetic needle prompt reads lower on both ends (209 → 179) because a block drafter has nothing to copy in word salad; use the real-text row when quoting depth speed. `llama.cpp` cannot boot 512K on 24 GiB because KV does not fit beside 20.5 GB of weights.

---

### 3. vLLM W4A16 on two cards: the aggregate ceiling

<sub>Full launcher and constraints: [`docs/setup.md`](docs/setup.md#vllm-w4a16-tp2-and-pp2) · engine notes: [`docs/engines.md`](docs/engines.md#vllm) · raw output: [`benchmarks/raw/logs/vllm_bench.out`](benchmarks/raw/logs/vllm_bench.out)</sub>

vLLM is the only engine here that cannot run on one card: the 42.58 GiB W4A16 checkpoint leaves 23.08 GiB of weights on a 23.56 GiB device, so TP1 dies with `CUDA out of memory`. On two cards it is the fastest thing on this box for concurrent work and one of the slowest for a single stream:

| Layout | ctx / slots | 1 stream | 4 streams | 8 streams | 24 streams |
| :--- | :--- | ---: | ---: | ---: | ---: |
| TP2 (Marlin W4A16) | 262,144 / 8 | **226.5** | 337.8 | 745.2 | — |
| PP2 | 32,768 / 8 | 182.2 | — | 853.4 | — |
| PP2 | 8,192 / 24 | 170.2 | 539.7 | 854.9 (16 → 1,423.7) | **1,697.4** |

Single-stream B-tree: `prompt=184 out=9401`, TTFT 0.14 s, **227.2 tok/s**, code compiles, 10 classes. Aggregate flattens near 1,700 tok/s — 48 slots give 1,687.9, with extra requests running at ~35 tok/s each. MTP acceptance 81.8 % (2.64 tokens/step); PLE offload to NVMe costs nothing during decode (0 MiB read over 5 s).

Context depth is the price: the 1,697 configuration runs an 8K window, and 1M does not fit — KV capacity at 262,144 is 487,709 tokens.

---

### 4. Third-party `c1json` harness, prefix cache, and sampling A/B

<details>
<summary>Expand: <code>c1json</code> breakdown (why 1,039 did not reproduce), prefix cache, and sampling A/B</summary>

#### Structured output on `alesha-pro/Strata`'s `c1json` harness
14 prompts across 7 structured kinds at 1K and 8K, greedy, counted by the engine's own `decode_ms` over its line protocol (no HTTP):

| Prompt kind | 1K decode | 8K decode | 8K prefill |
| :--- | ---: | ---: | ---: |
| `count` (1..600) | **553.9** | 534.3 | 4,187 |
| `table` (number copy) | 453.5 | **464.7** | 3,980 |
| `array` (200 records) | 402.3 | 409.9 | 4,366 |
| `extract` (doc → schema) | 403.2 | 341.3 | 3,842 |
| `csv` (computed cols) | 400.5 | 360.6 | 4,087 |
| `toolcall` (JSON schema) | 213.3 | 217.0 | 3,646 |
| `free` (free text) | 205.3 | 196.6 | 4,123 |

The claimed **1,039 tok/s does not reproduce** on my box — not with their prompts and not with their counter. Speed splits cleanly into copy-heavy prompts (**400–554 tok/s**, drafter hits) and free-form prompts (**205–217 tok/s**, drafter misses).

#### Prefix cache (same 5,098-token prompt sent twice)

<p align="center">
  <a href="assets/dashboard/chart-prefix-cache.svg"><img src="assets/dashboard/chart-prefix-cache.svg" alt="Bar chart: prefix-cache time to first token — seppia 0.61 s cold versus 0.00 s cached, Strata 1.22 s versus 0.06 s" width="100%" /></a>
</p>

| Engine | TTFT 1st | TTFT 2nd | `cached_tokens` |
| :--- | ---: | ---: | ---: |
| seppia | 0.61 s | **0.00 s** | 5,098 |
| Strata | 1.22 s | **0.06 s** | 5,093 |

#### Greedy vs sampling A/B (same B-tree prompt)

| Engine | Greedy `T=0` | Sampled `T=1.0 p=.95 k=20` |
| :--- | ---: | ---: |
| Strata | **400.4 tok/s** | 369.9 tok/s |
| seppia | **482.7 tok/s** | 474.1 tok/s |

Greedy `T=0` is faster on both engines.

</details>

---

### 5. Agent loop: does the server actually finish the task?

<sub>Method, protocol and metric definitions: [`bench/agent_loop.md`](bench/agent_loop.md) · tasks: [`bench/agent_tasks/`](bench/agent_tasks/README.md) · raw JSONL: [`bench/results/`](bench/results/README.md)</sub>

Nine small tasks — three code generation, three debugging, three multi-file — with four tools, a hidden grader and a 14-step budget. The model reads, edits, runs tests and repairs; the grader is copied outside the workspace, so it cannot be read or edited, and it is re-run once at the end regardless of what the model claims. Each configuration ran the same nine tasks twice: one at a time, then four in flight.

| Configuration | Passed (serial / 4 in flight) | Mean e2e (serial / 4) | Wall for 9 tasks (serial / 4) | Aggregate (serial / 4) |
| :--- | :--- | :--- | :--- | :--- |
| **seppia, 1× 3090** | 9/9 · 9/9 | **2.1 s** · 6.6 s | **19.1 s** · **17.4 s** | 276 · 284 tok/s |
| vLLM PP2, 2× 3090 | 9/9 · 9/9 | 4.4 s · 9.5 s | 39.5 s · 28.5 s | 139 · 262 tok/s |
| Strata, 3× 3090, batch 32 | 8/9 · 9/9 | 6.0 s · 22.1 s | 54.0 s · 58.0 s | 249 · 131 tok/s |

Four findings worth more than the table:

- **One card won.** seppia on a single 3090 finished all nine tasks in 19.1 s and passed 9/9; the two-card vLLM and three-card Strata setups took 39.5 s and 54.0 s for the same work. On short agent turns the number of model turns dominates, and per-request decode decides each turn — seppia holds 427 tok/s per request against 184 for vLLM and 312 for Strata.
- **Only vLLM scaled with concurrency.** Four streams cut its wall time from 39.5 s to 28.5 s and doubled aggregate throughput. seppia has no batch slots (276 → 284 tok/s, unchanged, while per-task latency tripled), and Strata went backwards — but that run shared the box with the owner's traffic and is the least trustworthy row here.
- **Per-request decode is the hidden variable.** It reads 427 / 184 / 312 tok/s at serial and 414 / 109 / 55 at four in flight. Batching buys aggregate throughput by taking per-agent speed, and these tasks are short enough that the trade does not pay off in wall clock.
- **The same task can pass or fail on scheduling alone.** `a3-parse-duration` failed on the Strata serial run with `ValueError: invalid segment: '1h30m'` — the model's own parser rejected valid input — and passed everywhere else at `temperature=0`. One attempt per task has that much noise by construction.

Two caveats that change how to read this: vLLM's 24 requested slots were really **8** at a 32K window (`Maximum concurrency for 32,768 tokens per request: 8.06x`), and the tasks are short (median ~550 generated tokens, largest prompt 13 k). A multi-hour repository task would weight the batching engines very differently.

---

## Claims vs measured

All external repos checked via GitHub API on **9 December 2026** (`quant-mind/Qwen4-35B-A3B-SM86-Fast` returns **404** and is excluded). Full notes: [`docs/repos.md`](docs/repos.md).

| Repository / engine | Published claim (1× 3090 unless noted) | Measured here | Verdict |
| :--- | ---: | ---: | :--- |
| [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | code `430.5` | **507.6** | Higher here |
| [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | prefill `7,976` | 7,688 @100K | Parity |
| [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata) | **1,039** solo | 404.5 / 553.9 (`c1json`) | **Not reproducible** |
| [`syv-ai/HyperQwen`](https://github.com/syv-ai/HyperQwen) `dflash` | prose 208, code 435–452, HumanEval 692 | prose 205–217, code 507.6 | Code higher; HumanEval untested |
| [`syv-ai/HyperQwen`](https://github.com/syv-ai/HyperQwen) `conc` | **2,820 tok/s** over 96 requests | 1,313.5 over 8 (3 cards, `QEngine` TP3) | **2.1× slower here** |
| [`JakeATX/llamAmpere`](https://github.com/JakeATX/llamAmpere) | 323–343 (`temp=1`) | 507.6 / 565 | Higher here |
| [`bpx03/QEngine`](https://github.com/bpx03/QEngine) | 607.7 code (2× 3090) | **458.7** short / **400.0** B-tree (TP3); 414.2 / 380.5 (TP2) | 1.3× lower; 607.7 not reproduced |
| [`lulakien/qwen4-35b-a3b-2x3090`](https://github.com/lulakien/qwen4-35b-a3b-2x3090) | 546 code, 1,026 @4 streams, 1M ctx | **226.5 code, 337.8 @4**, 1M does not fit | 2.4× lower; 1M rejected |
| Stock `llama.cpp` | 110–134 (158 with MTP) | **213** (`MTP n=4`) | 1.6× |
| [`mw00/project-maya`](https://github.com/mw00/project-maya) `v1.2.8` | 1.6× decode, 2.2× drafting | 155 vs seppia 565 | 3.6× behind |

Two structural gaps remain, both narrower than they were: **concurrency** (HyperQwen claims 96 slots against vLLM's 24 measured here; the best aggregate on this box is 1,697 tok/s on vLLM PP2, and QEngine TP3 reaches 1,611 on three cards) and **1M context** (available on `seppia` with `seal2` — 1,021,463 tokens prefilled, 2/2 needles — but not on `int8`, which crashes; vLLM tops out at 819,200).

---

## Rig topology

No NVLink matters, but it does not decide the topology. Layer split is what `Strata` uses, and it is the wrong default: under a split `DFlash2` never starts (silent `MTP` fallback) and single stream collapses to 173 tok/s, while **tensor parallel on the same three PCIe cards keeps MTP drafts and gives 458.7 tok/s** (QEngine TP3). Full host documentation is in [`sayomiyori/3x3090-ai-lab`](https://github.com/sayomiyori/3x3090-ai-lab).

```mermaid
flowchart LR
    subgraph Host["Host · EPYC 7543 · 503 GiB RAM · NVMe 915 GiB"]
        ENGRAM[("20B Engram Table\nNVMe + 473 GiB Page Cache\n0 GiB VRAM")]
    end

    subgraph Daily["Day-to-day mode (2 active cards)"]
        G0["GPU 0 · RTX 3090 (24 GiB)\nseppia :8003\nUnbound IQ4_XS + DFlash2\n565 short / 507.6 B-tree"]
        G1["GPU 1 · RTX 3090 (24 GiB)\nFree / experiments\n(Maya / vLLM / c1json)"]
        G2["GPU 2 · RTX 3090 (24 GiB)\nStrata :8095\nUnbound IQ3_XXS · 512K ctx\n404.5 code / 133 @487K"]
    end

    subgraph Swarm["3-card batch mode (all 3 cards)"]
        BATCH["GPU 0 + 1 + 2 · Strata Layer Split :8095\n--layer-split auto --batch 4..8 --kv int8\n4 agents @256K: 557.6 tok/s · 8 agents: 829.5 tok/s"]
    end

    ENGRAM --> G0
    ENGRAM --> G2
    ENGRAM --> BATCH
    Daily -.->|"Stop :8003 & :8095 -> start-3gpu-batch.sh"| Swarm

    classDef neutral fill:#141011,stroke:#332629,color:#F2ECEA
    classDef accent fill:#240D10,stroke:#DC2626,color:#F2ECEA
    classDef muted fill:#1A1315,stroke:#6E262B,color:#DED4D6
    class G1,ENGRAM neutral
    class G0,BATCH accent
    class G2 muted
```

| Part | Detail |
| :--- | :--- |
| GPUs | 3× NVIDIA RTX 3090 24 GiB (`sm_86`, 350 W stock, no overclock, **no NVLink**) |
| Interconnect | `GPU 0 ↔ GPU 1` via a PCIe host bridge (`PHB`); `GPU 2` behind a second host bridge inside the **same** NUMA node (`NODE`); PCIe 4.0 x16 capable (idles at gen 1); **no GPU-to-GPU P2P** (`nvidia-smi topo -p2p` → `CNS` for every pair) |
| CPU &amp; RAM | AMD EPYC 7543 (64 threads), **503 GiB** usable DDR4 |
| Storage | NVMe, 915 GiB (GGUF shards + 20B n-gram table cached in RAM) |
| OS / driver | Ubuntu 24.04.5, kernel 6.8.0-151, NVIDIA driver **580.178.04**, CUDA 12.8+ (`Strata` built on CUDA 12.8; `vLLM` venv carries `torch 2.14.0+cu130`) |

Rig snapshot as captured on the host: [`logs/rig/rig-snapshot-2026-12-09.txt`](logs/rig/rig-snapshot-2026-12-09.txt).

---

## Engines and weights

### Inference engines ([`docs/engines.md`](docs/engines.md))

| Engine | Upstream | Version | Verdict |
| :--- | :--- | :--- | :--- |
| **seppia** | [`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) | current (`sm_86`) | Single-stream leader — `DFlash2` + `SealKV`, 512K stable on `int8` KV; 1M only on `seal2` (`int8` crashes in generation) |
| **Strata** (fork) | [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata) | `ead3842` | Batch &amp; multi-card leader — layer split + slots; `DFlash2` falls back to `MTP` under split |
| **Strata** (upstream) | [`Niko1221/Strata`](https://github.com/Niko1221/Strata) | `0.2.28` | Base of the fork above |
| **llama.cpp** | [`ggml-org/llama.cpp`](https://github.com/ggml-org/llama.cpp) | `b13004` | Fallback reference (`213 tok/s` with `MTP n=4`), no 512K on 24 GiB |
| **Maya** | [`mw00/project-maya`](https://github.com/mw00/project-maya) | `v1.2.8` | 2.5–3.6× slower; `--ablate` refusal-direction vector is useful |
| **vLLM W4A16** | [`vllm-project/vllm`](https://github.com/vllm-project/vllm) + [recipe](https://github.com/lulakien/qwen4-35b-a3b-2x3090) | `0.34.0` | 2 cards required — 226.5 solo, **1,697 tok/s** over 24 slots |
| **QEngine** | [`bpx03/QEngine`](https://github.com/bpx03/QEngine) | 2.1.0 (`7793da1`), `FLASH_PAR=tp` | Measured TP3 — **458.7** solo, **1,313.5** @8, **1,611** @16 on three cards; the only engine that keeps drafts across cards |

Reviewed, not run: [`kaiLLM`](https://github.com/the-kaitchup/kaiLLM), [`NInfer-3090`](https://github.com/ashalliants/ninfer-3090), [`llamAmpere`](https://github.com/JakeATX/llamAmpere), [`HyperQwen`](https://github.com/syv-ai/HyperQwen), [`Mooncake`](https://github.com/kvcache-ai/Mooncake).

### Weights and drafters ([`docs/weights.md`](docs/weights.md))

| Role | Set | Source | Disk size |
| :--- | :--- | :--- | ---: |
| Uncensored default | **Unbound v1.1** | [`nokeepai/Qwen4-35B-A3B-Unbound-GGUF`](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-GGUF) | 14.8 GiB (`IQ3_XXS`) / 19.3 GiB (`IQ4_XS`) |
| Stock reference | `UD-IQ4_XS` | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) | 19.0 GiB |
| Low-VRAM quant | `GSQ-RCO IQ3_XXS` | [`ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) | 14.03 GiB |
| Block drafter | `DFlash2` | [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | 754 MB (Radix) / 213 MiB (`q4_0-sel4`) |
| Base model | `Qwen4-35B-A3B` | [`Qwen/Qwen4-35B-A3B`](https://huggingface.co/Qwen/Qwen4-35B-A3B) | 73 GiB (BF16) |

---

## How to reproduce

Full profiles, ports, pack conversion, and restore commands: [`docs/setup.md`](docs/setup.md). What ships here vs what you fetch yourself: [`setup.md` § what ships](docs/setup.md#what-ships-in-this-repository-and-what-you-bring-yourself). Launchers: [`scripts/`](scripts). Probes that generated the numbers: [`bench/`](bench/README.md). Raw outputs: [`benchmarks/raw/`](benchmarks/raw/README.md).

```bash
# Single stream: seppia + Unbound IQ4_XS + DFlash2 on one RTX 3090 (565 short / 507.6 B-tree)
CUDA_VISIBLE_DEVICES=0 seppia serve Qwen4-35B-A3B-Unbound-IQ4_XS-00001-of-00002.gguf \
  --drafter dflash2 --drafter-path ./dflash2-radix \
  --quant kv=int8 --embed-host --ctx 262144 --port 8003

# 8 agents: Strata layer split on 3 cards (829.5 tok/s aggregate, DFlash2 falls back to MTP)
CUDA_VISIBLE_DEVICES=0,1,2 strata --serve --pack packs/unbound-iq3xxs \
  --native unbound/unbound-trunk40.gguf --kv int8 --max-context 262144 \
  --layer-split auto --batch 8 --batch-groups auto --spec 8 \
  --draft dflash2 --draft-model qwen4-gsq/dflash2-q4_0-sel4.pack

# 8 agents: QEngine tensor parallel on 3 cards (1,313.5 tok/s aggregate, MTP drafts kept)
./scripts/qe_tp3.sh   # FLASH_PAR=tp, --devices 0,1,2, --max-ctx 262144, KF4-DenseINT8 checkpoint
```

Two non-obvious flags that cost me an evening each:
1. `strata --serve` has **no `--gpus` flag** (`--gpus` exists on `generate` only). Pick cards exclusively via `CUDA_VISIBLE_DEVICES`, and make sure all three cards are free before starting or layer split silently drops the busy card.
2. **`DFlash2` does not start under `--layer-split`** — `Strata` falls back to built-in `MTP` silently, which is why single-stream speed drops to `173.5 tok/s` in 3-card batch mode.

---

## Caveats

Read before quoting any figure above:

| Caveat | Detail |
| :--- | :--- |
| Greedy vs sampled | My runs use greedy `T=0` unless stated; several third-party numbers use `temp=1` |
| HTTP vs engine counter | Main tables include HTTP server overhead; the `c1json` section uses engine-side `decode_ms` |
| Different quants | `seppia` runs `IQ4_XS` (19.3 GiB), `Strata` and `llama.cpp` run `IQ3_XXS` (14.8 GiB), `vLLM` runs a W4A16 safetensors checkpoint with FP8 PLE |
| vLLM rows | Measured on **two** cards (TP2/PP2), not three; the 1,697 aggregate uses an 8K window, so it is not comparable to the 256K batch rows |
| Run count | Most cells are 1 run; A/B cells (drafting modes, sampling) are 3 runs each, stable within ±0.5% |
| Batch drafter | Multi-card batch numbers run `MTP`, not `DFlash2`, due to the layer-split fallback |
| Excluded | `HumanEval` and `Vision` are not claimed; **1M context is claimed on `seal2` only** — `int8` KV crashes in generation |

---

## Docs

| Document | Scope |
| :--- | :--- |
| [`docs/single-rtx-3090-benchmarks.md`](docs/single-rtx-3090-benchmarks.md) | Everything on **one** 3090: 644.6 tok/s, 512K context, exact flags, VRAM math |
| [`docs/faq.md`](docs/faq.md) | Short answers: does it fit in 24 GB, which engine, DFlash2 vs MTP, no NVLink, 8 agents, which quant |
| [`docs/stages.md`](docs/stages.md) | Chronological 21-stage log with every run, fix, and caveat |
| [`docs/engines.md`](docs/engines.md) | 6 tested engines + 7 reviewed projects: versions, flags, limits |
| [`docs/weights.md`](docs/weights.md) | Weight sets, drafters, disk sizes, and quant format quirks |
| [`docs/repos.md`](docs/repos.md) | Audit of 13 third-party repos, claims vs measured, 404 check |
| [`docs/methodology.md`](docs/methodology.md) | Hardware, prompts (B-tree, short code, `c1json`, needle, concurrency), counting rules, cross-project corrections |
| [`docs/setup.md`](docs/setup.md) | Exact commands, ports, 3-GPU batch launcher, vLLM TP2/PP2 recipe, pack build |
| [`bench/`](bench/README.md) | Probe harness: 7-check panel, short/long code, needles, batch, refusals — stdlib Python |
| [`bench/agent_loop.md`](bench/agent_loop.md) | Agent loop: protocol, 9 tasks, metric definitions, what it does not measure |
| [`bench/results/`](bench/results/README.md) | Raw agent-run JSONL (one line per attempt) and the generated CSV |
| [`benchmarks/results.json`](benchmarks/results.json) | The same numbers as machine-readable JSON, each with its conditions and source |
| [`benchmarks/raw/`](benchmarks/raw/README.md) | Raw run artifacts (panel JSONs, `c1json` runs, vLLM/Strata logs) + `runs.csv`, one row per request |
| [`logs/`](logs/README.md) | Engine startup logs and the rig snapshot (driver, PCIe, topology, P2P) |
| [`scripts/`](scripts) | The launchers that produced the tables |

---

## License

MIT — see [`LICENSE`](LICENSE). Third-party engines, quantizations, and weights keep their own licenses; links are in [`docs/engines.md`](docs/engines.md) and [`docs/weights.md`](docs/weights.md).

---

<div align="center">

<sub><a href="https://github.com/sayomiyori">@sayomiyori</a> · <a href="README.ru.md">Русская версия</a> · <a href="docs/single-rtx-3090-benchmarks.md">Single 3090</a> · <a href="docs/faq.md">FAQ</a> · <a href="docs/stages.md">21-stage log</a> · <a href="llms.txt">llms.txt</a> · <a href="https://github.com/sayomiyori/3x3090-ai-lab">3x3090-ai-lab</a></sub>

</div>
